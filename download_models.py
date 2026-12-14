"""Download upstream model files on demand. Never commit the resulting directory."""
import hashlib
import shutil
import tarfile
from pathlib import Path
from urllib.request import urlopen, Request
from http.client import HTTPException
import time

models=Path(__file__).resolve().parent/'models'
kokoro='Kokoro-82M-v1.0-ONNX/'
hf='https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/1939ad2a8e416c0acfeecc08a694d14ef25f2231/'
files=[
    (kokoro+'tokenizer.json',hf+'tokenizer.json','77a02c8e164413299b4b4c403b14f8e0e1c1b727db4d46a09d6327b861060a34'),
    (kokoro+'voices/af_heart.bin',hf+'voices/af_heart.bin','d583ccff3cdca2f7fae535cb998ac07e9fcb90f09737b9a41fa2734ec44a8f0b'),
    (kokoro+'onnx/model_quantized.onnx',hf+'onnx/model_quantized.onnx','fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478'),
    ('VOICEVOX/0.vvm','https://raw.githubusercontent.com/VOICEVOX/voicevox_vvm/2c47eb0db00acf5a6dbcc3a6e887d726f9b04d5d/vvms/0.vvm','ecd35374d4182cd883cba5040376f7f888cc6ba248b1c2f4cea07cdb34bb1318'),
    ('VOICEVOX/runtime.tgz','https://github.com/VOICEVOX/onnxruntime-builder/releases/download/voicevox_onnxruntime-1.17.3/voicevox_onnxruntime-win-x64-1.17.3.tgz','32b07e7c6c59030434b54eb0255912510942faf193c7a14e0e1a168db5796265'),
]

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    print('Kokoro af_heart + VOICEVOX (Shikoku Metan). See README.md for terms.')
    for name,url,expected in files:
        dest=models/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        if dest.is_file() and digest(dest)==expected:
            print('OK',name)
            continue
        print('Downloading',name,flush=True)
        tmp=dest.with_suffix('.part')
        for attempt in range(5):
            if tmp.exists() and digest(tmp)==expected:
                break
            size=tmp.stat().st_size if tmp.exists() else 0
            try:
                req=Request(url,headers={'Range':f'bytes={size}-'} if size else {})
                with urlopen(req,timeout=90) as src:
                    append=src.status==206 and src.headers.get('Content-Range','').startswith(f'bytes {size}-')
                    with tmp.open('ab' if append else 'wb') as f:
                        shutil.copyfileobj(src,f)
            except (OSError,HTTPException) as e:
                if getattr(e,'code',0)==416:
                    tmp.unlink(missing_ok=True)
                if attempt==4:raise
                time.sleep(attempt+1)
        if not tmp.exists() or digest(tmp)!=expected:
            raise ValueError('Incomplete file or SHA-256 mismatch: '+name)
        tmp.replace(dest)
    runtime=models/'VOICEVOX/voicevox_onnxruntime.dll'
    with tarfile.open(models/'VOICEVOX/runtime.tgz') as tgz:
        member='voicevox_onnxruntime-win-x64-1.17.3/lib/voicevox_onnxruntime.dll'
        with tgz.extractfile(member) as f:
            data=f.read()
        if not runtime.exists() or runtime.read_bytes()!=data:
            runtime.write_bytes(data)
    print('Models ready.')

if __name__=='__main__':
    main()
