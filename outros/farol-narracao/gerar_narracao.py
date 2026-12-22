"""Narração do vídeo "Farol — Vista do Convés" (explicativo, 30 s): uma fala por cena, cada uma encaixada no tempo da cena.
Voz: TTS do Gemini pelo proxy do ambiente (plano gratuito, nenhuma chave no código).
Uso: python3 gerar_narracao.py PASTA [VOZ]   -> PASTA/linha_NN.wav
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "kuchisake-narracao"))
import gerar_narracao as G  # só leitura: reaproveita falar()/com_espera()
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from voz_wav import pcm_limpo   # sem isto o selo C2PA do fim do arquivo vira chiado

DIRECAO = """Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você é o narrador de um vídeo curto de curiosidades científicas: voz calorosa, clara e envolvente, com um leve tom de
encantamento, como quem revela um segredo interessante. Ritmo natural e firme, sem pressa e sem tom de locutor de rádio.
Fale como uma pessoa de verdade contando algo que acha bonito: respiração natural, entonação viva, pequenas variações
de ritmo, sorriso na voz. Nada de leitura robótica ou monótona. Deixe uma pausa curta entre as frases.
A pergunta do início soa curiosa. A última frase é dita mais devagar e com carinho, fechando a história."""

# (início na tela em s, fim máximo em s, texto) — cenas: 0 | 3,47 | 8,57 | 13,10 | 17,47 | 24,97 | 30
LINHAS = [  # v3: inícios deslocados até 0,35 s dos cortes para TODAS as frases caberem na velocidade natural (sem esticar)
    (0.20, 3.75, "Como um farol pisca… sem nunca apagar?"),
    (3.85, 5.80, "A lâmpada fica sempre acesa."),
    (5.90, 9.00, "A lente concentra a luz em um único feixe."),
    (9.10, 13.35, "E o conjunto de lentes gira, sem parar, ao redor da lâmpada."),
    (13.45, 18.05, "Os feixes varrem o mar. E quando um deles alcança o barco…"),
    (18.15, 24.45, "Do convés, a luz parece piscar. Um clarão… e, logo depois, escuro de novo."),
    (24.55, 29.95, "O ritmo dos clarões ajuda os navegantes a identificar cada farol."),
    # v5: a frase do encerramento entra na MESMA chamada (mesmo modelo, mesma voz, mesmo timbre da narração)
    (30.45, 37.00, "Da próxima vez que você vir um farol piscando… lembre: ele nunca apagou."),
]

if os.environ.get("SEM_FECHO") == "1":  # narração aprovada (7 frases) e quadro final só com texto + música
    LINHAS = LINHAS[:7]

PROMPT = ("Read aloud in Brazilian Portuguese (never European Portuguese), as a warm, curious science-documentary "
          "narrator revealing an interesting secret. Natural, steady pace. Leave a short pause between sentences.")


def falar_dirigido(voz, saida):
    """v6: o jeito dos outros vídeos narrados (Kuchisake, Yuki-onna...): direção de atuação + "Texto:" numa chamada só,
    no modelo principal. Sem direção a leitura sai correta mas fria ("voz de IA")."""
    return G.falar(DIRECAO, "\n\n".join(t for _, _, t in LINHAS), voz, saida, 0.9)


def falar_tudo(voz, saida):
    """Uma chamada só, só com o texto: com qualquer instrução junto o modelo lê a instrução em voz alta. Depois separo por frase."""
    texto = "\n\n".join(t for _, _, t in LINHAS)
    corpo = {"contents": [{"parts": [{"text": texto}]}],
             "generationConfig": {"responseModalities": ["AUDIO"], "temperature": 0.6,
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
    import base64, json, urllib.request, wave
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{G.MODELO}:generateContent",
        data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.load(r)
    pcm, _ = pcm_limpo(base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]))
    with wave.open(saida, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    return len(pcm) / 48000


if __name__ == "__main__":
    pasta = sys.argv[1]
    import time, urllib.error
    for voz in sys.argv[2:] or ["Charon"]:
        for tentativa in range(8):  # plano gratuito: limite por minuto (429) -> espera e tenta de novo
            try:
                print(voz, f"{(falar_dirigido if os.environ.get('DIRIGIDO', '1') == '1' else falar_tudo)(voz, os.path.join(pasta, f'narracao_{voz}.wav')):.1f} s", flush=True); break
            except urllib.error.HTTPError as e:
                if e.code != 429 or tentativa == 7:
                    raise
                time.sleep(45)
