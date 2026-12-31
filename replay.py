"""Rescore the paired web samples using the study's local reference snapshot."""
import csv
import hashlib
import json
from pathlib import Path

import lmfpd

root = Path(__file__).resolve().parent
bank = root / "bank.bin"
digest = (root / "bank.txt").read_text(encoding="utf8").splitlines()[1]
if not bank.exists() or hashlib.sha256(bank.read_bytes()).hexdigest() != digest:
    raise SystemExit("Missing or mismatched bank.bin. See README.md for snapshot requirements.")
detector = lmfpd.load(cache=str(bank), ttl=1e10)
plan = json.loads((root / "plan.json").read_text(encoding="utf8"))
data = json.loads((root / "results/web-numbers.json").read_text(encoding="utf8"))
samples = {}
for row in data:
    arm, r, i = row["arm"], row["round"], row["part"]
    samples[arm, r, i, row["source"]] = dict(
        text=" ".join(map(str, row["numbers"])),
        expected_count=plan[r-1][i-1]["expected_count"],
    )

def score(arm, r, parts, alternate=False):
    batch = [samples[arm, r, i, "conversation" if alternate and i == 2 else "collection"]
             for i in parts]
    result = detector.analyze(batch)
    return [arm, r, "+".join(map(str, parts)), "alternate" if alternate else "original",
            result["decision"], result["results"][0]["display_name"], result["probability"]]

rows = []
for arm in "AB":
    for r in (1, 2):
        for parts in ([1], [2], [3], [1, 2, 3]):
            rows.append(score(arm, r, parts))
for parts in ([2], [1, 2, 3]):
    rows.append(score("B", 2, parts, alternate=True))
with (root / "web-replay.csv").open("w", encoding="utf8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["arm", "round", "parts", "record", "decision", "top1", "bank_probability"])
    writer.writerows(rows)
print("Wrote web-replay.csv")
