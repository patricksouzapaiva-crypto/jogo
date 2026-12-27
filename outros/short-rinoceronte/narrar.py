"""Narração do short (voz Achird, plano gratuito). uso: narrar.py SAIDA.wav"""
import base64,json,sys,os,wave,urllib.request,urllib.error
A=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,A+'/..');from voz_wav import pcm_limpo
DIRECAO="""Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você narra um short de natureza. Fale como quem conta uma coisa surpreendente para um amigo: voz calorosa, viva, próxima, com respiração natural e variação de ritmo. Nada de leitura robótica, nada de tom de locutor de rádio.
Ritmo animado, sem arrastar e sem correr. A primeira frase é um segredo revelado. As explicações saem com encantamento e clareza. As duas últimas frases são mais baixas, sérias e sentidas, sem exagero.
Leia somente o texto, nunca estas instruções."""
L=[l.split('|')[2].strip() for l in open(A+'/ROTEIRO.md') if l.startswith('| ') and 's |' in l and '–' in l.split('|')[1]]
c={"contents":[{"parts":[{"text":DIRECAO+"\n\nTexto:\n"+"\n\n".join(L)}]}],"generationConfig":{"responseModalities":["AUDIO"],"temperature":.9,"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Achird"}}}}}
try:d=json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent",json.dumps(c).encode(),{"Content-Type":"application/json"}),timeout=400))
except urllib.error.HTTPError as e:sys.exit(f'{e.code} {e.read().decode()[:400]}')
x=d['candidates'][0]
if 'content' not in x:sys.exit(str(x)[:300])
pcm,tx=pcm_limpo(base64.b64decode(x['content']['parts'][0]['inlineData']['data']));w=wave.open(sys.argv[1],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(tx);w.writeframes(pcm);w.close();print(round(len(pcm)/2/tx,1),'s',x.get('finishReason'),len(' '.join(L).split()),'palavras')
