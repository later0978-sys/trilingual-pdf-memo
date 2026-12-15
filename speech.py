import io, queue, importlib.util
import sys, pathlib, logging, json, time, threading, re, hashlib, wave, winsound
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
root=Path(__file__).resolve().parent
logging.basicConfig(level=logging.WARNING)
import numpy as np, onnxruntime as ort
from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile
import espeakng_loader as e,os
os.environ['ESPEAK_DATA_PATH']=e.get_data_path()
from phonemizer.backend import EspeakBackend
from phonemizer.backend.espeak.wrapper import EspeakWrapper
EspeakWrapper.set_library(e.get_library_path())
english=EspeakBackend('en-us',with_stress=True)
models=Path(os.getenv('MEMO_MODELS_DIR',root/'models'))
voice_dir = models/'VOICEVOX'
runtime = Onnxruntime.load_once(filename=str(next(voice_dir.rglob('voicevox_onnxruntime.dll'))))
dictionary = Path(importlib.util.find_spec('pyopenjtalk').origin).parent/'dictionary'
japanese = Synthesizer(runtime, OpenJtalk(str(dictionary)), acceleration_mode='CPU', cpu_num_threads=4)
with VoiceModelFile.open(str(voice_dir / '0.vvm')) as voice:
    japanese.load_voice_model(voice)

# VOICEVOX:四国めたん (ノーマル)
style_id = 2

def speak_japanese(text, speed, path):
    text = text.translate(str.maketrans("⻄⻑⻭", "西長歯"))
    if len(text)==1 and 'ぁ' <= text <= 'ゖ':
        text = chr(ord(text)+96)
    query = japanese.create_audio_query(text, style_id)
    query.speed_scale = speed
    audio = japanese.synthesis(query, style_id)
    tmp = path.with_suffix('.tmp')
    tmp.write_bytes(audio)
    tmp.replace(path)
    return path

from vocabulary import lookup, refresh, resources
model=models/'Kokoro-82M-v1.0-ONNX'
vocab=json.loads((model/'tokenizer.json').read_text(encoding='utf8'))['model']['vocab']
opts=ort.SessionOptions()
opts.intra_op_num_threads=4
opts.inter_op_num_threads=1
session=ort.InferenceSession(str(model/'onnx/model_quantized.onnx'),opts,providers=['CPUExecutionProvider'])
english_style=np.fromfile(model/'voices/af_heart.bin',dtype='float32').reshape(-1,256)
cache=root/'speech-cache'
cache.mkdir(exist_ok=True)

def synth(lang,text,speed):
    if lang not in ('en', 'ja'): return None
    variant='voicevox-0171-metan-2' if lang=='ja' else lang
    key=hashlib.sha256(f'{variant}:{text}:{speed}'.encode()).hexdigest()
    path=cache/(key+'.wav')
    if path.exists(): return path
    if lang=='ja':
        return speak_japanese(text, speed, path)
    sound=english.phonemize([text])[0].strip().replace('oʊ','O').replace('eɪ','A').replace('aɪ','I').replace('aʊ','W').replace('ɔɪ','Y').replace('tʃ','ʧ').replace('dʒ','ʤ').replace('ɚ','əɹ')
    ids=[vocab[c] for c in sound if c in vocab][:510]
    if not ids: raise ValueError(text)
    inputs={'input_ids':np.array([[0,*ids,0]],np.int64),'style':english_style[[len(ids)-1]],'speed':np.array([speed],np.float32)}
    audio=session.run(None,inputs)[0].flatten()
    if not np.isfinite(audio).all() or np.max(abs(audio))<0.001: raise ValueError('silent')
    tmp=path.with_suffix('.tmp')
    with wave.open(str(tmp),'wb') as out:
        out.setparams((1,2,24000,0,'NONE','NONE'))
        out.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())
    tmp.replace(path)
    return path

def playback_audio(path):
    with wave.open(str(path), 'rb') as source:
        params = source.getparams()
        frames = source.readframes(params.nframes)
    # Both engines emit signed 16-bit PCM. Keep every original sample.
    samples = np.frombuffer(frames, dtype='<i2').astype(np.int32)
    active = np.flatnonzero(np.abs(samples) > 32)
    trailing = (len(samples) - 1 - active[-1]) // params.nchannels if active.size else 0
    extra = max(0, round(params.framerate * 0.42) - trailing)
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as output:
        output.setparams(params)
        output.writeframes(frames + bytes(extra * params.nchannels * params.sampwidth))
    return buffer.getvalue()

pending = queue.Queue(maxsize=1)

def play_next(path):
    # Keep only the latest pending selection when browsing quickly.
    try:
        pending.get_nowait()
    except queue.Empty:
        pass
    pending.put_nowait(path)

def player():
    while True:
        path = pending.get()
        try:
            winsound.PlaySound(playback_audio(path), winsound.SND_MEMORY | winsound.SND_NODEFAULT)
        except Exception:
            logging.exception('playback')

class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(dict(service='Kokoro-Memo',pid=os.getpid())).encode())
    def log_message(self,*args): pass

if __name__=='__main__':
    if '--test' in sys.argv:
        refresh()
        for lang,text in [('en','where'),('ja','どこ'),('ja','あ')]:
            path=synth(lang,text,1.0)
            assert len(playback_audio(path))>1000
            print('OK',lang,path.name)
        sys.exit()
    server=HTTPServer(('127.0.0.1',8743),Health)
    request=resources/'click.txt'
    last=request.stat().st_mtime_ns if request.exists() else 0
    refresh(edited=True)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    print('ready',os.getpid())
    threading.Thread(target=player, daemon=True).start()
    while True:
        time.sleep(.035)
        try:
            if not request.exists(): continue
            stamp=request.stat().st_mtime_ns
            if stamp==last: continue
            parts=request.read_text().split()
            if len(parts)!=3: continue
            x,y,speed=map(float,parts)
            last=stamp
            rate=root/'speech-rate.txt'
            if rate.exists(): speed=float(rate.read_text())
            refresh(edited=True)
            word=lookup(x,y)
            if word and word[0] in ('en','ja'):
                path=synth(*word,max(.6,min(1.4,speed)))
                play_next(path)
        except Exception:
            logging.exception('memo')
            time.sleep(.3)
