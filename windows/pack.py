"""Build a self-contained data file for the Windows reader, using local TTS."""
from pathlib import Path
import sys, re, zipfile, wave, hashlib
from io import BytesIO

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import vocabulary as v
import speech

def main():
    v.refresh()
    folder = ROOT/'dist'
    folder.mkdir(exist_ok=True)
    index, seen, failed = [], {}, []
    with zipfile.ZipFile(folder/'book.zip','w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for n, path in enumerate(sorted(v.resources.glob('strip*.png'),key=lambda p:int(p.stem[5:])),1):
            z.write(path,f'{n}.png',compress_type=zipfile.ZIP_STORED)
        z.write(v.pdf,'vocabulary.pdf',compress_type=zipfile.ZIP_STORED)
        for i,(l,t,r,b,(lang,text)) in enumerate(v.entries):
            if i==0:continue  # title is not a word
            text=re.sub(r'\s*,\s*',', ',text.strip()).replace('\t',' ')
            audio=''
            if lang in ('en','ja'):
                key=(lang,text)
                if key not in seen:
                    try:
                        path=speech.synth(lang,text,1.0)
                        data=speech.playback_audio(path)
                        with wave.open(BytesIO(data),'rb') as w:
                            assert w.getnchannels()==1 and w.getsampwidth()==2
                            pcm=w.readframes(w.getnframes())
                            assert any(pcm) and len(pcm)>4000
                        name=f'audio/{len(seen)}.wav'
                        z.writestr(name,data)
                        seen[key]=name
                    except Exception as error:
                        failed.append((i,lang,text,str(error)))
                        print('FAILED',failed[-1],flush=True)
                        continue
                audio=seen[key]
            index.append('\t'.join([*(str(round(x)) for x in (l,t,r,b)),lang,text,audio]))
            if i%100==0:print(i,len(seen),flush=True)
        if failed:raise ValueError(failed)
        z.writestr('words.tsv','\n'.join(index))
    print('Done',len(index),len(seen), (folder/'book.zip').stat().st_size)

if __name__=='__main__':main()
