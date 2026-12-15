import json, os, re, shutil, subprocess
from pathlib import Path
from collections import defaultdict
import pymupdf as fitz
from library import memo
import tempfile
from contextlib import ExitStack
from math import ceil

def lines(text,font,size,width):
    result=[]
    current=''
    for c in text:
        if font.text_length(current+c,fontsize=size)>width and c not in '）)':
            result.append(current)
            current=''
        current+=c
    return result+[current]

def build(data):
    doc=fitz.open()
    original=fitz.open(memo.pdf)
    height=842
    first=doc.new_page(width=595,height=height)
    clip=fitz.Rect(0,0,595,837)
    first.insert_image(clip,pixmap=original[0].get_pixmap(matrix=fitz.Matrix(2,2),clip=clip))
    memo.entries=[]
    memo.index(original[0],0)
    stride=ceil(height*1100/595)
    boxes=[e for e in memo.entries if e[1]<1545]
    groups=defaultdict(list)
    for item in data: groups[item['category']].append(item)
    font_dir=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    def font(name,fallback):
        path=font_dir/name
        return fitz.Font(fontfile=str(path)) if path.is_file() else fitz.Font(fallback)
    fonts=[font('msjhbd.ttc','china-t'),font('arial.ttf','helv'),font('YuGothM.ttc','japan')]
    sizes=[10,9,9]
    colors=[(0.14,0.17,0.2),(0.14,0.3,0.47),(0.15,0.39,0.2)]
    fills=[(.98,.98,.98),(.93,.96,.99),(.94,.97,.94)]
    y=height
    cell=109.5
    scale=1100/595
    for category,items in groups.items():
        for start in range(0,len(items),5):
            group=items[start:start+5]
            layout=[]
            for entry in group:
                ja=entry['ja']
                kana=entry['kana']
                if kana and kana!=ja:
                    parts=ja.split('/')
                    readings=kana.split('/')
                    if len(parts)==len(readings):
                        ja='／'.join(a.strip()+'（'+b.strip()+'）' for a,b in zip(parts,readings))
                    else:
                        ja+=f'（{kana}）'
                layout.append([lines(t,fonts[k],sizes[k],cell-6) for k,t in enumerate((entry['zh'],entry['en'],ja))])
            heights=[max(len(col[k]) for col in layout)*12+8 for k in range(3)]
            new=y+sum(heights)+(24 if not start else 0)>height-16
            if new:
                page=doc.new_page(width=595,height=height)
                y=16
            if new or not start:
                title=f'{category} （{len(items)} 個）'
                writer=fitz.TextWriter(page.rect)
                writer.append((23,y+14),title,font=fonts[0],fontsize=12)
                writer.write_text(page,color=(.09,.31,.55))
                y+=22
            for k,h in enumerate(heights):
                writer=fitz.TextWriter(page.rect)
                for col,content in enumerate(layout):
                    x=23.25+col*cell
                    page.draw_rect((x,y,x+cell,y+h),color=(.79,.82,.85),fill=fills[k],width=.4)
                    font=fonts[k]
                    for j,line in enumerate(content[k]):
                        dx=(cell-font.text_length(line,fontsize=sizes[k]))/2
                        writer.append((x+dx,y+(h-len(content[k])*12)/2+10+j*12),line,font=font,fontsize=sizes[k])
                    field=('zh','en','ja')[k]
                    base=(len(doc)-1)*stride
                    boxes.append((x*scale,base+y*scale,(x+cell)*scale,base+(y+h)*scale,[field,group[col][field]]))
                writer.write_text(page,color=colors[k])
                y+=h
            y+=6
    return doc,boxes

def export(data):
    doc,_=build(data)
    doc.subset_fonts()
    return doc.tobytes(garbage=4,deflate=True)

def sync(data,skin=memo.skin,live=True):
    if not (skin/'Memo.ini').is_file() or (live and not (memo.memo/'Rainmeter.exe').is_file()):
        raise ValueError('請先安裝可攜版 Rainmeter 並執行 build.py，再同步桌面。詞庫仍保留在本機。')
    doc,boxes=build(data)
    res=skin/'@Resources'
    ini=skin/'Memo.ini'
    script=res/'reader.lua'
    with tempfile.TemporaryDirectory(dir=skin) as folder:
        stage=Path(folder)
        offset=0
        meters=[]
        starts=[]
        for i,page in enumerate(doc,1):
            pix=page.get_pixmap(matrix=fitz.Matrix(1100/595,1100/595))
            pix.save(str(stage/f'editor{i}.png'))
            starts.append(offset)
            end=offset+pix.height
            meters.append(f'[Strip{i}]\nMeter=Image\nContainer=Viewport\nImageName=#@#editor{i}.png\nW=#Width#\nH=(Round({end}*#Width#/1100)-Round({offset}*#Width#/1100))\nY=(Round({offset}*#Width#/1100))\n')
            offset=end
        old=ini.read_text(encoding='utf16')
        head=old.split('[Strip1]')[0]
        head=re.sub(r'Total=\d+',f'Total={len(starts)}',head)
        head=re.sub(r'Page=\d+','Page=1',head)
        code=re.sub(r'local starts = .*','local starts = {'+', '.join(map(str,starts))+'}',script.read_text(encoding='utf8'))
        code=re.sub(r'limit = math.floor\(\d+','limit = math.floor('+str(offset),code)
        (stage/'reader.lua').write_text(code,encoding='utf8')
        (stage/'Memo.ini').write_text(head+''.join(meters)+'[Feedback]\n@include=#@#feedback.inc\n',encoding='utf16')
        labels=['[Variables]']
        positions=[]
        for i,(l,t,r,b,word) in enumerate(boxes,1):
            labels.append(f'Hint{i}='+word[1].translate(str.maketrans('#[]','＃［］')))
            positions.append(f'{l} {t} {r} {b}')
        (stage/'labels.inc').write_text('\n'.join(labels),encoding='utf16')
        (stage/'boxes.txt').write_text('\n'.join(positions),encoding='ascii')
        marker=stage/'editor.json'
        marker.write_text(json.dumps(boxes),encoding='ascii')
        targets=[f for f in stage.iterdir() if f!=marker]+[marker]
        with ExitStack() as rollback:
            for f in targets:
                dest=ini if f.name=='Memo.ini' else res/f.name
                if dest.exists():
                    previous=stage/(f.name+'.bak')
                    shutil.copy2(dest,previous)
                    rollback.callback(os.replace,previous,dest)
                else:
                    rollback.callback(dest.unlink,missing_ok=True)
                os.replace(f,dest)
            if live:
                subprocess.run([str(memo.memo/'Rainmeter.exe'),'!Refresh','Vocabulary'],cwd=memo.memo,check=True,timeout=12)
            rollback.pop_all()
    return len(starts)
