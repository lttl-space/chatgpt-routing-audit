"""Experiment C (Part 1): Within-Account Horizontal Matrix & Cross-Client/Network Panel.

Lets you test multiple visible settings/clients/networks on the SAME suspected
account (e.g., Account A Pro 5x across Instant/Low/Medium/High/Pro, other
models like GPT-6.2 Astra or GPT-4o, Desktop/Mobile App, or a clean IP) without
touching private/web.json or summary.csv.

Uses reserved rounds from plan.json (default: Round 21+) so prompts never
collide with the main A/B paired study (Rounds 1-20).

Storage:
  - Raw records: private/exp_c_matrix/
  - Sanitized outputs: exp_c_matrix.csv, exp_c_matrix.md
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import lmfpd

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)

PRIVATE_DIR = ROOT / "private" / "exp_c_matrix"
CONFIG_PATH = PRIVATE_DIR / "config.json"
CSV_PATH = ROOT / "exp_c_matrix.csv"
MD_PATH = ROOT / "exp_c_matrix.md"

DEFAULT_START_ROUND = 21  # Keep Rounds 1-20 reserved for main A/B study
DEFAULT_CONDITIONS = [
    "A-Pro5x-Astra6.3-High-Web",
    "A-Pro5x-Astra6.3-OtherEffort-Web",
    "A-Pro5x-OtherModel-Web",
    "A-Pro5x-Astra6.3-High-CleanIP",
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf8"))


def save_json(p: Path, obj) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")


def safe_slug(text: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._\u4e00-\u9fff-]+", "_", text).strip("_")
    return slug[:64] or "cond"


def load_detector_and_plan():
    plan = read_json(ROOT / "plan.json")
    bank_lines = (ROOT / "bank.txt").read_text(encoding="utf8").splitlines()
    actual_sha = hashlib.sha256((ROOT / "bank.bin").read_bytes()).hexdigest()
    if actual_sha != bank_lines[1]:
        sys.exit("参考库 bank.bin 校验失败，请核对 bank.txt 哈希。")
    detector = lmfpd.load(cache=str(ROOT / "bank.bin"), ttl=1e10)
    return detector, plan, bank_lines


def build_schedule(cfg: dict, plan: list) -> list[tuple[Path, dict]]:
    start_round = int(cfg["start_round"])
    n_rounds = int(cfg["rounds_per_condition"])
    tasks: list[tuple[Path, dict]] = []
    for cond_idx, cond in enumerate(cfg["conditions"], 1):
        slug = safe_slug(cond)
        for offset in range(n_rounds):
            rnd = start_round + offset
            probes = plan[rnd - 1]
            for part_idx, q in enumerate(probes, 1):
                fname = f"C{cond_idx:02d}-{slug}-r{rnd:02d}-p{part_idx}.json"
                rec = dict(
                    experiment="exp_c_matrix",
                    condition=cond,
                    condition_index=cond_idx,
                    round=rnd,
                    part=part_idx,
                    id=q["id"],
                    expected_count=q["expected_count"],
                    prompt=q["prompt"],
                )
                tasks.append((PRIVATE_DIR / fname, rec))
    return tasks


def rank_of(results: list[dict], target: str) -> int | str:
    for idx, item in enumerate(results, 1):
        if item.get("display_name") == target:
            return idx
    return ""


def generate_report(detector=None, plan=None, bank_lines=None) -> tuple[int, int]:
    if not CONFIG_PATH.exists():
        return 0, 0
    if detector is None or plan is None or bank_lines is None:
        detector, plan, bank_lines = load_detector_and_plan()
    cfg = read_json(CONFIG_PATH)
    groups: dict[tuple[int, str, int], list[dict]] = defaultdict(list)

    for path, expected in build_schedule(cfg, plan):
        if not path.exists():
            continue
        rec = read_json(path)
        for k in ("condition", "round", "part", "id", "expected_count", "prompt"):
            if rec.get(k) != expected.get(k):
                raise ValueError(f"记录与计划不符：{path.name} ({k})")
        groups[(rec["condition_index"], rec["condition"], rec["round"])].append(rec)

    csv_rows = []
    merged_rows = []

    for (_, cond, rnd), arr in sorted(groups.items()):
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
            parsed_str = "|".join(str(d["parsed_numbers"]) for d in a["diagnostics"])
            think_str = "|".join(str(x.get("thinking_sec", "")).strip() or "-" for x in batch)
            slug_str = "|".join(str(x.get("devtools_slug", "")).strip() or "-" for x in batch)
            notes = [str(x.get("note", "")).strip() for x in batch if str(x.get("note", "")).strip()]
            blank_cnt = sum("\n\n" in (x.get("text") or "") for x in batch)
            row = [
                cond,
                rnd,
                parts_str,
                a["decision"],
                a.get("prediction_name") if a["decision"] in ("scored", "partial") else "-",
                top1_score,
                prob if prob is not None else "",
                top[1],
                top[2],
                rank_of(res, "gpt-6.3-astra"),
                rank_of(res, "gpt-5.6-luna"),
                parsed_str,
                f"{blank_cnt}/{len(batch)}",
                think_str,
                slug_str,
                bool(notes),
            ]
            csv_rows.append(row)
            if len(batch) == 3:
                merged_rows.append(row)

    headers = [
        "condition",
        "round",
        "parts",
        "decision",
        "top1",
        "top1_score",
        "bank_probability",
        "top2",
        "top3",
        "astra63_rank",
        "luna56_rank",
        "parsed_numbers",
        "blank_line_grouping",
        "thinking_sec",
        "devtools_slug",
        "has_note",
    ]
    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(csv_rows)

    md_lines = [
        "# Experiment C · Comparing settings on one account",
        "",
        f"- Generated at `{now()}` UTC",
        f"- Reference snapshot `{bank_lines[0]}` (SHA-256 `{bank_lines[1][:16]}...`), scored with `lmfpd 0.4.0`",
        f"- Starting round in `plan.json` is `{cfg['start_round']}`.",
        f"- Test conditions — {cfg.get('environment', '-')}",
        "",
        "## Results by group",
        "",
        "| Setting | Round | Closest match across three replies | Reference score | Astra rank | Luna rank | Replies with blank lines | Timing observations | Model labels in DevTools |",
        "|---|---:|---|---:|---:|---:|---|---|---|",
    ]
    for r in merged_rows:
        prob_txt = f"{float(r[6]) * 100:.3f}%" if r[6] != "" else "-"
        md_lines.append(
            f"| `{r[0]}` | {r[1]} | **`{r[4]}`** | {prob_txt} | {r[9]} | {r[10]} | `{r[12]}` | `{r[13]}` | `{r[14]}` |"
        )
    if not merged_rows:
        md_lines.append("| *(No complete groups yet)* | - | - | - | - | - | - | - | - |")

    md_lines.extend(
        [
            "",
            "These comparisons cannot isolate the effect of a network, client, account or routing policy.",
            "See the [individual and grouped rankings](exp_c_matrix.csv). The export omits private notes.",
            "",
        ]
    )
    MD_PATH.write_text("\n".join(md_lines), encoding="utf8")
    return len(csv_rows), len(merged_rows)


def launch_gui() -> None:
    import tkinter as tk
    from tkinter import messagebox, simpledialog, ttk

    detector, plan, bank_lines = load_detector_and_plan()

    class MatrixPanel:
        def __init__(self, root: tk.Tk):
            self.root = root
            root.title("实验 C · 同账号横向矩阵")
            root.attributes("-topmost", True)
            self.frame = ttk.Frame(root, padding=14)
            self.frame.pack(fill="both", expand=True)
            if CONFIG_PATH.exists():
                self.resume(read_json(CONFIG_PATH))
                return
            self.show_setup()

        def label(self, text: str, big: bool = False):
            w = ttk.Label(self.frame, text=text, wraplength=390, font=("Microsoft YaHei UI", 11 if big else 9))
            w.pack(anchor="w", pady=3)
            return w

        def button(self, text: str, cmd):
            w = ttk.Button(self.frame, text=text, command=cmd)
            w.pack(fill="x", pady=3)
            return w

        def show_setup(self):
            self.label("实验 C：同账号多档位 / 跨端 / 换网排查", True)
            self.label("每行填一个测试条件（按屏幕实际设置命名，可随时后续追加）：")
            self.cond_box = tk.Text(self.frame, height=6, width=44, font=("Consolas", 9))
            self.cond_box.insert("1.0", "\n".join(DEFAULT_CONDITIONS))
            self.cond_box.pack(fill="x", pady=4)

            row = ttk.Frame(self.frame)
            row.pack(fill="x", pady=4)
            ttk.Label(row, text="起始题轮 (建议21-30):").pack(side="left")
            self.start_round = ttk.Spinbox(row, from_=1, to=len(plan), width=5)
            self.start_round.set(str(DEFAULT_START_ROUND))
            self.start_round.pack(side="left", padx=6)
            ttk.Label(row, text="每条件轮数:").pack(side="left")
            self.n_rounds = ttk.Spinbox(row, from_=1, to=5, width=4)
            self.n_rounds.set("1")
            self.n_rounds.pack(side="left", padx=6)

            self.label("统一环境备注（例如：已关记忆/自定义指令，无痕窗口）：")
            self.env_entry = ttk.Entry(self.frame, width=44)
            self.env_entry.insert(0, "无记忆、无自定义指令、无工具、全新对话")
            self.env_entry.pack(fill="x", pady=3)
            self.button("保存计划并复制第 1 题", self.start)

        def start(self):
            conds = [line.strip() for line in self.cond_box.get("1.0", "end").splitlines() if line.strip()]
            if not conds or len(set(conds)) != len(conds):
                messagebox.showwarning("检查条件", "请至少填写 1 个不重复的条件名称。")
                return
            sr = self.start_round.get().strip()
            nr = self.n_rounds.get().strip()
            if not sr.isdecimal() or not nr.isdecimal():
                messagebox.showwarning("检查轮次", "起始题轮与每条件轮数必须为整数。")
                return
            sr_i, nr_i = int(sr), int(nr)
            if not (1 <= sr_i and sr_i + nr_i - 1 <= len(plan)):
                messagebox.showwarning("检查轮次", f"轮次超出 plan.json 范围（1-{len(plan)}）。")
                return
            if sr_i <= 15:
                if not messagebox.askyesno("题轮提醒", f"起始题轮 {sr_i} 可能与主双账号实验重合，仍要继续吗？"):
                    return
            cfg = dict(
                conditions=conds,
                start_round=sr_i,
                rounds_per_condition=nr_i,
                environment=self.env_entry.get().strip(),
                created=now(),
            )
            save_json(CONFIG_PATH, cfg)
            self.resume(cfg)

        def resume(self, cfg: dict):
            self.cfg = cfg
            for w in self.frame.winfo_children():
                w.destroy()
            self.seq = build_schedule(cfg, plan)
            self.title_lbl = self.label("", True)
            self.prog_lbl = self.label("")
            self.label("新建对话 → 核对界面模型/档位 → 粘贴发送 → 复制完整回答")
            self.button("重新复制当前题目", self.copy_prompt)

            meta = ttk.Frame(self.frame)
            meta.pack(fill="x", pady=4)
            ttk.Label(meta, text="思考秒数:").grid(row=0, column=0, sticky="w")
            self.think_entry = ttk.Entry(meta, width=10)
            self.think_entry.grid(row=0, column=1, sticky="w", padx=4)
            ttk.Label(meta, text="DevTools slug:").grid(row=0, column=2, sticky="w")
            self.slug_entry = ttk.Entry(meta, width=20)
            self.slug_entry.grid(row=0, column=3, sticky="ew", padx=4)
            meta.columnconfigure(3, weight=1)

            self.label("备注（可选：限额提示、网络/客户端变化、异常）：")
            self.note_entry = ttk.Entry(self.frame)
            self.note_entry.pack(fill="x", pady=2)

            self.button("粘贴并保存回答，复制下一题（盲采不显示预测）", self.record)
            self.button("记录拒答或异常文本", lambda: self.record(True))
            self.button("追加新的测试条件", self.add_condition)
            self.button("生成/刷新脱敏汇总报告", self.do_report)
            self.msg_lbl = self.label("")
            self.next_item()

        def copy_prompt(self):
            if not hasattr(self, "current_rec"):
                return
            self.root.clipboard_clear()
            self.root.clipboard_append(self.current_rec["prompt"])
            self.msg_lbl.config(text="题目已复制到剪贴板。")

        def next_item(self):
            for idx, (path, rec) in enumerate(self.seq, 1):
                if path.exists():
                    continue
                self.current_path = path
                self.current_rec = dict(rec, start=now())
                self.title_lbl.config(text=f"条件：{rec['condition']}")
                self.prog_lbl.config(
                    text=f"进度 {idx}/{len(self.seq)}    plan 第 {rec['round']} 轮 · 题 {rec['part']}/3（期望 {rec['expected_count']} 个数）"
                )
                self.think_entry.delete(0, "end")
                self.slug_entry.delete(0, "end")
                self.note_entry.delete(0, "end")
                self.copy_prompt()
                return
            self.title_lbl.config(text="当前所有条件已采集完成！")
            self.prog_lbl.config(text=f"共 {len(self.seq)} 条记录，可点击追加新条件或查看报告。")
            self.do_report()

        def record(self, exception: bool = False):
            if not hasattr(self, "current_path"):
                return
            try:
                text = self.root.clipboard_get().strip()
            except tk.TclError:
                text = ""
            if not text or text == self.current_rec["prompt"].strip() or "sk-proj-" in text:
                self.msg_lbl.config(text="未保存：请先复制模型的完整回答。")
                return
            num_count = len(re.findall(r"[0-9]+", text))
            if not exception and num_count < 80:
                self.msg_lbl.config(text=f"仅检测到 {num_count} 个数字，请核对剪贴板；拒答请点“异常文本”。")
                return
            if exception and not messagebox.askyesno("保存异常文本", f"确认保存以下异常回答？\n{text[:100]}"):
                return
            note = ("异常 " if exception else "") + self.note_entry.get().strip()
            rec = dict(
                self.current_rec,
                text=text,
                end=now(),
                thinking_sec=self.think_entry.get().strip(),
                devtools_slug=self.slug_entry.get().strip(),
                note=note,
            )
            if not self.current_path.exists():
                save_json(self.current_path, rec)
            self.msg_lbl.config(text=f"已保存（识别到约 {num_count} 个数字）。")
            self.next_item()

        def add_condition(self):
            new_name = simpledialog.askstring("追加条件", "输入新条件名（例如 A-Pro5x-GPT4o-Web）：", parent=self.root)
            if not new_name or not new_name.strip():
                return
            new_name = new_name.strip()
            if new_name in self.cfg["conditions"]:
                messagebox.showinfo("已存在", "该条件名已在计划中。")
                return
            self.cfg["conditions"].append(new_name)
            save_json(CONFIG_PATH, self.cfg)
            self.resume(self.cfg)

        def do_report(self):
            try:
                n_rows, n_merged = generate_report(detector, plan, bank_lines)
            except PermissionError:
                self.msg_lbl.config(text="请先关闭 Excel 中打开的 exp_c_matrix.csv 再试。")
                return
            self.msg_lbl.config(text=f"已更新 exp_c_matrix.csv（{n_rows} 行）与 exp_c_matrix.md（{n_merged} 个完整组）。")

    root = tk.Tk()
    MatrixPanel(root)
    root.mainloop()


if __name__ == "__main__":
    if "--report" in sys.argv:
        rows, merged = generate_report()
        print(f"已更新 {CSV_PATH.name}（{rows} 行）与 {MD_PATH.name}（{merged} 个完整组）。")
    else:
        launch_gui()
