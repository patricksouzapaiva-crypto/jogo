"""Edita uma trilha longa para caber num vídeo: emenda trechos (origem → destino) com crossfade
de potência constante. Assim o clímax da música cai exatamente na cena certa.

Uso: python3 editar_trilha.py ENTRADA.wav SAIDA.wav DURACAO "o1:d1:len1,o2:d2:len2,..." [xfade_s]
  o = início do trecho na trilha original (s), d = onde entra no vídeo (s), len = duração (s).
  Cada trecho é estendido de xfade/2 nas bordas para a mistura.
"""
import sys
import numpy as np, soundfile as sf


def main(ent, sai, dur, segs, xf=1.2):
    y, sr = sf.read(ent, dtype="float32", always_2d=True)
    dur, xf = float(dur), float(xf)
    out = np.zeros((int(dur * sr), y.shape[1]), np.float32)
    lista = [tuple(map(float, s.split(":"))) for s in segs.split(",")]
    h = xf / 2
    for k, (o, d, L) in enumerate(lista):
        a_ini = 0 if k == 0 else h          # primeiro trecho começa seco no 0
        a_fim = 0 if k == len(lista) - 1 else h
        s0, s1 = int((o - a_ini) * sr), int((o + L + a_fim) * sr)
        d0 = int((d - a_ini) * sr)
        seg = y[max(0, s0):s1].copy()
        n = len(seg)
        env = np.ones(n, np.float32)
        fi, fo = int(2 * a_ini * sr), int(2 * a_fim * sr)
        if fi: env[:fi] = np.sin(np.linspace(0, np.pi / 2, fi))
        if fo: env[-fo:] = np.cos(np.linspace(0, np.pi / 2, fo))
        seg *= env[:, None]
        e = min(len(out), d0 + n)
        out[max(0, d0):e] += seg[max(0, -d0):e - d0]
    sf.write(sai, out, sr, subtype="FLOAT")
    print("ok", sai)


if __name__ == "__main__":
    main(*sys.argv[1:6])
