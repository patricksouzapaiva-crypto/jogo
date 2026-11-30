"""Ep. 14 Krampus — linha do tempo da voz (30/11): junta as seções narradas com intervalos entre elas (virada de cartão,
música) e abre PAUSAS dramáticas depois de certas palavras (batidas, silêncio). Corta sempre no fim da palavra, com
borda suave (nunca corte seco). Saída: /tmp/claude-0/kr/voz_final.wav + voz_final.json (palavras com tempo global e
seção) + marcas.json (onde cada pausa/seção começa, para a trilha e a montagem).
Uso: python3 voz.py"""
import json, re
from pathlib import Path
import numpy as np
import soundfile as sf

N = Path("/tmp/claude-0/kr/narracao"); SAI = Path("/tmp/claude-0/kr")
SECOES = ["gancho", "vigia", "c02", "c03", "c05", "c09", "c12", "c16", "c20", "ultimo", "fecho"]
INICIO = 2.0                                  # sino + vento antes da primeira palavra
ENTRE = {"vigia": 2.5, "c02": 3.0, "c03": 4.0, "c05": 4.5, "c09": 4.5, "c12": 4.5, "c16": 5.0, "c20": 5.5, "ultimo": 5.5, "fecho": 2.5}   # 30/11: respiros maiores entre cartões (vídeo ≥ 10 min)
# (seção, palavra normalizada, ocorrência, segundos de pausa, nome da marca)
PAUSAS = [("gancho", "antigo", 1, 0.8, None), ("c02", "inferno", 1, 1.2, None), ("c03", "parou", 1, 1.6, "ninguem_parou"), ("c05", "nome", 1, 0.6, "sinos_param"),
          ("c05", "rio", 1, 1.5, "rio"), ("c09", "necessario", 1, 1.5, None), ("c09", "casco", 1, 1.6, "casco"),
          ("c12", "reconheceu", 1, 1.5, "reconheceu"), ("c16", "estrada", 1, 0.8, "sinos_longe"),
          ("c16", "caminho", 1, 1.2, "sinos_perto"), ("c16", "portao", 1, 2.2, "sinos_portao"),
          ("c16", "vezes", 1, 3.6, "tres_batidas"), ("c16", "respondeu", 1, 1.5, "ninguem"),
          ("c20", "vazia", 1, 2.2, "cama_vazia"), ("c20", "anos", 1, 2.4, "oito_anos"),
          ("ultimo", "hoje", 1, 1.5, "carimbo"), ("ultimo", "hora", 1, 3.8, "batidas_aqui"), ("ultimo", "vezes", 1, 1.2, None),
          ("fecho", "respondeu", 1, 2.0, "nao_abri"), ("fecho", "fora", 1, 1.8, None)]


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
