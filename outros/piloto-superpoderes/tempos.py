"""Tempo de cada palavra. Uso: tempos.py voz.wav voz.json"""
import sys,json,wave,numpy as np
from faster_whisper import WhisperModel
w=wave.open(sys.argv[1]);r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
n=int(len(x)*16000/r);x=np.interp(np.arange(n)*r/16000,np.arange(len(x)),x).astype(np.float32)
m=WhisperModel('small',compute_type='int8',cpu_threads=4)
s,_=m.transcribe(x,language='pt',word_timestamps=True)
W=[(k.word.strip(),round(k.start,2),round(k.end,2)) for y in s for k in y.words]
json.dump(W,open(sys.argv[2],'w'),ensure_ascii=False);print(' '.join(f"{a}@{b}" for a,b,c in W))
