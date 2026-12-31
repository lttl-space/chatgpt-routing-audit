import csv, json, random, hashlib, lmfpd
from pathlib import Path
d=lmfpd.load(cache="bank.bin",ttl=1e10)
print(d.built_at)
Path("bank.txt").write_text(str(d.built_at)+"\n"+hashlib.sha256(Path("bank.bin").read_bytes()).hexdigest()+"\n"+"\n".join(x[1] for x in d._scorer.models),encoding="utf8")
if not Path("plan.json").exists():
    plan=[lmfpd.generate_challenges() for _ in range(30)]
    Path("plan.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding="utf8")
plan=json.loads(Path("plan.json").read_text(encoding="utf8"))
rng=random.Random(20261231)
from collections import Counter
counts=Counter()
with open("controls.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f)
    w.writerow(["control","round","decision","prediction","probability"])
    for kind in ["uniform","odd","cycle"]:
        for i,b in enumerate(plan):
            out=[]
            for q in b:
                n=q["expected_count"]
                nums=[rng.randint(1,355) if kind=="uniform" else rng.randrange(1,356,2) if kind=="odd" else 1+j%355 for j in range(n)]
                out.append(dict(text=", ".join(map(str,nums)),expected_count=n))
            a=d.analyze(out)
            counts[kind,a["decision"],a["prediction"]]+=1
            w.writerow([kind,i+1,a["decision"],a["prediction"],a["probability"]])
print(counts)
