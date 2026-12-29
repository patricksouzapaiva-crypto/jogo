"""Vigia 22 — legenda .srt. Texto: o roteiro lido em cada bloco (narracao/bN.txt).
Relógio: as palavras com tempo do .json de cada bloco (transcrição), alinhadas ao texto do roteiro por difflib;
palavra sem par ganha tempo interpolado entre as vizinhas. Início do bloco na timeline: montar.T0.
Uso: python3 legenda.py SAIDA.srt"""
import difflib, json, sys
from pathlib import Path
import numpy as np

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas"))
import montar as M  # noqa
from srt_falas import blocos, hms  # noqa


def tempos_roteiro(b):
    txt = (M.NAR / f"{b}.txt").read_text().split(); ws = json.load(open(M.NAR / f"{b}.json"))
    a = [M.norm(w) for w in txt]; c = [M.norm(w[0]) for w in ws]
    ini = np.full(len(txt), np.nan); fim = np.full(len(txt), np.nan)
    for bl in difflib.SequenceMatcher(None, a, c, autojunk=False).get_matching_blocks():
        for k in range(bl.size): ini[bl.a + k], fim[bl.a + k] = ws[bl.b + k][1], ws[bl.b + k][2]
    ok = ~np.isnan(ini); idx = np.arange(len(txt))
    ini = np.interp(idx, idx[ok], ini[ok]); fim = np.maximum(np.interp(idx, idx[ok], fim[ok]), ini + 0.15)
    return txt, ini, fim, ok.mean()


def main(saida):
    linhas = []
    for b in [x for x, _ in M.ORDEM]:
        txt, ini, fim, taxa = tempos_roteiro(b); print(b, f"{taxa:.0%} das palavras com par", flush=True)
        k = 0
        for bl in blocos(" ".join(txt)):
            n = len(bl); linhas.append([M.T0[b] + ini[k], M.T0[b] + fim[k + n - 1], " ".join(bl)]); k += n
    for i, l in enumerate(linhas):
        l[1] = max(l[1], l[0] + 0.6)
        if i + 1 < len(linhas): l[1] = min(l[1], linhas[i + 1][0] - 0.04)
    with open(saida, "w", encoding="utf-8") as f:
        for i, (t0, t1, s) in enumerate(linhas, 1): f.write(f"{i}\n{hms(t0)} --> {hms(t1)}\n{s}\n\n")
    print(len(linhas), "legendas →", saida)


if __name__ == "__main__":
    main(sys.argv[1])
