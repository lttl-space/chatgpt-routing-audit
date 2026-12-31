"""Experiment C (Part 2): Read-only DevTools Network & SSE Metadata Sanitizer/Diff.

Safely compares what ChatGPT's frontend sends (`model`, `thinking_effort`, etc.)
and what the backend SSE stream reports (`model_slug`, `default_model_slug`,
`resolved_model_slug`, fallback/routing metadata, etc.) between Account A and
Account B — while stripping ALL cookies, headers, bearer tokens, emails, IPs,
conversation/message/user IDs, and prompt/reply text before generating a
shareable Markdown diff.

Usage:
  1. In Chrome DevTools (F12 -> Network -> Fetch/XHR -> filter "conversation"):
     Send one identical test prompt on Account A and Account B (both set to
     the same visible UI setting, e.g. GPT-6.3 Astra High).
  2. For each account, click the POST `conversation` request:
     - Payload tab -> View Source -> copy JSON -> save to:
         private/exp_c_net/A_req.json   and   private/exp_c_net/B_req.json
     - Response tab -> copy response text -> save to:
         private/exp_c_net/A_resp.txt   and   private/exp_c_net/B_resp.txt
     (NEVER copy Request Headers or Cookies! Alternatively, if you export a HAR
      strictly inside private/exp_c_net/A.har and B.har, this script ignores
      all headers/cookies/auth and reads only whitelisted model metadata.)
  3. Run `exp_c_netcheck.cmd` (or `.venv\\Scripts\\python.exe -X utf8 exp_c_netcheck.py`).
  4. Review the sanitized diff in `exp_c_netcheck.md` and `exp_c_netcheck.json`.
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)

NET_DIR = ROOT / "private" / "exp_c_net"
OUT_MD = ROOT / "exp_c_netcheck.md"
OUT_JSON = ROOT / "exp_c_netcheck.json"

# Only keys matching this allowlist pattern are extracted; all other fields
# (prompts, assistant text, tokens, cookies, user profiles, IDs) are dropped.
KEY_ALLOW_RE = re.compile(
    r"(model|slug|effort|tier|route|routing|fallback|switch|downgrade|upgrade|"
    r"think|reason|conversation_mode|conversation_origin|finish_details|is_complete|status|"
    r"rate_limit|limit_reached|quota|plan|gizmo|paragen|use_sse|force_|experiment|"
    r"memory_scope|do_not_remember|temporary_chat|disabled_tool|default_model|"
    r"finished_duration_sec|cot_version)",
    re.IGNORECASE,
)

# Keys explicitly blocked even if they partially match above
KEY_BLOCK_RE = re.compile(
    r"(token|auth|cookie|secret|password|email|phone|user_id|account_id|"
    r"session|conversation_id|message_id|parent_message_id|device_id|"
    r"arkose|sentinel|turnstile|proof|ip_address|signature|text|parts|content|prompt|title|model_dil_v2)",
    re.IGNORECASE,
)

UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE)
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
SECRET_RE = re.compile(r"(Bearer\s+|sk-[A-Za-z0-9_-]{8,}|eyJ[A-Za-z0-9_-]{10,})")


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sanitize_scalar(val: Any) -> Any:
    if val is None or isinstance(val, (bool, int, float)):
        return val
    s = str(val).strip()
    if not s:
        return ""
    if UUID_RE.match(s):
        return "<REDACTED_UUID>"
    if EMAIL_RE.search(s) or SECRET_RE.search(s):
        return "<REDACTED_SENSITIVE>"
    if len(s) > 80:
        return s[:40] + "...<TRUNCATED>"
    return s


def walk_extract(obj: Any, path: str, out: dict[str, set[str]]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            ks = str(k)
            if KEY_BLOCK_RE.search(ks):
                continue
            key_label = "<node>" if UUID_RE.match(ks) else ks
            child_path = f"{path}.{key_label}" if path else key_label
            if KEY_ALLOW_RE.search(ks):
                if isinstance(v, (str, int, float, bool)) or v is None:
                    out[child_path].add(json.dumps(sanitize_scalar(v), ensure_ascii=False))
                elif isinstance(v, dict):
                    # Extract nested scalar fields inside allowed objects (e.g. conversation_mode, finish_details)
                    for nk, nv in v.items():
                        nks = str(nk)
                        if KEY_BLOCK_RE.search(nks):
                            continue
                        if isinstance(nv, (str, int, float, bool)) or nv is None:
                            out[f"{child_path}.{nks}"].add(json.dumps(sanitize_scalar(nv), ensure_ascii=False))
                    walk_extract(v, child_path, out)
                elif isinstance(v, list):
                    scalars = [sanitize_scalar(item) for item in v if isinstance(item, (str, int, float, bool))]
                    if scalars and len(scalars) == len(v) and len(scalars) <= 12:
                        out[child_path].add(json.dumps(scalars, ensure_ascii=False))
                    else:
                        for item in v:
                            walk_extract(item, child_path + "[]", out)
            else:
                # Recurse without emitting unless descendant key matches allowlist
                if isinstance(v, (dict, list)):
                    walk_extract(v, child_path, out)
    elif isinstance(obj, list):
        for item in obj:
            if isinstance(item, (dict, list)):
                walk_extract(item, path + "[]", out)


def parse_request_json(raw: str) -> dict[str, list[str]]:
    out: dict[str, set[str]] = defaultdict(set)
    try:
        data = json.loads(raw)
    except ValueError:
        return {"_parse_error": ["Invalid JSON in request payload"]}
    walk_extract(data, "req", out)
    return {k: sorted(v) for k, v in sorted(out.items())}


def parse_sse_or_json_response(raw: str) -> tuple[dict[str, list[str]], dict[str, int]]:
    out: dict[str, set[str]] = defaultdict(set)
    stats = {"json_events": 0, "done_markers": 0, "unparsed_data_lines": 0}
    stripped = raw.strip()
    if stripped.startswith("{") or stripped.startswith("["):
        try:
            obj = json.loads(stripped)
            stats["json_events"] = 1
            walk_extract(obj, "resp", out)
            return {k: sorted(v) for k, v in sorted(out.items())}, stats
        except ValueError:
            pass

    for line in raw.splitlines():
        line = line.strip()
        if not line.startswith("data:"):
            continue
        body = line[5:].strip()
        if not body:
            continue
        if body == "[DONE]":
            stats["done_markers"] += 1
            continue
        try:
            obj = json.loads(body)
        except ValueError:
            stats["unparsed_data_lines"] += 1
            continue
        stats["json_events"] += 1
        walk_extract(obj, "resp", out)
        # Also detect JSON patch delta format (both single patch and batch patch list)
        patches = []
        if isinstance(obj, dict):
            if isinstance(obj.get("p"), str):
                patches.append(obj)
            if isinstance(obj.get("v"), list):
                patches.extend(item for item in obj["v"] if isinstance(item, dict) and isinstance(item.get("p"), str))
        for patch in patches:
            ppath = patch["p"]
            if KEY_ALLOW_RE.search(ppath) and not KEY_BLOCK_RE.search(ppath):
                pval = patch.get("v")
                if isinstance(pval, (str, int, float, bool)) or pval is None:
                    out["resp.patch" + ppath.replace("/", ".")].add(
                        json.dumps(sanitize_scalar(pval), ensure_ascii=False)
                    )
                elif isinstance(pval, dict):
                    walk_extract(pval, "resp.patch" + ppath.replace("/", "."), out)
    return {k: sorted(v) for k, v in sorted(out.items())}, stats


def load_from_har(har_path: Path) -> tuple[str | None, str | None, str]:
    """Extract ONLY the latest POST */conversation request body and response body from a HAR."""
    har = json.loads(har_path.read_text(encoding="utf8"))
    entries = (har.get("log") or {}).get("entries") or []
    matches = []
    for e in entries:
        req = e.get("request") or {}
        url = str(req.get("url") or "")
        method = str(req.get("method") or "").upper()
        if method == "POST" and re.search(r"/backend-api/(?:[^/]+/)?conversation(?:\?|$)", url):
            matches.append(e)
    if not matches:
        return None, None, "HAR 中未找到 POST /backend-api/.../conversation 请求"
    e = matches[-1]
    req_text = ((e.get("request") or {}).get("postData") or {}).get("text")
    resp_text = ((e.get("response") or {}).get("content") or {}).get("text")
    http_status = (e.get("response") or {}).get("status")
    return req_text, resp_text, f"HAR 匹配 {len(matches)} 条，取最后一条 (HTTP {http_status})"


def load_arm(arm: str) -> dict[str, Any]:
    req_file = NET_DIR / f"{arm}_req.json"
    resp_file = NET_DIR / f"{arm}_resp.txt"
    har_file = NET_DIR / f"{arm}.har"

    req_raw = req_file.read_text(encoding="utf8") if req_file.exists() else None
    resp_raw = resp_file.read_text(encoding="utf8") if resp_file.exists() else None
    source_note = []

    if (req_raw is None or resp_raw is None) and har_file.exists():
        h_req, h_resp, note = load_from_har(har_file)
        source_note.append(note)
        req_raw = req_raw if req_raw is not None else h_req
        resp_raw = resp_raw if resp_raw is not None else h_resp
    else:
        if req_file.exists():
            source_note.append(req_file.name)
        if resp_file.exists():
            source_note.append(resp_file.name)

    fields: dict[str, list[str]] = {}
    sse_stats = {}
    if req_raw:
        fields.update(parse_request_json(req_raw))
    if resp_raw:
        r_fields, sse_stats = parse_sse_or_json_response(resp_raw)
        fields.update(r_fields)
    return dict(
        arm=arm,
        loaded=bool(req_raw or resp_raw),
        sources=", ".join(source_note) or "未找到文件",
        sse_stats=sse_stats,
        fields=fields,
    )


def analyze_and_write() -> dict[str, Any]:
    NET_DIR.mkdir(parents=True, exist_ok=True)
    a = load_arm("A")
    b = load_arm("B")

    all_keys = sorted(set(a["fields"]) | set(b["fields"]))
    diffs = []
    same = []
    for k in all_keys:
        va = a["fields"].get(k, [])
        vb = b["fields"].get(k, [])
        if va != vb:
            diffs.append((k, va, vb))
        else:
            same.append((k, va, vb))

    summary = dict(
        generated_utc=now(),
        A=dict(loaded=a["loaded"], sources=a["sources"], sse_stats=a["sse_stats"], field_count=len(a["fields"])),
        B=dict(loaded=b["loaded"], sources=b["sources"], sse_stats=b["sse_stats"], field_count=len(b["fields"])),
        differences=[dict(field=k, A=va, B=vb) for k, va, vb in diffs],
        identical=[dict(field=k, value=va) for k, va, _ in same],
    )
    OUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf8")

    md = [
        "# Experiment C · Request and conversation metadata",
        "",
        f"- Generated at `{summary['generated_utc']}` UTC",
        f"- A (Pro 5×) uses `{a['sources']}` with `{a['sse_stats'].get('json_events', 0)}` JSON events.",
        f"- B (Plus) uses `{b['sources']}` with `{b['sse_stats'].get('json_events', 0)}` JSON events.",
        "- Only selected metadata fields are shown. The report excludes headers, cookies, credentials, conversation and message IDs, user IDs and message text.",
        "",
        "## Fields that differ or appear in only one capture",
        "",
        "| Field | A (Pro 5×) | B (Plus) |",
        "|---|---|---|",
    ]
    if diffs:
        for k, va, vb in diffs:
            md.append(f"| `{k}` | `{', '.join(va) or '-'}` | `{', '.join(vb) or '-'}` |")
    else:
        md.append("| *(No differences or missing captures)* | - | - |")

    md.extend(
        [
            "",
            "## Fields with matching values",
            "",
            "| Field | Shared value |",
            "|---|---|",
        ]
    )
    if same:
        for k, va, _ in same:
            md.append(f"| `{k}` | `{', '.join(va) or '-'}` |")
    else:
        md.append("| *(No matches)* | - |")

    md.extend(
        [
            "",
            "A dash indicates a missing field. The visible model labels alone cannot identify which model generated a reply.",
        ]
    )
    OUT_MD.write_text("\n".join(md), encoding="utf8")
    return summary


def save_from_clipboard(filename: str) -> None:
    import tkinter as tk

    root = tk.Tk()
    root.withdraw()
    try:
        text = root.clipboard_get()
    except tk.TclError:
        text = ""
    finally:
        root.destroy()
    text = text.strip()
    if not text:
        print("剪贴板为空，请先在 DevTools 里点内容区按 Ctrl+A、Ctrl+C。")
        return
    if re.search(r"^(?:GET|POST|PUT)\s+https?://|Cookie:\s*|Authorization:\s*Bearer", text, re.IGNORECASE | re.MULTILINE):
        print("检测到疑似 Headers/Cookie，已拒绝保存！请只复制 Payload (View source) 或 Response 正文。")
        return
    NET_DIR.mkdir(parents=True, exist_ok=True)
    target = NET_DIR / filename
    target.write_text(text, encoding="utf8")
    print(f"已保存到 private/exp_c_net/{filename}（{len(text):,} 字符）。")


def main() -> None:
    NET_DIR.mkdir(parents=True, exist_ok=True)
    if "--diff" in sys.argv or not sys.stdin.isatty():
        summary = analyze_and_write()
        print(f"对比完成！差异字段 {len(summary['differences'])} 个，一致字段 {len(summary['identical'])} 个。")
        print(f"脱敏结果已写入：{OUT_MD.name} 与 {OUT_JSON.name}")
        return

    print("=== 实验 C-2：DevTools 元数据剪贴板快速保存与脱敏对比 ===")
    print("操作：在 Chrome DevTools 点开 Payload(View source) 或 Response，点内容区按 Ctrl+A -> Ctrl+C，再选下面数字：")
    while True:
        status = [
            f"{fn}:{'✓' if (NET_DIR / fn).exists() else '空'}"
            for fn in ("A_req.json", "A_resp.txt", "B_req.json", "B_resp.txt")
        ]
        print("\n当前文件状态：", "  ".join(status))
        print("  1 保存剪贴板 -> A_req.json   (A 的 conversation -> Payload -> View source)")
        print("  2 保存剪贴板 -> A_resp.txt   (A 的 conversation 或 会话UUID -> Response)")
        print("  3 保存剪贴板 -> B_req.json   (B 的 conversation -> Payload -> View source，可选)")
        print("  4 保存剪贴板 -> B_resp.txt   (B 的任意已完成旧会话UUID -> Response，不耗额度！)")
        print("  5 生成脱敏对比报告 (exp_c_netcheck.md) 并退出")
        print("  0 直接退出")
        choice = input("请输入选项：").strip()
        if choice == "1":
            save_from_clipboard("A_req.json")
        elif choice == "2":
            save_from_clipboard("A_resp.txt")
        elif choice == "3":
            save_from_clipboard("B_req.json")
        elif choice == "4":
            save_from_clipboard("B_resp.txt")
        elif choice == "5":
            summary = analyze_and_write()
            print(f"\n对比完成！差异字段 {len(summary['differences'])} 个，一致字段 {len(summary['identical'])} 个。")
            print(f"脱敏结果已写入：{OUT_MD.name} 与 {OUT_JSON.name}")
            break
        elif choice == "0":
            break
        else:
            print("请输入 0-5。")


if __name__ == "__main__":
    main()
