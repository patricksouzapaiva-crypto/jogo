"""Narração do vídeo "Anatomia de Anime 01 — Squirtle" (explicativo do usuário): uma fala por cena.
Do jeito que deu voz humana nos outros vídeos: modelo principal do Gemini TTS, direção de atuação + "Texto:" numa
chamada só (frases separadas depois pelo Whisper). Plano gratuito, nenhuma chave no código (proxy do ambiente).
Uso: python3 gerar_narracao.py PASTA [VOZ ...]   -> PASTA/narracao_VOZ.wav
"""
import base64, json, os, sys, time, urllib.error, urllib.request, wave
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from voz_wav import pcm_limpo   # sem isto o selo C2PA do fim do arquivo vira chiado

MODELO = os.environ.get("MODELO_TTS", "gemini-3.8-flash-tts")   # o alternativo (2.5) soa robótico: não usar

DIRECAO = """Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você é o narrador de um vídeo curto e divertido que investiga poderes de anime com ciência: voz calorosa, clara e envolvente, com um leve
tom de encantamento, como quem revela um segredo interessante a um amigo. Fale como uma pessoa de verdade:
respiração natural, entonação viva, pequenas variações de ritmo, sorriso na voz. Nada de leitura robótica ou
monótona, nada de tom de locutor de rádio. Deixe uma pausa curta entre as frases.
O nome "Squirtle" se pronuncia "Esquârtou", como na dublagem brasileira.
A pergunta do início soa curiosa e brincalhona. "O jato dispara" tem energia. "Só sobrou uma gota" é engraçado, com carinho.
A pergunta final é um convite simpático."""

# (início na tela s, fim máximo s, texto)
LINHAS = [
    (0.25, 3.60, "De onde o Squirtle tira tanta água?"),
    (4.10, 7.90, "E se esse poder existisse de verdade?"),
    (8.35, 13.00, "A água ficaria em duas bolsas, com trezentos mililitros de cada lado."),
    (13.18, 18.00, "Os músculos apertam, a pressão aumenta… e a água sobe pelo canal."),
    (18.35, 21.90, "Aí a válvula se abre… e o jato dispara!"),
    (22.08, 27.48, "Quanto tempo duraria? A duzentos mililitros por segundo… só três segundos."),
    (27.75, 30.60, "Agora, imagine estar na mira!"),
    (31.30, 35.30, "Na natureza, quem domina esse truque é o peixe-arqueiro."),
    (35.45, 40.12, "A água que sai depois viaja mais rápido… e alcança a ponta do jato."),
    (40.32, 45.02, "Ela se concentra logo antes do impacto… e derruba o inseto na água."),
    (45.35, 48.40, "E o Squirtle? Só sobrou uma gota."),
    (49.00, 53.60, "Qual poder de anime a gente investiga agora? Conta nos comentários!"),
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
