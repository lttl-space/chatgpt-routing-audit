"""Experiment A: Official Responses API reasoning-effort sensitivity calibration.

Tests whether changing `reasoning.effort` (e.g., low / medium / high) on the
official OpenAI Responses API shifts a model's Dubias (lmfpd) fingerprint.

Completely isolated from study.py / api.json:
  - Raw records: private/exp_a_effort/
  - Sanitized outputs: exp_a_effort.csv, exp_a_effort.md
"""

from __future__ import annotations

import csv
import getpass
import hashlib
import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import httpx
import lmfpd

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)

PRIVATE_DIR = ROOT / "private" / "exp_a_effort"
CONFIG_PATH = PRIVATE_DIR / "config.json"
EVENTS_PATH = PRIVATE_DIR / "events.jsonl"
CSV_PATH = ROOT / "exp_a_effort.csv"
MD_PATH = ROOT / "exp_a_effort.md"

DEFAULT_MODELS = ["gpt-6.3-astra", "gpt-5.6-luna"]
DEFAULT_EFFORTS = ["low", "medium", "high"]
VALID_EFFORTS = {"default", "none", "minimal", "low", "medium", "high", "xhigh"}
DEFAULT_ROUND = 2  # Matches Web Round 2 (clean no-memory/no-personalization round)
DEFAULT_MAX_OUTPUT_TOKENS = 16384


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf8"))


def save_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")


def load_detector_and_plan():
    plan = read_json(ROOT / "plan.json")
    bank_lines = (ROOT / "bank.txt").read_text(encoding="utf8").splitlines()
    actual_sha = hashlib.sha256((ROOT / "bank.bin").read_bytes()).hexdigest()
    if actual_sha != bank_lines[1]:
        sys.exit("参考库 bank.bin 校验失败，请核对 bank.txt 哈希。")
    detector = lmfpd.load(cache=str(ROOT / "bank.bin"), ttl=1e10)
    return detector, plan, bank_lines


def safe_slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", text).strip("_")


def log_event(sample: str, state: str, **fields) -> None:
    PRIVATE_DIR.mkdir(parents=True, exist_ok=True)
    rec = dict(time=now(), sample=sample, state=state, **fields)
    with EVENTS_PATH.open("a", encoding="utf8") as f:
        print(json.dumps(rec, ensure_ascii=False), file=f)


def sanitize_error_code(resp: httpx.Response) -> tuple[str, str]:
    try:
        err = resp.json().get("error", {})
        code = str(err.get("code") or err.get("type") or "unknown")
        msg = str(err.get("message") or "")
    except (ValueError, TypeError, AttributeError):
        return "unknown", ""
    if len(code) > 64 or not code.isascii() or not re.fullmatch(r"[A-Za-z0-9_.-]+", code):
        code = "unknown"
    msg = re.sub(r"sk-[A-Za-z0-9_-]+", "[REDACTED]", msg)[:180]
    return code, msg


def build_schedule(cfg: dict, plan: list) -> list[tuple[Path, dict]]:
    round_idx = cfg["round"]
    probes = plan[round_idx - 1]
    tasks: list[tuple[Path, dict]] = []
    # Interleave across models/efforts per part, mirroring study.py
    for j, q in enumerate(probes, 1):
        for model in cfg["models"]:
            for effort in cfg["efforts"]:
                fname = f"EXPA-{safe_slug(model)}-{safe_slug(effort)}-r{round_idx:02d}-p{j}.json"
                rec = dict(
                    experiment="exp_a_effort",
                    model=model,
                    effort=effort,
                    round=round_idx,
                    part=j,
                    id=q["id"],
                    expected_count=q["expected_count"],
                    prompt=q["prompt"],
                )
                tasks.append((PRIVATE_DIR / fname, rec))
    return tasks


def interactive_setup(plan_len: int) -> dict | None:
    print("\n=== 实验 A：官方 API 推理档位敏感性校准 ===")
    print("目的：验证 reasoning.effort (low/medium/high) 是否会导致 Dubias 指纹偏移。")
    m_in = input(f"测试型号（英文逗号分隔，回车默认 {','.join(DEFAULT_MODELS)}，Q 退出）：").strip()
    if m_in.upper() == "Q":
        return None
    models = [x.strip() for x in m_in.replace("，", ",").split(",") if x.strip()] if m_in else list(DEFAULT_MODELS)
    if not models or len(set(models)) != len(models):
        sys.exit("型号列表无效或有重复。")

    e_in = input(f"推理档位（英文逗号分隔，可选 default/none/minimal/low/medium/high/xhigh，回车默认 {','.join(DEFAULT_EFFORTS)}）：").strip()
    if e_in.upper() == "Q":
        return None
    efforts = [x.strip().lower() for x in e_in.replace("，", ",").split(",") if x.strip()] if e_in else list(DEFAULT_EFFORTS)
    if not efforts or len(set(efforts)) != len(efforts) or not all(e in VALID_EFFORTS for e in efforts):
        sys.exit(f"档位无效或重复。支持：{sorted(VALID_EFFORTS)}")

    r_in = input(f"使用 plan.json 第几轮题目（1-{plan_len}，回车默认第 {DEFAULT_ROUND} 轮，与网页第 2 轮同题）：").strip()
    if r_in.upper() == "Q":
        return None
    round_num = int(r_in) if r_in else DEFAULT_ROUND
    if not 1 <= round_num <= plan_len:
        sys.exit("轮次超出范围。")

    cap_in = input(f"单次 max_output_tokens 上限（含推理 token，回车默认 {DEFAULT_MAX_OUTPUT_TOKENS} 以防 high 档截断）：").strip()
    if cap_in.upper() == "Q":
        return None
    max_tokens = int(cap_in) if cap_in else DEFAULT_MAX_OUTPUT_TOKENS
    if not 1024 <= max_tokens <= 65536:
        sys.exit("max_output_tokens 建议在 1024-65536 之间。")

    return dict(
        models=models,
        efforts=efforts,
        round=round_num,
        max_output_tokens=max_tokens,
        created=now(),
        notes="Official Responses API reasoning.effort sensitivity test, no tools, store=False",
    )


def confirm_run(total: int) -> int:
    while True:
        raw = input(f"输入 RUN 启动全部 {total} 次请求，或 RUN 数字 限制本次次数，回车取消：").strip().upper().split()
        if not raw or raw == ["Q"]:
            return 0
        if raw == ["RUN"]:
            return total
        if len(raw) == 2 and raw[0] == "RUN" and raw[1].isdecimal() and 1 <= int(raw[1]) <= total:
            return int(raw[1])
        print("尚未开始。请输入 RUN 或 RUN <次数>，回车取消。")


def collect(cfg: dict, plan: list, local_key: str, limit: int) -> int:
    tasks = [(p, r) for p, r in build_schedule(cfg, plan) if not p.exists()]
    if not tasks:
        print("实验 A 所有计划样本均已采集完成。")
        return 0
    todo = tasks[:limit]
    saved = 0
    for path, rec in todo:
        print(f"[采集] {path.stem}  model={rec['model']}  effort={rec['effort']}  part={rec['part']}/3", flush=True)
        payload = dict(
            model=rec["model"],
            input=rec["prompt"],
            store=False,
            max_output_tokens=cfg["max_output_tokens"],
        )
        if rec["effort"] != "default":
            payload["reasoning"] = {"effort": rec["effort"]}

        rec["start"] = now()
        t0 = time.monotonic()
        log_event(path.stem, "sending", model=rec["model"], effort=rec["effort"])
        try:
            resp = httpx.post(
                "https://api.openai.com/v1/responses",
                headers={"Authorization": "Bearer " + local_key},
                json=payload,
                timeout=300,
                follow_redirects=False,
            )
        except httpx.HTTPError as e:
            log_event(path.stem, "connection_error", kind=type(e).__name__)
            print(f"连接异常 ({type(e).__name__})，可能已计费，停止续跑。")
            break

        elapsed = round(time.monotonic() - t0, 2)
        if resp.status_code != 200:
            code, msg = sanitize_error_code(resp)
            log_event(path.stem, "http_error", http=resp.status_code, code=code, message=msg)
            print(f"HTTP {resp.status_code} ({code}): {msg}")
            print("已停止以防额外扣费；如某个档位不被该型号支持，请调整 config 后重试。")
            break

        try:
            obj = resp.json()
        except ValueError:
            log_event(path.stem, "invalid_json")
            print("响应 JSON 无法解析，暂停。")
            break

        text = "\n".join(
            t["text"]
            for item in obj.get("output", [])
            for t in item.get("content", [])
            if t.get("type") == "output_text"
        )
        rec.update(
            returned=obj.get("model"),
            status=obj.get("status"),
            incomplete_details=obj.get("incomplete_details"),
            usage=obj.get("usage"),
            reasoning_returned=obj.get("reasoning"),
            request_id=resp.headers.get("x-request-id"),
            elapsed_sec=elapsed,
            text=text,
            end=now(),
        )
        save_json(path, rec)
        saved += 1
        u = obj.get("usage") or {}
        rt = (u.get("output_tokens_details") or {}).get("reasoning_tokens", 0)
        ot = u.get("output_tokens", 0)
        log_event(path.stem, "saved", status=rec.get("status"), elapsed_sec=elapsed, reasoning_tokens=rt, output_tokens=ot)
        print(f"  -> status={rec.get('status')}  elapsed={elapsed}s  out={ot} (reasoning={rt})", flush=True)
        if rec.get("status") != "completed":
            print("响应未完整完成（可能触发 max_output_tokens 上限），已保存并暂停检查。")
            break
    return saved


def rank_of(results: list[dict], target: str) -> int | str:
    for idx, item in enumerate(results, 1):
        if item.get("display_name") == target:
            return idx
    return ""


def generate_report(detector, plan: list, bank_lines: list[str]) -> None:
    if not CONFIG_PATH.exists():
        print("尚无实验 A 配置文件。")
        return
    cfg = read_json(CONFIG_PATH)
    groups: dict[tuple[str, str, int], list[dict]] = defaultdict(list)
    missing = []
    total_in, total_out, total_reas = 0, 0, 0

    for path, expected in build_schedule(cfg, plan):
        if not path.exists():
            missing.append(path.stem)
            continue
        rec = read_json(path)
        for k in ("model", "effort", "round", "part", "id", "expected_count", "prompt"):
            if rec.get(k) != expected.get(k):
                raise ValueError(f"记录与计划不符：{path.name} ({k})")
        groups[(rec["model"], rec["effort"], rec["round"])].append(rec)
        u = rec.get("usage") or {}
        total_in += u.get("input_tokens", 0)
        total_out += u.get("output_tokens", 0)
        total_reas += (u.get("output_tokens_details") or {}).get("reasoning_tokens", 0)

    csv_rows = []
    merged_rows = []

    for (model, effort, rnd), arr in groups.items():
        arr.sort(key=lambda x: x["part"])
        batches = [[x] for x in arr] + ([arr] if len(arr) == 3 else [])
        for batch in batches:
            a = detector.analyze([dict(text=x["text"], expected_count=x["expected_count"]) for x in batch])
            res = a.get("results") or []
            top = [r["display_name"] for r in res[:3]]
            top += [""] * (3 - len(top))
            top1_score = round(res[0]["score"], 4) if res else ""
            prob = a.get("probability")
            parts_str = "|".join(str(x["part"]) for x in batch)
            ret_str = "|".join(dict.fromkeys(str(x.get("returned", "")) for x in batch))
            parsed_str = "|".join(str(d["parsed_numbers"]) for d in a["diagnostics"])
            reas_str = "|".join(str(((x.get("usage") or {}).get("output_tokens_details") or {}).get("reasoning_tokens", 0)) for x in batch)
            out_str = "|".join(str((x.get("usage") or {}).get("output_tokens", 0)) for x in batch)
            status_str = "|".join(str(x.get("status", "")) for x in batch)
            elapsed_str = "|".join(str(x.get("elapsed_sec", "")) for x in batch)
            blank_cnt = sum("\n\n" in (x.get("text") or "") for x in batch)
            row = [
                model,
                effort,
                rnd,
                parts_str,
                ret_str,
                a["decision"],
                a.get("prediction_name") if a["decision"] in ("scored", "partial") else "-",
                top1_score,
                prob if prob is not None else "",
                top[1],
                top[2],
                rank_of(res, "gpt-6.3-astra"),
                rank_of(res, "gpt-5.6-luna"),
                parsed_str,
                reas_str,
                out_str,
                f"{blank_cnt}/{len(batch)}",
                elapsed_str,
                status_str,
            ]
            csv_rows.append(row)
            if len(batch) == 3:
                merged_rows.append(row)

    headers = [
        "requested_model",
        "reasoning_effort",
        "round",
        "parts",
        "api_returned",
        "decision",
        "top1",
        "top1_score",
        "bank_probability",
        "top2",
        "top3",
        "astra63_rank",
        "luna56_rank",
        "parsed_numbers",
        "reasoning_tokens",
        "output_tokens",
        "blank_line_grouping",
        "elapsed_sec",
        "status",
    ]
    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(csv_rows)

    md_lines = [
        "# Experiment A · Reasoning effort and model fingerprints",
        "",
        f"- Generated at `{now()}` UTC",
        f"- Reference snapshot `{bank_lines[0]}` (SHA-256 `{bank_lines[1][:16]}...`), scored with `lmfpd 0.4.0`",
        f"- Round `{cfg['round']}` of `plan.json` with `store=False`, no tools and `max_output_tokens={cfg['max_output_tokens']}`",
        f"- Recorded `{sum(len(v) for v in groups.values())}` of `{len(build_schedule(cfg, plan))}` requests (`{len(missing)}` missing)",
        f"- Token counts include `{total_in:,}` input and `{total_out:,}` output tokens, including `{total_reas:,}` reasoning tokens",
        "",
        "## Results by group",
        "",
        "| Requested model | Effort | Closest match across three replies | Reference score | Astra rank | Luna rank | Reasoning tokens per reply | Replies with blank lines | Status |",
        "|---|---|---|---|---:|---:|---|---|---|",
    ]
    for r in merged_rows:
        prob_txt = f"{float(r[8]) * 100:.3f}%" if r[8] != "" else "-"
        md_lines.append(
            f"| `{r[0]}` | `{r[1]}` | **`{r[6]}`** | {prob_txt} | {r[11]} | {r[12]} | `{r[14]}` | `{r[16]}` | `{r[18]}` |"
        )
    if not merged_rows:
        md_lines.append("| *(No complete groups yet)* | - | - | - | - | - | - | - | - |")

    md_lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "Compare the top match with the requested model at each reasoning effort setting. The last column lists each API response status in prompt order.",
            "An API match does not establish which model handled a web request.",
            "See [individual and grouped rankings](exp_a_effort.csv). The export excludes API keys and request IDs.",
            "",
        ]
    )
    MD_PATH.write_text("\n".join(md_lines), encoding="utf8")
    print(f"报告已生成：{CSV_PATH.name}（{len(csv_rows)} 行）与 {MD_PATH.name}（完整三联组 {len(merged_rows)} 组）。")


def main() -> None:
    detector, plan, bank_lines = load_detector_and_plan()
    if not sys.stdin.isatty():
        sys.exit("请在本机终端交互运行 exp_a_effort.py（或双击 exp_a_effort.cmd）。")

    if CONFIG_PATH.exists():
        cfg = read_json(CONFIG_PATH)
        print(f"检测到已有实验 A 配置：型号={cfg['models']}，档位={cfg['efforts']}，轮次=第 {cfg['round']} 轮。")
    else:
        cfg = interactive_setup(len(plan))
        if not cfg:
            print("已取消。")
            return

    tasks = build_schedule(cfg, plan)
    remaining = sum(not p.exists() for p, _ in tasks)
    if remaining == 0:
        print("实验 A 所有请求均已完成，重新生成汇总报告。")
        generate_report(detector, plan, bank_lines)
        return

    print(f"\n待发送请求数：{remaining} / {len(tasks)}（max_output_tokens={cfg['max_output_tokens']}，无工具）")
    print("提示：high 档位可能消耗较多推理 token，可先用 RUN 3 试跑少量请求确认费用与延迟。")
    limit = confirm_run(remaining)
    if not limit:
        print("已取消，未发送请求。")
        return

    key = os.getenv("OPENAI_API_KEY") or getpass.getpass("请输入 OpenAI API Key（隐藏输入，不落盘）：").strip()
    if not key or not key.isascii() or any(c.isspace() for c in key):
        sys.exit("API Key 为空或格式异常。")

    if not CONFIG_PATH.exists():
        save_json(CONFIG_PATH, cfg)

    try:
        saved = collect(cfg, plan, key, limit)
        left = sum(not p.exists() for p, _ in build_schedule(cfg, plan))
        print(f"\n本次新增 {saved} 条，剩余 {left} 条。")
    finally:
        if CONFIG_PATH.exists():
            generate_report(detector, plan, bank_lines)


if __name__ == "__main__":
    main()
