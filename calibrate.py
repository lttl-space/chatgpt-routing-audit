import getpass,sys
import study as s
from stats import analyze

def choose(ids):
    exact=[x for x in s.bank[2:] if x.startswith('gpt-') and '/' not in x and x in ids]
    preferred=['gpt-6.2-astra','gpt-6.2-sol','gpt-6-luna','gpt-5.4','gpt-5.5','gpt-4o']
    return sorted(exact,key=lambda x:preferred.index(x) if x in preferred else len(preferred))

def setup(names):
    print(f'共 {len(names)} 个 API 型号可与本地独立 GPT 标签直接对应：')
    for i,name in enumerate(names,1): print(i,name)
    while True:
        a=input('选择编号（例如 1,2,3），回车默认前三个，ALL 全选，Q 退出：').strip().upper()
        if a=='Q':return
        if not a: selected=names[:3]
        elif a=='ALL':selected=names
        else:
            try: indices=[int(x) for x in a.replace('，',',').split(',')]
            except ValueError:indices=[]
            if not indices or len(set(indices))!=len(indices) or not all(1<=i<=len(names) for i in indices):
                print('编号无效或重复，请重新选择。');continue
            selected=[names[i-1] for i in indices]
        break
    while True:
        a=input(f'每个型号测几轮？每轮共 {3*len(selected)} 次请求。输入 1–{len(s.plan)}，回车默认 3，Q 退出：').strip().upper() or '3'
        if a=='Q':return
        if a.isdecimal() and len(a)<=2 and 1<=int(a)<=len(s.plan):return selected,int(a)
        print('轮数无效，请重新输入。')

def confirm(total):
    while True:
        a=input(f'输入 RUN 启动（最多 {total} 次），或 RUN 数字 限制请求数，回车取消：').strip().upper().split()
        if not a or a==['Q']:return 0
        if a==['RUN']:return total
        if len(a)==2 and a[0]=='RUN' and a[1].isdecimal() and len(a[1])<=6 and 1<=int(a[1])<=total:return int(a[1])
        print('尚未开始。单独输入数字不会发请求。请用 RUN 或 RUN 加空格和请求上限。')

def main():
    if not sys.stdin.isatty():sys.exit('请在本机终端运行')
    path=s.base/'api.json'
    if path.exists():
        c=s.read(path)
        if not any(not p.exists() for p,r in s.schedule('api',c)):
            print('已完成，重新生成汇总');return
    key=getpass.getpass('仅输入新建的 OpenAI 项目密钥（输入时不显示）：').strip()
    if not key or not key.isascii() or any(x.isspace() for x in key):sys.exit('密钥为空或格式异常')
    if not path.exists():
        try:
            res=s.httpx.get('https://api.openai.com/v1/models',headers={'Authorization':'Bearer '+key},timeout=30,follow_redirects=False)
            if res.status_code!=200:sys.exit('读取模型列表失败 HTTP '+str(res.status_code))
            names=choose({x['id'] for x in res.json()['data']})
        except (s.httpx.HTTPError,ValueError,KeyError):
            sys.exit('未能读取模型列表。未发起推理请求。')
        if not names:sys.exit('没有可直接对应的独立标签，停止。')
        choice=setup(names)
        if not choice:print('已取消，未发送推理请求。');return
        names,n=choice
        c=dict(names=names,n=n,created=s.now(),settings='API default reasoning, no tools, 4096 output cap')
    total=sum(not p.exists() for p,r in s.schedule('api',c))
    print('型号',c['names'],'剩余请求',total,'每次最多 4096 输出 token。')
    print('无法确认赠金额度，可能产生自费。请核对余额、模型价格及适用范围。')
    print('每个型号每轮需要 3 条回复。各型号交叉采样，中途暂停可能暂时没有完整组。')
    limit=confirm(total)
    if not limit:print('已取消，未发送推理请求。');return
    if not path.exists():s.save(path,c)
    s.collect('api',local_key=key,limit=limit)
    remaining=sum(not p.exists() for p,r in s.schedule('api',c))
    print('本次新增记录',total-remaining,'条，计划剩余',remaining,'条。', '再次启动可续跑。' if remaining else '采集计划已结束，请查看评分状态。')
if __name__=='__main__':
    try:main()
    finally:
        if (s.base/'api.json').exists():
            from audit import run
            run()
        s.report();analyze()
