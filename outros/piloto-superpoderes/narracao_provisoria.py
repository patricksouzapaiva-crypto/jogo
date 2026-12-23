"""Voz provisória (gemini-3.1-flash-tts-preview, gratuito). Uso: narracao_provisoria.py VOZ SAIDA.wav"""
import json,urllib.request,sys,base64,wave,re
sys.path[:0]=['/home/user/jogo/outros','/home/user/jogo/outros/piloto-superpoderes'];import gerar_narracao as g
from voz_wav import pcm_limpo
voz,saida=sys.argv[1:3]
D="Narre em português do Brasil, para um vídeo de curiosidades sobre animais. Tom simpático, animado e sorridente, como um amigo contando uma história incrível. Ritmo ágil e natural, com pausas de suspense nas reticências:"
c={"contents":[{"role":"user","parts":[{"text":D+"\n\n"+"\n\n".join(g.LINHAS)}]}],"generationConfig":{"responseModalities":["AUDIO"],"speechConfig":{"languageCode":"pt-BR","voiceConfig":{"prebuiltVoiceConfig":{"voiceName":voz}}}}}
r=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-tts-preview:generateContent",json.dumps(c).encode(),{"Content-Type":"application/json"})
try:
    d=json.load(urllib.request.urlopen(r,timeout=280));x=d['candidates'][0]
    if 'content' not in x:sys.exit(voz+' '+str(x)[:200])
    pcm,tx=pcm_limpo(base64.b64decode(x["content"]["parts"][0]["inlineData"]["data"]))
    w=wave.open(saida,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(tx);w.writeframes(pcm);w.close();print(voz,round(len(pcm)/2/tx,1),x.get('finishReason'),len(x['content']['parts']))
except urllib.error.HTTPError as e:print(voz,e.code,e.read().decode()[:300])
