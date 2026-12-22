"""Narração do vídeo "Poraquê — 860 volts" (explicativo, Superpoderes Reais 01): uma fala por cena.
Do jeito que deu voz humana nos outros vídeos: modelo principal do Gemini TTS, direção de atuação + "Texto:" numa
chamada só (frases separadas depois pelo Whisper). Plano gratuito, nenhuma chave no código (proxy do ambiente).
Uso: python3 gerar_narracao.py PASTA [VOZ ...]   -> PASTA/narracao_VOZ.wav
"""
import base64, json, os, sys, time, urllib.error, urllib.request, wave
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from voz_wav import pcm_limpo   # sem isto o selo C2PA do fim do arquivo vira chiado

MODELO = os.environ.get("MODELO_TTS", "gemini-3.8-flash-tts")   # o alternativo (2.5) soa robótico: não usar

DIRECAO = """Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você é o narrador de um vídeo curto de curiosidades sobre o poraquê, o peixe-elétrico da Amazônia: voz calorosa, clara e envolvente, com um leve
tom de encantamento, como quem revela um segredo interessante a um amigo. Fale como uma pessoa de verdade:
respiração natural, entonação viva, pequenas variações de ritmo, sorriso na voz. Nada de leitura robótica ou
monótona, nada de tom de locutor de rádio. Deixe uma pausa curta entre as frases.
A palavra "poraquê" tem acento no final: po-ra-QUÊ.
A pergunta do início soa curiosa e cheia de suspense. "Só zero vírgula quinze volt" é quase um segredo. "Disparam juntas" tem energia.
"Imagine estar na água com ele" é brincalhão, com um arrepio. A pergunta final é um convite simpático."""

# (início na tela s, fim máximo s, texto)
LINHAS = [
    (0.35, 4.80, "Como um peixe consegue soltar oitocentos e sessenta volts?"),
    (5.30, 12.00, "Por dentro, quase todo o corpo do poraquê é uma bateria, com três órgãos elétricos."),
    (12.50, 17.70, "Cada célula funciona como uma pilha bem fraquinha: só zero vírgula quinze volt."),
    (18.20, 24.10, "Mas são cerca de seis mil em fila… e a força de uma se soma à da outra."),
    (24.50, 28.90, "O cérebro dá a ordem… e todas disparam juntas!"),
    (29.50, 37.60, "O maior choque já medido chegou a oitocentos e sessenta volts: quase quatro tomadas de duzentos e vinte."),
    (38.00, 41.90, "Agora, imagine estar na água com ele!"),
    (42.40, 48.20, "Na caça, o choque trava os músculos da presa… e ele engole o peixe inteiro."),
    (48.60, 53.80, "E com choques bem fraquinhos, ele sente tudo ao redor, mesmo na água escura."),
    (54.20, 59.30, "E tem mais: esse peixe precisa subir à superfície para respirar."),
    (59.90, 64.00, "Qual animal a gente investiga agora? Conta nos comentários!"),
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
