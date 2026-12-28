"""transcreve.py a.wav [b.wav ...] -> a.json com [palavra, começo, fim]"""
import sys,wave,json,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8',cpu_threads=4)
for a in sys.argv[1:]:
    w=wave.open(a);r=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    n=int(len(x)*16000/r);x=np.interp(np.arange(n)*r/16000,np.arange(len(x)),x).astype(np.float32)
    s,_=m.transcribe(x,language='pt',word_timestamps=True);W=[(k.word.strip(),round(k.start,2),round(k.end,2)) for y in s for k in y.words]
    json.dump(W,open(a[:-3]+'json','w'),ensure_ascii=False);print(a,len(W),flush=True)
