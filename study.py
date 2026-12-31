import json,csv,random,sys,hashlib,getpass,os
from datetime import datetime,timezone
from pathlib import Path
from collections import Counter
import lmfpd,httpx
os.chdir(Path(__file__).resolve().parent)
def read(p): return json.loads(Path(p).read_text(encoding='utf8'))
def save(p,o): Path(p).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf8')
def now(): return datetime.now(timezone.utc).isoformat()
plan=read('plan.json')
bank=Path('bank.txt').read_text(encoding='utf8').splitlines()
if hashlib.sha256(Path('bank.bin').read_bytes()).hexdigest()!=bank[1]: sys.exit('参考库校验失败')
d=lmfpd.load(cache='bank.bin',ttl=1e10)
base=Path('private')
base.mkdir(exist_ok=True)
def config(mode):
    p=base/(mode+'.json')
    if p.exists(): return read(p)
    print('参考库 GPT 标签', [x for x in bank[2:] if 'gpt' in x.lower()])
    labels=input('输入官方 API 模型 ID' if mode=='api' else '输入两个账号共有的界面配置名（模型+档位）')
    names=[x.strip() for x in labels.replace('，',',').split(',') if x.strip()]
    if not names or len(set(names))!=len(names):sys.exit('请用逗号分隔不同配置')
    n=int(input('本阶段累计轮数 1-30，建议先 3：'))
    if not 1<=n<=30:sys.exit('轮数错误')
    c=dict(names=names,n=n,created=now(),settings=input('记录固定条件（订阅、工具、推理设置等，不要输入密钥）：'))
    save(p,c)
    return c
def schedule(mode,c):
    rng=random.Random(23179)
    for i,b in enumerate(plan[:c['n']]):
        for j,q in enumerate(b):
            seq=list(enumerate(c['names']))
            rng.shuffle(seq)
            for k,name in seq:
                arms=['API'] if mode=='api' else list('AB' if (i*3+j+k)%2==0 else 'BA')
                for arm in arms:
                    f=base/f'{arm}-{k+1}-{i+1:02}-{j+1}.json'
                    yield f,dict(arm=arm,name=name,round=i+1,part=j+1,**q)
def event(p,state,**fields):
    rec=dict(time=now(),sample=p.stem,state=state,**fields)
    with (base/'events.jsonl').open('a',encoding='utf8') as f:
        print(json.dumps(rec),file=f)
def collect(mode,local_key=None,limit=None):
    c=config(mode)
    todo=[(p,r) for p,r in schedule(mode,c) if not p.exists()]
    if not todo:print('采集已完成');return
    print('待采集',len(todo),'次，配置',c['names'])
    if mode=='api':
        if limit is None:limit=int(input('本次最多发几次请求？可能产生费用，每次最多 4096 输出 token，输入 0 退出：'))
        if limit<=0:return
        key=local_key or os.getenv('OPENAI_API_KEY') or getpass.getpass('仅本机隐藏输入 OpenAI API Key：')
        if not key:return
        todo=todo[:limit]
    else:
        import tkinter as tk
        root=tk.Tk();root.withdraw()
    for p,r in todo:
        print(p.stem,r['arm'],r['name'],flush=True)
        r['start']=now()
        if mode=='api':
            event(p,'sending')
            try:
                resp=httpx.post('https://api.openai.com/v1/responses',headers={'Authorization':'Bearer '+key},
                  json=dict(model=r['name'],input=r['prompt'],store=False,max_output_tokens=4096),timeout=180,follow_redirects=False)
            except httpx.HTTPError as e:
                event(p,'connection_error',kind=type(e).__name__)
                print('连接异常',type(e).__name__,'可能已计费，停止。');break
            if resp.status_code!=200:
                try:code=str(resp.json()['error']['code'])
                except (ValueError,TypeError,KeyError):code='unknown'
                if len(code)>48 or not code.isascii() or not code.replace('_','').isalnum():code='unknown'
                event(p,'http_error',http=resp.status_code,code=code)
                print('HTTP',resp.status_code,code,'停止，详见 private/events.jsonl');break
            try:obj=resp.json()
            except ValueError:
                event(p,'invalid_json');print('响应无法解析，暂停。');break
            r.update(returned=obj.get('model'),status=obj.get('status'),usage=obj.get('usage'),request_id=resp.headers.get('x-request-id'),
                text='\n'.join(t['text'] for item in obj.get('output',[]) for t in item.get('content',[]) if t.get('type')=='output_text'))
        else:
            root.clipboard_clear();root.clipboard_append(r['prompt']);root.update()
            print('题目已复制。请新建对话、粘贴发送，复制完整回答，再回这里按回车。q 暂停，x 记录失败。')
            while True:
                s=input('> ').strip()
                if s=='q':return
                if s=='x':r['text']='';break
                try:t=root.clipboard_get()
                except tk.TclError:t=''
                if t.strip() and t!=r['prompt']:
                    print(t[:50], '… 共',len(t),'字符')
                    if input('回车保存，r 重读：')=='':r['text']=t;break
                else:print('请重新复制回答')
            r['note']=input('异常、工具调用、切换提示或截图名（正常回车）：')
        r['end']=now();save(p,r)
        if mode=='api':event(p,'saved',status=r.get('status'))
        if r.get('status','completed')!='completed':print('响应不完整，已保留并暂停');break
def report():
    counts=Counter()
    rows=[]
    for mode in ['api','web']:
        if not (base/(mode+'.json')).exists():continue
        groups={}
        for p,r in schedule(mode,read(base/(mode+'.json'))):
            arr=groups.setdefault((r['arm'],r['name'],r['round']),[])
            if p.exists():
                x=read(p)
                if any(x[k]!=v for k,v in r.items()):sys.exit('计划与记录不符 '+p.name)
                arr.append(x)
        for key,arr in groups.items():
            if len(arr)<3:continue
            a=d.analyze([dict(text=x['text'],expected_count=x['expected_count']) for x in arr])
            label=a['prediction_name'] if a['decision']=='scored' else '-'
            counts[key[0],key[1],a['decision'],label]+=1
            rows.append([*key,'|'.join(str(x.get('returned','')) for x in arr),a['decision'],label,a['probability'],*[x['display_name'] for x in a['results'][1:3]],*['']*max(0,2-len(a['results'][1:3])),any(x.get('note') or x.get('status','completed')!='completed' for x in arr)])
    with open('summary.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['arm','setting','round','api_returned','decision','top1','bank_probability','top2','top3','review']);w.writerows(rows)
    print('完整三联组',len(rows),'详见 summary.csv')
    for k,v in counts.items():print(*k,v)
if __name__=='__main__':
    mode=input('1 API 校验  2 网页双账号  3 汇总  4 增加轮数：').strip()
    if mode in ['1','2']:
        print('首次配置时多个名称用英文逗号分隔。')
        collect('api' if mode=='1' else 'web')
    if mode=='4':
        m=input('输入 api 或 web：')
        if m not in ['api','web']:sys.exit()
        p=base/(m+'.json');c=read(p);n=int(input('新的累计轮数（不超过30）：'))
        if c['n']<n<=30:c['n']=n;save(p,c)
    report()
    from stats import analyze; analyze()
