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
# v6 (01/12): o roteiro novo (base do usuário). A v5 está em /tmp/claude-0/ji/narracao_v5.
SECOES = ["b1_abertura", "b2_pesadelo", "b3_janela", "b4_tomie1", "b5_tomie2", "b6_regras", "b7_fecho"]
INICIO = 2.0                                  # a cortina antes da primeira palavra
ENTRE = {"b2_pesadelo": 3.0, "b3_janela": 4.0, "b4_tomie1": 4.0, "b5_tomie2": 2.5, "b6_regras": 3.5, "b7_fecho": 3.0}
# (seção, palavra normalizada, ocorrência, segundos de pausa, nome da marca)
PAUSAS = [("b1_abertura", "quarto", 2, 1.4, "casa_arrasta"), ("b1_abertura", "entrar", 1, 1.6, "pedia_entrar"),
          ("b1_abertura", "volta", 1, 1.8, "sempre_volta"), ("b1_abertura", "observado", 1, 1.0, None),
          ("b1_abertura", "dentes", 1, 1.0, None),
          ("b2_pesadelo", "andar", 1, 1.0, None), ("b2_pesadelo", "anos", 1, 1.4, "esperando_voce"),
          ("b2_pesadelo", "vai", 2, 1.8, "buraco_vai"),
          ("b3_janela", "olha", 1, 1.2, "ele_olha"), ("b3_janela", "atravessa", 1, 1.6, "atravessa"),
          ("b3_janela", "centimetros", 1, 1.2, None), ("b3_janela", "chegar", 1, 1.6, "vai_chegar"),
          ("b3_janela", "fechada", 2, 1.4, None), ("b3_janela", "lado", 3, 1.4, "outro_lado"),
          ("b4_tomie1", "tomie", 1, 1.8, "nome_tomie"), ("b4_tomie1", "cai", 1, 1.6, "cai"), ("b4_tomie1", "viva", 1, 1.4, None),
          ("b5_tomie2", "entra", 1, 1.4, "tomie_entra"), ("b5_tomie2", "agua", 1, 1.2, "ponte"),
          ("b5_tomie2", "tomie", 3, 1.2, None), ("b5_tomie2", "trouxe", 1, 1.4, "mar_trouxe"),
          ("b6_regras", "sempre", 1, 1.0, None), ("b6_regras", "tela", 1, 1.2, None),
          ("b7_fecho", "avesso", 1, 1.0, None), ("b7_fecho", "volta", 1, 1.6, "olhando_volta"),
          ("b7_fecho", "esperando", 1, 1.2, None)]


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
