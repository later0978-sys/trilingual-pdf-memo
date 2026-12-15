"""Generate a portable Rainmeter skin and its word hit map from vocabulary.pdf."""
from pathlib import Path
import json, re, shutil, sys
import pymupdf
import vocabulary as v

def build():
    templates=v.root/'skin'
    v.resources.mkdir(parents=True, exist_ok=True)
    def source(name):
        return (templates/name).read_text(encoding='utf8')
    def unicode_ini(path,data):
        path.write_text(data,encoding='utf16')
    if not (v.memo/'Rainmeter.ini').exists():
        unicode_ini(v.memo/'Rainmeter.ini',source('Rainmeter.ini'))
    pythonw=str(Path(sys.executable).with_name('pythonw.exe'))
    feedback=source('feedback.inc').replace('@PYTHONW@',pythonw)
    if not (v.memo/'Plugins/MemoDrag.dll').exists():
        feedback=feedback[:feedback.index('[DragY]')]+'[DragY]\nMeasure=Calc\nFormula=0\n'+feedback[feedback.index('[Rail]'):]
    unicode_ini(v.resources/'feedback.inc',feedback)
    shutil.copyfile(templates/'find_word.pyw',v.resources/'find_word.pyw')
    v.entries.clear()
    starts=[]
    meters=[]
    height=0
    with pymupdf.open(v.pdf) as doc:
        for page in doc:
            v.index(page,height)
            scale=1100/page.rect.width
            pix=page.get_pixmap(matrix=pymupdf.Matrix(scale,scale))
            for y in range(0,pix.height,1500):
                h=min(1500,pix.height-y)
                part=pymupdf.Pixmap(pymupdf.csRGB,(0,y,1100,y+h),False)
                part.copy(pix,part.irect)
                starts.append(height)
                n=len(starts)
                part.save(str(v.resources/f'strip{n}.png'))
                meters.append(f"""[Strip{n}]
Meter=Image
Container=Viewport
ImageName=#@#strip{n}.png
W=#Width#
H=(Round({height+h}*#Width#/1100)-Round({height}*#Width#/1100))
Y=(Round({height}*#Width#/1100))
""")
                height+=h
    if height<=1551 or not v.entries:
        raise ValueError('Expected the supplied tall, text-based vocabulary PDF')
    v.export_hints()
    (v.resources/'words.json').write_text(json.dumps(v.entries),encoding='utf8')
    head=re.sub(r'Total=\d+',f'Total={len(starts)}',source('Memo.ini'))
    head=head.replace('@PYTHONW@',pythonw).replace('@EDITOR@',str(v.root/'editor/server.py'))
    unicode_ini(v.skin/'Memo.ini',head+''.join(meters)+'[Feedback]\n@include=#@#feedback.inc\n')
    code=re.sub(r'local starts = .*','local starts = {'+', '.join(map(str,starts))+'}',source('reader.lua'))
    code=re.sub(r'limit = math.floor\(\d+','limit = math.floor('+str(height),code)
    (v.resources/'reader.lua').write_text(code,encoding='utf8')
    # Restore the original hit map after rebuilding the PDF skin. Keep the editor database.
    (v.resources/'editor.json').unlink(missing_ok=True)
    print(len(starts),'strips;',len(v.entries),'click regions')

if __name__=='__main__':
    build()
