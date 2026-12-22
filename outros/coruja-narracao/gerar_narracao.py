"""Narração do vídeo "Coruja — voo silencioso" (explicativo, 48 s, mesmo estilo do farol e do falcão): uma fala por cena.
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
A pergunta do início soa curiosa. "Escuta o capim" é quase um sussurro, como quem pede silêncio. A pergunta final é um convite simpático."""

# (início na tela s, fim máximo s, texto) — cortes: 0 | 3,9 | 7,8 | 12,6 | 16,5 (cortina) | 21,9 | 26,8 | 32,4 | 37,8 | 42,5 (lua) | ~43,2 (pergunta final)
LINHAS = [
    (0.25, 3.85, "Como a coruja voa quase sem fazer barulho?"),
    (4.10, 7.70, "Escuta o capim… Agora, olha pra cima."),
    (8.00, 12.50, "Asas grandes, corpo leve: ela pode voar devagar."),
    (12.80, 16.60, "Mas olhe de perto as penas da asa."),
    (17.10, 21.80, "Na frente da asa, um pente minúsculo desvia pequenas correntes de ar."),
    (22.10, 26.70, "Na borda de trás, franjas flexíveis ajudam a reduzir o ruído do ar."),
    (27.00, 32.30, "E as penas têm um toque de veludo, que abafa o som de uma pena roçando na outra."),
    (32.90, 37.70, "Com menos ruído das asas, ela ouve melhor a presa."),
    (38.00, 42.40, "Você ouviu o capim… E a coruja?"),
    (43.40, 47.80, "Qual animal você quer ver no próximo vídeo? Conta aqui nos comentários!"),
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
                if e.code != 429 or tentativa == 7:
                    raise
                time.sleep(45)
