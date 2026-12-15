import pymupdf, unicodedata, re, json
from pathlib import Path
root=Path(__file__).resolve().parent
pdf=root/'vocabulary.pdf'
memo=root/'Rainmeter'
skin=memo/'Skins/Vocabulary'
resources=skin/'@Resources'
entries=[]
def lookup(x,y):
    for left,top,right,bottom,word in entries:
        if left<=x<right and top<=y<bottom:
            return tuple(word)

def index(page,offset):
    scale=1100/page.rect.width
    cells={}
    row=-100
    prev=None
    lines=[line for block in page.get_text('dict',flags=0)['blocks'] for line in block['lines']]
    for line in sorted(lines,key=lambda l:(round(l['bbox'][1]),l['bbox'][0])):
        span=line['spans'][0]
        lang={2236962:'zh',2379384:'en',2645044:'ja'}.get(span['color'])
        if not lang: continue
        x,y,r,b=line['bbox']
        text=unicodedata.normalize('NFKC',''.join(s['text'] for s in line['spans'] if s['color']==span['color'])).strip()
        if not text: continue
        kana=lang=='zh' and re.fullmatch('[ぁ-ヿ]+',text)
        if kana: lang='ja'
        cols=10 if kana else 5
        step=(page.rect.width-46.5)/cols
        col=int(((x+r)/2-23.25)/step)
        if lang!=prev or y-row>17:
            cells={}
        prev=lang
        row=y
        if col not in cells: cells[col]=[lang,'']
        word=cells[col]
        word[1]+= (' ' if word[1] and lang=='en' else '')+text
        left=23.25+step*col
        entries.append((left*scale,(y-2)*scale+offset,(left+step)*scale,(b+2)*scale+offset,word))
    for *_,word in entries:
        word[1]=re.sub(r'\(([^()]*)\)', '',word[1]).replace('∕',', ').replace('/',', ').strip()


def export_hints():
    labels = ['[Variables]']
    boxes = []
    for i,(left,top,right,bottom,word) in enumerate(entries,1):
        labels.append(f'Hint{i}={word[1]}')
        boxes.append(f'{left} {top} {right} {bottom}')
    (resources/'labels.inc').write_text('\n'.join(labels),encoding='utf16')
    (resources/'boxes.txt').write_text('\n'.join(boxes),encoding='ascii')


# Release builds always read the click map of the original PDF.
_loaded=None
def refresh(edited=False):
    global entries, _loaded
    snapshot=resources/'editor.json'
    path=snapshot if edited and snapshot.is_file() else resources/'words.json'
    stamp=(path, path.stat().st_mtime_ns)
    if stamp!=_loaded:
        entries=json.loads(path.read_text(encoding='utf8'))
        _loaded=stamp
