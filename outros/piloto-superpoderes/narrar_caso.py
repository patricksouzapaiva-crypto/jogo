"""Narração de um caso do roteiro (mesma voz e direção da tamarutaca, gratuito), já sem a instrução que o modelo lê em voz alta.
Uso: narrar_caso.py N SAIDA.wav [VOZ]   — N = número da seção no roteiro (5 coruja, 4 falcão, 3 polvo, 2 poraquê, F final)"""
import base64,json,sys,os,wave,re,urllib.request,urllib.error;import numpy as np
A=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[A,A+'/..'];import gerar_narracao as g;from voz_wav import pcm_limpo
N,S=sys.argv[1:3];V=sys.argv[3] if len(sys.argv)>3 else 'Achird'
def linhas(n):
    t=open(A+'/../canal-curiosidades/roteiros/piloto_superpoderes.md').read();t=t[t.index('\n## Final' if n=='F' else f'\n## {n}. ')+1:];t=t[:t.index('\n---')]
    p=' '.join(l[1:].strip() or '\n' for l in t.split('\n') if l.startswith('>'));return [q.strip() for q in p.split('\n') if q.strip()]
D=g.DIRECAO[:g.DIRECAO.index('"No soco."')]+'As piadas são ditas com naturalidade, sem avisar que são piadas. Nas explicações, fale com encantamento e clareza.'
if __name__=='__main__':
    L=linhas(N);c={"contents":[{"parts":[{"text":D+"\n\nTexto:\n"+"\n\n".join(L)}]}],"generationConfig":{"responseModalities":["AUDIO"],"temperature":.9,"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":V}}}}}
    try:d=json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent",json.dumps(c).encode(),{"Content-Type":"application/json"}),timeout=400))
    except urllib.error.HTTPError as e:sys.exit(f'{N} {e.code} {e.read().decode()[:200]}')
    x=d['candidates'][0]
    if 'content' not in x:sys.exit(f'{N} {str(x)[:200]}')
    pcm,tx=pcm_limpo(base64.b64decode(x['content']['parts'][0]['inlineData']['data']));w=wave.open(S,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(tx);w.writeframes(pcm);w.close();print(N,round(len(pcm)/2/tx,1),'s',x.get('finishReason'),len(' '.join(L).split()),'palavras')
