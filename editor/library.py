import re, sqlite3, unicodedata, sys
from contextlib import closing
from pathlib import Path
from collections import defaultdict
import pymupdf as fitz
ROOT=Path(__file__).resolve().parent
DB=ROOT/'vocab.sqlite'
sys.path.insert(0,str(ROOT.parent))
import vocabulary as memo
FIELDS=('zh','en','ja','kana','category')

def clean(s):
    return unicodedata.normalize('NFKC',s).translate(str.maketrans('⻄⻑⻭∕','西長歯/')).strip()

def extract():
    doc=fitz.open(memo.pdf)
    page=doc[0]
    spans=[s for b in page.get_text('dict',flags=0)['blocks'] for l in b['lines'] for s in l['spans']]
    headers=[(s['bbox'][1],clean(s['text'])) for s in spans if s['color']==1724299 and s['bbox'][1]>800]
    cells=sorted((d['rect'] for d in page.get_drawings() if d['type']=='f' and d['rect'].y0>850 and 109<d['rect'].width<110 and d['rect'].height>5),key=lambda r:(r.y0,r.x0))
    grid=defaultdict(list)
    for s in spans:
        x,y,r,b=s['bbox']
        if y<855 or s['color'] not in (2236962,2379384,2645044): continue
        col=int(((x+r)/2-23.25)/109.47)
        grid[col].append(((y+b)/2,clean(s['text'])))
    words=[]
    for i in range(0,len(cells),15):
        group=cells[i:i+15]
        name=next(t for y,t in reversed(headers) if y<group[0].y0)
        for col in range(5):
            values=[]
            for line,rect in enumerate(group[col::5]):
                parts=[s for y,s in grid[col] if rect.y0<=y<rect.y1]
                values.append((' ' if line==1 else '').join(parts))
            if not any(values): continue
            zh,en,ja=values
            assert all(values),values
            readings=re.findall(r'\(([^()]*)\)',ja)
            kana=' / '.join(readings)
            if not kana and re.fullmatch('[ぁ-ヿ /]+',ja): kana=ja
            ja=re.sub(r'\([^()]*\)','',ja).strip()
            words.append((zh,en,ja,kana,name.split('(')[0].strip()))
    for _,title in headers:
        num=int(re.search(r'\d+',title)[0])
        assert sum(w[-1]==title.split('(')[0].strip() for w in words)==num,title
    return words

def initialize():
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('create table if not exists words(id integer primary key,zh text,en text,ja text,kana text,category text,rev integer default 1)')
        db.execute('begin immediate')
        if not db.execute('select count(*) from words').fetchone()[0]:
            db.executemany('insert into words(zh,en,ja,kana,category) values(?,?,?,?,?)',extract())

def rows():
    with closing(sqlite3.connect(DB)) as db, db:
        db.row_factory=sqlite3.Row
        return [dict(r) for r in db.execute('select * from words order by id')]
