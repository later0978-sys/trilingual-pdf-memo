import ctypes
import subprocess
import tkinter as tk
import unicodedata
from pathlib import Path

folder = Path(__file__).resolve().parent
memo = folder.parents[2]
user = ctypes.windll.user32
title = '搜尋詞彙 · 英日中'

def normalize(value):
    text = unicodedata.normalize('NFKC', value).casefold().translate(str.maketrans('⻄⻑⻭','西長歯'))
    return ''.join(chr(ord(c)-96) if 'ァ' <= c <= 'ヶ' else c for c in text if not c.isspace())

def read_words():
    labels = (folder/'labels.inc').read_text(encoding='utf16').splitlines()[1:]
    boxes = (folder/'boxes.txt').read_text().splitlines()
    words = []
    last = {}
    for i,(label,box) in enumerate(zip(labels,boxes),1):
        value = label.partition('=')[2]
        left,top,*_ = map(float,box.split())
        if not value or top-last.get((left,value),-100)<32:
            continue
        last[left,value]=top
        words.append((i,value,normalize(value)))
    return words

def matches(words,query):
    key=normalize(query)
    if not key:
        return []
    return sorted((w for w in words if key in w[2]),key=lambda w:(w[2]!=key,not w[2].startswith(key),len(w[2])))

def jump(index):
    subprocess.run([str(memo/'Rainmeter.exe'),'!CommandMeasure','Reader',f'FindWord({index})','Vocabulary'],cwd=memo)

def main():
    user.SetProcessDPIAware()
    existing=user.FindWindowW(None,title)
    if existing:
        user.ShowWindow(existing,9)
        user.SetForegroundWindow(existing)
        return
    words=read_words()
    root=tk.Tk()
    root.title(title)
    root.configure(bg='#f3f7fc',padx=12,pady=12)
    root.resizable(False,False)
    root.attributes('-topmost',True)
    x,y=root.winfo_pointerxy()
    x=max(0,min(x-190,root.winfo_screenwidth()-414))
    y=max(0,min(y+26,root.winfo_screenheight()-420))
    root.geometry(f'390x340+{x}+{y}')
    query=tk.StringVar()
    entry=tk.Entry(root,textvariable=query,font=('Microsoft JhengHei UI',15),relief='flat',
                   highlightthickness=2,highlightcolor='#276fae',fg='#17416e')
    entry.pack(fill='x',ipady=5)
    status=tk.Label(root,bg='#f3f7fc',fg='#365575',font=('Microsoft JhengHei UI',10),anchor='w')
    status.pack(fill='x',pady=5)
    bar=tk.Scrollbar(root)
    bar.pack(side='right',fill='y')
    rows=tk.Listbox(root,font=('Microsoft JhengHei UI',13),activestyle='none',relief='flat',
                    selectbackground='#205b92',selectforeground='white',fg='#183751',
                    exportselection=False,yscrollcommand=bar.set)
    rows.pack(fill='both',expand=True)
    bar.config(command=rows.yview)
    results=[]
    def update(*_):
        results[:]=matches(words,query.get())
        rows.delete(0,'end')
        for i,value,_ in results:
            rows.insert('end','  '+value)
        if results:
            rows.selection_set(0)
            rows.see(0)
            status.config(text=f'{len(results)} 筆結果　↑ ↓ 選擇　Enter 定位')
        else:
            status.config(text='查無詞彙，請換個關鍵字' if query.get() else '輸入中文、英文、日文或假名')
    def move(step):
        if results:
            current=rows.curselection() or (0,)
            index=max(0,min(len(results)-1,current[0]+step))
            rows.selection_clear(0,'end')
            rows.selection_set(index)
            rows.see(index)
        return 'break'
    def choose(event):
        if not rows.curselection(): return
        index=rows.curselection()[0]
        if event.widget==rows and event.num==1:
            bounds=rows.bbox(index)
            if not bounds or not bounds[1]<=event.y<bounds[1]+bounds[3]: return
        jump(results[index][0])
        root.destroy()
    query.trace_add('write',update)
    entry.bind('<Down>',lambda e:move(1))
    entry.bind('<Up>',lambda e:move(-1))
    rows.bind('<ButtonRelease-1>',choose)
    root.bind('<Return>',choose)
    root.bind('<Escape>',lambda e:root.destroy())
    update()
    root.after(80,entry.focus_force)
    root.mainloop()

if __name__=='__main__':
    main()
