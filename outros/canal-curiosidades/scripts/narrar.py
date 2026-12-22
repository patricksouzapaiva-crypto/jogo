#!/usr/bin/env python3
"""Narração pelo Google AI Studio (Gemini TTS), uma fala por cena — assim sabemos a duração exata de cada cena
para encaixar as imagens.

Uso:
  narrar.py amostra  pasta  VOZ1,VOZ2,...      -> gera o gancho com cada voz (para escolher)
  narrar.py roteiro  roteiro.md pasta VOZ      -> gera cena_01.wav ... e duracoes.json
"""
import base64, io, json, os, re, sys, time, wave
import requests
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "..", ".."))
from voz_wav import pcm_limpo   # sem isto o selo C2PA do fim do arquivo vira chiado

MODELO = os.environ.get("MODELO", "gemini-3.8-flash-tts")
# direção no formato do TTS do Gemini: notas do diretor + transcrição (texto solto antes da fala era lido em voz
# alta, e instrução de sistema não é aceita por este modelo)
ESTILO = ("### NOTAS DO DIRETOR\n"
          "Narrador de canal brasileiro de curiosidades e mistérios. Português do Brasil, voz envolvente, ritmo ágil "
          "mas claro, tom de quem conta um segredo intrigante, pausas curtas de suspense, toque de humor seco.\n\n"
          "### TRANSCRIÇÃO (leia só isto)\n")
GANCHO = ("Existe um livro com mais de 600 anos que nenhum ser humano consegue ler. "
          "Nem linguistas, nem espiões da Segunda Guerra… nem inteligência artificial.")


def falar(texto, voz, saida, tentativas=4):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent"
    corpo = {"contents": [{"parts": [{"text": ESTILO + texto}]}],
             "generationConfig": {"responseModalities": ["AUDIO"],
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
    for k in range(tentativas):
        r = requests.post(url, headers={"x-goog-api-key": "proxy"}, json=corpo, timeout=300)
        cand = r.json().get("candidates", [{}])[0] if r.status_code == 200 else {}
        if r.status_code == 200 and "content" not in cand:
            print("  sem áudio:", cand.get("finishReason"), flush=True)
        elif r.status_code == 200:
            p = cand["content"]["parts"][0]["inlineData"]
            pcm, taxa = pcm_limpo(base64.b64decode(p["data"]), p.get("mimeType", ""))
            m = re.search(r"rate=(\d+)", p.get("mimeType", ""))
            if m:
                taxa = int(m.group(1))
            with wave.open(saida, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(taxa); w.writeframes(pcm)
            return len(pcm) / 2 / taxa
        else:
            print("  status", r.status_code, r.text[:200], flush=True)
        time.sleep(10 * (k + 1))
    raise SystemExit("falhou: " + texto[:60])


def cenas(md):
    """linhas da tabela do roteiro: | # | NARRAÇÃO | TELA | IMAGENS |"""
    out = []
    for linha in open(md):
        c = [x.strip() for x in linha.strip().strip("|").split("|")]
        if len(c) >= 3 and c[0].isdigit():
            out.append((int(c[0]), c[1]))
    return out


if __name__ == "__main__":
    modo = sys.argv[1]
    if modo == "amostra":
        pasta = sys.argv[2]; os.makedirs(pasta, exist_ok=True)
        for voz in sys.argv[3].split(","):
            d = falar(GANCHO, voz, f"{pasta}/amostra_{voz}.wav")
            print(voz, round(d, 1), "s", flush=True)
    else:
        md, pasta, voz = sys.argv[2:5]; os.makedirs(pasta, exist_ok=True)
        dur_f = f"{pasta}/duracoes.json"
        dur = json.load(open(dur_f)) if os.path.exists(dur_f) else {}
        for n, texto in cenas(md):
            arq = f"{pasta}/cena_{n:02d}.wav"
            if os.path.exists(arq) and str(n) in dur:
                continue
            dur[str(n)] = round(falar(texto, voz, arq), 2)
            json.dump(dur, open(dur_f, "w"), indent=1)
            print(n, dur[str(n)], "s", flush=True)
        print("total", round(sum(dur.values()) / 60, 2), "min")
