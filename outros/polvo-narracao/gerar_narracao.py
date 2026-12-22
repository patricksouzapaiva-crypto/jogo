"""Narração do vídeo "Polvo — como ele some" (explicativo, mesmo estilo do farol, do falcão e da coruja): uma fala por cena.
Do jeito que deu voz humana nos outros vídeos: modelo principal do Gemini TTS, direção de atuação + "Texto:" numa
chamada só (frases separadas depois pelo Whisper). Plano gratuito, nenhuma chave no código (proxy do ambiente).
Uso: python3 gerar_narracao.py PASTA [VOZ ...]   -> PASTA/narracao_VOZ.wav
"""
import base64, json, os, sys, time, urllib.error, urllib.request, wave
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from voz_wav import pcm_limpo   # sem isto o selo C2PA do fim do arquivo vira chiado

MODELO = os.environ.get("MODELO_TTS", "gemini-3.8-flash-tts")   # o alternativo (2.5) soa robótico: não usar

DIRECAO = """Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você é o narrador de um vídeo curto de curiosidades sobre a natureza: voz calorosa, clara e envolvente, com um leve
tom de encantamento, como quem revela um segredo interessante a um amigo. Fale como uma pessoa de verdade:
respiração natural, entonação viva, pequenas variações de ritmo, sorriso na voz. Nada de leitura robótica ou
monótona, nada de tom de locutor de rádio. Deixe uma pausa curta entre as frases.
A pergunta do início soa curiosa. Explique o mecanismo com clareza, saboreando cada descoberta. "Vê só uma pedra" é quase um segredo.
A pergunta final é um convite simpático."""

# (início na tela s, fim máximo s, texto)
LINHAS = [
    (0.30, 5.25, "Como o polvo some bem na sua frente?"),
    (5.60, 10.45, "Na pele, ele tem milhares de bolsinhas de cor: os cromatóforos."),
    (10.75, 16.65, "Em volta de cada uma, pequenos músculos puxam… a bolsinha abre, e a cor aparece."),
    (17.00, 22.65, "A ordem sai do cérebro e corre pelos nervos. Por isso, ele muda em menos de um segundo."),
    (23.00, 27.85, "Mais fundo na pele, outras células refletem a luz e completam o disfarce."),
    (28.15, 35.55, "E ainda há músculos que levantam a pele em pontinhas, as papilas. O liso vira áspero, como pedra."),
    (35.95, 40.45, "O predador passa bem perto… e vê só uma pedra."),
    (40.75, 45.75, "E o mais curioso: tudo indica que o polvo não enxerga cores."),
    (46.10, 50.65, "Então, como ele acerta o tom? A ciência ainda investiga."),
    (51.20, 55.85, "Qual animal você quer ver no próximo vídeo? Conta aqui nos comentários!"),
]


def falar(voz, saida, temperatura=0.9):
    texto = "\n\n".join(t for _, _, t in LINHAS)
    corpo = {"contents": [{"parts": [{"text": f"{DIRECAO}\n\nTexto:\n{texto}"}]}],
             "generationConfig": {"responseModalities": ["AUDIO"], "temperature": temperatura,
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent",
                                 data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.load(r)
    pcm, _ = pcm_limpo(base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]))
    with wave.open(saida, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    return len(pcm) / 48000


if __name__ == "__main__":
    pasta = sys.argv[1]; os.makedirs(pasta, exist_ok=True)
    for voz in sys.argv[2:] or ["Sadaltager"]:
        for tentativa in range(8):   # plano gratuito: limite por minuto (429) -> espera e tenta de novo
            try:
                print(voz, f"{falar(voz, os.path.join(pasta, f'narracao_{voz}.wav')):.1f} s", flush=True); break
            except urllib.error.HTTPError as e:
                if e.code not in (429, 500, 503) or tentativa == 7:
                    raise
                time.sleep(45)
