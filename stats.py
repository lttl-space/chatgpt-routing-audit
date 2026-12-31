import csv,math,collections
from pathlib import Path
def analyze():
    rows=list(csv.DictReader(open('summary.csv',encoding='utf-8-sig')))
    cm=collections.Counter((r['setting'],r['api_returned'],r['decision'],r['top1']) for r in rows if r['arm']=='API')
    with open('confusion.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['requested','returned_triplet','decision','predicted','groups'])
        for k,n in cm.items():w.writerow([*k,n])
    if not Path('targets.csv').exists():return
    targets=list(csv.DictReader(open('targets.csv',encoding='utf-8-sig')))
    with open('pairs.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['setting','target','all_rounds_seen','valid_pairs','both','A_only','B_only','neither','A_minus_B','exact_p_exploratory'])
        for t in targets:
            target=t['target']
            if not target:continue
            x={(r['arm'],r['round']):r for r in rows if r['arm'] in ('A','B') and r['setting']==t['setting']}
            ids=set(i for arm,i in x)
            ct=collections.Counter()
            for i in ids:
                a,b=(x.get((arm,i),{}) for arm in 'AB')
                if a.get('decision')==b.get('decision')=='scored':
                    ct[a['top1']==target,b['top1']==target]+=1
            u,v=ct[True,False],ct[False,True]
            n=sum(ct.values())
            p=min(1,2*sum(math.comb(u+v,k) for k in range(min(u,v)+1))/2**(u+v))
            w.writerow([t['setting'],target,len(ids),n,ct[True,True],u,v,ct[False,False],(u-v)/n if n else '',p if n else ''])
if __name__=='__main__':analyze()
