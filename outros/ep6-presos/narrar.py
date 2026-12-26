"""Narração do episódio 6 (voz Achird, plano gratuito). narrar.py SAIDA.wav TITULO [TITULO ...]  — título = começo da seção no ROTEIRO.md ("Gancho", "6.", "Final")
Várias seções numa chamada só saem com o mesmo timbre. O modelo costuma ler a direção em voz alta antes: cortar depois."""
import base64,json,sys,os,wave,urllib.request,urllib.error
A=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,A+'/..');from voz_wav import pcm_limpo
DIRECAO="""Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você narra um canal de curiosidades no YouTube, para toda a família. Fale como quem conta uma história inacreditável para um amigo: voz calorosa, viva, rápida e bem-humorada, com sorriso, respiração natural e muita variação de ritmo. Nada de leitura robótica, nada de tom de locutor de rádio.
Ritmo animado, sem arrastar. Reticências são pausas de suspense de verdade, de cerca de um segundo. Frases curtas de desafio são ditas olhando no olho de quem assiste, com provocação simpática. As piadas são ditas com naturalidade, sem avisar que são piadas. Nas explicações, fale com encantamento e clareza.
Este episódio conta casos reais de animais que foram parar na polícia: conte cada um como um caso policial levado a sério demais, com humor seco, e deixe a voz mudar quando a verdade aparece. Quando a história é triste, fale mais baixo e com carinho.
A frase "Mamãe, polícia!" é gritada depressa, fina e esganiçada, imitando um papagaio. Só essa frase.
Pronúncias: Teresina é te-re-ZI-na. Piauí é pi-au-Í. Arapiraca é a-ra-pi-RA-ca. Mumbai é mum-BAI. Penka é PÊN-ca. Katya é CÁ-tia. Cazaquistão é ca-za-quis-TÃO."""
def linhas(n):
    t=open(A+'/ROTEIRO.md').read();t=t[t.index(f'\n## {n}')+1:];t=t.split('\n---')[0];p=' '.join(l[1:].strip() or '\n' for l in t.split('\n') if l.startswith('>'));return [q.strip() for q in p.split('\n') if q.strip()]
L=[l for n in sys.argv[2:] for l in linhas(n)]
if os.environ.get('TRECHO'):L=[l for l in L if any(l.startswith(k) for k in os.environ['TRECHO'].split('|'))]  # só estes parágrafos (conserto)
c={"contents":[{"parts":[{"text":DIRECAO+"\n\nTexto:\n"+"\n\n".join(L)}]}],"generationConfig":{"responseModalities":["AUDIO"],"temperature":.9,"speechConfig":{"voiceConfig":{"prebuiltVoiceConfig":{"voiceName":"Achird"}}}}}
try:d=json.load(urllib.request.urlopen(urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent",json.dumps(c).encode(),{"Content-Type":"application/json"}),timeout=400))
except urllib.error.HTTPError as e:sys.exit(f'{e.code} {e.read().decode()[:400]}')
x=d['candidates'][0]
if 'content' not in x:sys.exit(str(x)[:300])
pcm,tx=pcm_limpo(base64.b64decode(x['content']['parts'][0]['inlineData']['data']));w=wave.open(sys.argv[1],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(tx);w.writeframes(pcm);w.close();print(round(len(pcm)/2/tx,1),'s',x.get('finishReason'),len(' '.join(L).split()),'palavras')
