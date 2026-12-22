"""Narração do vídeo "Falcão — Voo" (explicativo, 43 s, mesmo estilo do farol): uma fala por cena.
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
A pergunta do início soa curiosa. No mergulho, um pouco mais de energia. A pergunta final é um convite simpático."""

# (início na tela s, fim máximo s, texto) — cortes: 0 | 4,0–4,5 | 7,7 | 12,0 | 16,8 | 23,8 | 29,3 | 33,3 | ~38 (pergunta final)
LINHAS = [
    (0.25, 4.20, "Como o falcão-peregrino passa dos trezentos quilômetros por hora?"),
    (4.60, 7.60, "Lá do alto, ele avista uma presa."),
    (7.90, 11.90, "Então ele mergulha… e a gravidade faz o falcão acelerar."),
    (12.20, 16.70, "Com as asas recolhidas, a resistência do ar diminui."),
    (17.00, 23.70, "No mergulho, o peso puxa para baixo, o arrasto se opõe ao voo… e a sustentação fica de lado."),
    (24.00, 29.20, "A trezentos por hora, ele percorre mais de oitenta metros em um único segundo."),
    (29.50, 33.20, "Para sair do mergulho, ele abre as asas aos poucos."),
    (33.50, 37.60, "A sustentação aumenta… e ele volta a subir."),
    (38.30, 42.80, "Qual animal você quer ver no próximo vídeo? Conta aqui nos comentários!"),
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
