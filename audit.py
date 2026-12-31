import study as s
import csv
from collections import defaultdict
def run():
    c=s.read(s.base/'api.json')
    groups=defaultdict(list)
    missing=[]
    usage=[0,0]
    for p,r in s.schedule('api',c):
        if not p.exists():
            missing.append(p.stem)
            continue
        x=s.read(p)
        if any(x[k]!=v for k,v in r.items()): raise ValueError(p.name)
        groups[x['round'],x['name']].append(x)
        for j,k in enumerate(('input_tokens','output_tokens')):usage[j]+=(x.get('usage') or {}).get(k,0)
    print('missing',len(missing),missing[:2],'tokens',usage)
    with open('audit.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['round','requested','returned','parts','numbers','decision','top1','top2','top3','rank','probability','status'])
        for (i,name),arr in groups.items():
            for b in [[x] for x in arr]+([arr] if len(arr)>1 else []):
                a=s.d.analyze(b)
                labels=[x['display_name'] for x in a['results']]
                rank=labels.index(name)+1 if name in labels else ''
                parts='|'.join(str(x['part']) for x in b)
                nums='|'.join(str(x['parsed_numbers']) for x in a['diagnostics'])
                returned='|'.join(dict.fromkeys(x['returned'] for x in b))
                top=(labels+['']*3)[:3]
                w.writerow([i,name,returned,parts,nums,a['decision'],*top,rank,a['probability'],'|'.join(x['status'] for x in b)])
    print('单条和合并排名见 audit.csv，仅 scored 为完整评分。')
if __name__=='__main__':run()
