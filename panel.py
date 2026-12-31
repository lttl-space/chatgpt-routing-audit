import tkinter as tk
from tkinter import ttk,messagebox
import re
import study as s
from stats import analyze

class Panel:
    def __init__(self,root):
        self.root=root
        root.title('双账号指纹实验')
        root.attributes('-topmost',True)
        self.frame=ttk.Frame(root,padding=14)
        self.frame.pack(fill='both',expand=True)
        self.path=s.base/'web.json'
        if self.path.exists():
            self.resume(s.read(self.path))
            return
        self.label('两个账号相同的客户端、模型和档位',True)
        self.name=ttk.Entry(self.frame,width=42)
        self.name.pack(fill='x',pady=5)
        self.label('按屏幕填写，例如 桌面端 · 模型名 · High')
        self.label('每个配置的轮数（1 轮共 6 次回答）')
        self.n=ttk.Spinbox(self.frame,from_=1,to=len(s.plan),width=6)
        self.n.set('1')
        self.n.pack(anchor='w')
        self.label('A = Pro 5×      B = Plus\n开始后题目会替换剪贴板内容。')
        self.button('开始并复制第一题',self.start)
    def label(self,t,big=False):
        w=ttk.Label(self.frame,text=t,wraplength=350,font=('Microsoft YaHei UI',12 if big else 10))
        w.pack(anchor='w',pady=4)
        return w
    def button(self,t,cmd):
        w=ttk.Button(self.frame,text=t,command=cmd)
        w.pack(fill='x',pady=4)
        return w
    def start(self):
        name=self.name.get().strip()
        n=self.n.get()
        if not name or not n.isdecimal() or len(n)>2 or not 1<=int(n)<=len(s.plan):
            return messagebox.showwarning('检查设置','请输入一个实际配置名及有效轮数。')
        if not self.path.exists():
            s.save(self.path,dict(names=[name],n=int(n),created=s.now(),settings='A Pro 5x, B Plus; floating panel'))
        self.resume(s.read(self.path))
    def resume(self,c):
        for w in self.frame.winfo_children():w.destroy()
        self.seq=list(s.schedule('web',c))
        self.arm=self.label('',True)
        self.progress=self.label('')
        self.label('新建对话 → 粘贴并发送 → 复制完整回答')
        self.button('重新复制题目',self.copy)
        self.note=ttk.Entry(self.frame)
        self.label('备注（可选，工具调用或切换提示）')
        self.note.pack(fill='x')
        self.button('粘贴并保存回答，复制下一题',self.record)
        self.button('记录拒答或异常文本',lambda:self.record(True))
        self.msg=self.label('')
        self.next()
    def copy(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.r['prompt'])
        self.msg.config(text='题目已复制，可随时关闭并续跑。')
    def next(self):
        for i,(p,r) in enumerate(self.seq):
            if p.exists():continue
            self.p=p
            self.r=dict(r,start=s.now())
            self.arm.config(text=('A · Pro 5×' if r['arm']=='A' else 'B · Plus')+'   '+r['name'])
            self.progress.config(text=f'第 {i+1}/{len(self.seq)} 条    第 {r["round"]} 轮 · 题 {r["part"]}/3')
            self.note.delete(0,'end')
            self.copy()
            return
        for w in self.frame.winfo_children():w.destroy()
        self.label('采集完成，记录已保存在 private。',True)
        self.button('重新生成汇总',self.report)
        self.msg=self.label('')
        self.report()
    def report(self):
        try:s.report();analyze()
        except PermissionError:
            self.msg.config(text='请关闭 Excel 中打开的汇总表，再点击重新生成。');return
        self.msg.config(text='评分结果已保存到 summary.csv')
    def record(self,exception=False):
        try:t=self.root.clipboard_get().strip()
        except tk.TclError:t=''
        if not t or t==self.r['prompt'].strip() or 'sk-proj-' in t:
            self.msg.config(text='未保存，请复制当前回答后重试。');return
        if not exception and len(re.findall(r'\d+',t))<80:
            self.msg.config(text='数字太少，请核对回答。拒答请选异常文本。');return
        if exception and not messagebox.askyesno('保存异常文本',f'确认这是本题回答？\n{t[:80]}'):return
        note=('异常 ' if exception else '')+self.note.get()
        if self.p.exists():self.next();return
        s.save(self.p,dict(self.r,text=t,end=s.now(),note=note))
        self.next()
if __name__=='__main__':
    root=tk.Tk()
    Panel(root)
    root.mainloop()
