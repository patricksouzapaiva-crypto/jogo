"""Ep. 15 Junji Ito — linha do tempo da voz (01/12; molde do voz.py do Krampus): junta as seções narradas com intervalos entre elas (virada de cartão,
música) e abre PAUSAS dramáticas depois de certas palavras (batidas, silêncio). Corta sempre no fim da palavra, com
borda suave (nunca corte seco). Saída: /tmp/claude-0/kr/voz_final.wav + voz_final.json (palavras com tempo global e
seção) + marcas.json (onde cada pausa/seção começa, para a trilha e a montagem).
Uso: python3 voz.py"""
import json, re
from pathlib import Path
import numpy as np
import soundfile as sf

N = Path("/tmp/claude-0/ji/narracao"); SAI = Path("/tmp/claude-0/ji")
SECOES = ["b1_abertura", "b2_janela", "b3_montanha", "b4_outras", "b5_tomie1", "b6_tomie2", "b7_fecho"]
INICIO = 2.5                                  # a janela escura antes da primeira palavra
ENTRE = {"b2_janela": 3.5, "b3_montanha": 4.0, "b4_outras": 3.5, "b5_tomie1": 4.5, "b6_tomie2": 2.0, "b7_fecho": 2.5}
# (seção, palavra normalizada, ocorrência, segundos de pausa, nome da marca)
PAUSAS = [("b1_abertura", "vai", 1, 1.2, None), ("b1_abertura", "vem", 2, 1.8, "ela_vem"), ("b1_abertura", "morrer", 1, 1.6, "nao_morre"),
          ("b2_janela", "cortina", 1, 2.0, "abre_cortina"), ("b2_janela", "chegando", 1, 1.8, "janela_chega"),
          ("b2_janela", "alguem", 2, 1.4, None),
          ("b3_montanha", "sozinho", 1, 1.2, None), ("b3_montanha", "volta", 1, 1.4, "nao_volta"), ("b3_montanha", "entra", 2, 2.2, "ele_entra"),
          ("b3_montanha", "devagar", 2, 2.0, "saindo"),
          ("b4_outras", "publicou", 1, 1.0, None),
          ("b5_tomie1", "coracao", 1, 1.6, "coracao"), ("b5_tomie1", "sabe", 3, 1.4, None),
          ("b6_tomie2", "inteira", 1, 1.6, "inteira"), ("b6_tomie2", "todos", 1, 1.4, None),
          ("b7_fecho", "papel", 1, 1.4, None), ("b7_fecho", "deixa", 1, 1.6, None)]


def norm(w):
    import unicodedata
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def main():
    partes, palavras, marcas = [], [], {}; t = INICIO; sr = None
    partes.append(None)
    for sec in SECOES:
        wav = N / f"{sec}.wav"
        if not wav.exists(): print("falta", sec); continue
        x, sr = sf.read(str(wav), dtype="float32", always_2d=True); x = x.mean(1)
        ws = json.load(open(N / f"{sec}.json"))
        t += ENTRE.get(sec, 0); marcas[sec] = round(t, 2)
        cortes = []                                      # (tempo local do corte, pausa, marca)
        cont = {}
        for w, a, b in ws:
            k = norm(w); cont[k] = cont.get(k, 0) + 1
            for s, p, oc, dur, nome in PAUSAS:
                if s == sec and k == p and cont[k] == oc: cortes.append((b + 0.12, dur, nome))
        pos, desl = 0.0, 0.0; segs = []
        for c, dur, nome in sorted(cortes):
            segs.append((pos, c, desl)); desl += dur
            if nome: marcas[nome] = round(t + c + (desl - dur), 2)
            pos = c
        segs.append((pos, len(x) / sr, desl))
        for a, b, d in segs:
            y = x[int(a * sr):int(b * sr)].copy(); f = int(0.03 * sr)
            if len(y) > 2 * f: y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
            partes.append((t + a + d, y))
        for w, a, b in ws:
            d = max([dd for aa, bb, dd in segs if aa <= a] or [0])
            palavras.append((w, round(t + a + d, 3), round(t + b + d, 3), sec))
        t += len(x) / sr + desl
    total = t + 6.0
    voz = np.zeros(int(total * sr), np.float32)
    for p in partes[1:]:
        i = int(p[0] * sr); voz[i:i + len(p[1])] += p[1]
    sf.write(str(SAI / "voz_final.wav"), voz, sr)
    json.dump(palavras, open(SAI / "voz_final.json", "w"), ensure_ascii=False)
    marcas["fim_voz"] = round(t, 2); json.dump(marcas, open(SAI / "marcas.json", "w"), ensure_ascii=False, indent=1)
    print(f"voz {t:.1f}s"); print(marcas)


if __name__ == "__main__":
    main()
