"""Sorria — tema da trilha (30/11). Pedido do usuário: "algo sinistro meio psicótico ou uma melodia feliz mas errada ao
mesmo tempo; ela não pode parecer feliz, tem que ser um erro, como se algo que não sabe o que é feliz tentasse fazer uma
música assim e fizesse algo sinistro tentando replicar".
→ Uma melodia ORIGINAL de musiquinha infantil em Dó maior (saltitante, colcheias, 8 compassos), tocada por "brinquedos"
(glockenspiel + piano agudo em staccato + pizzicato), que a cada repetição ERRA MAIS, como quem copia sem entender:
  - afinação: cada nota sai alguns cents fora, e o erro cresce; uma nota por frase vira meio tom errado;
  - ritmo: notas entram fora do tempo, umas seguram demais, um compasso ganha um tempo a mais;
  - harmonia: o baixo "oom-pah" alegre troca para Ré♭ em compassos aleatórios (a tonalidade errada por baixo);
  - repetição: no fim, o pedaço "feliz" trava (disco arranhado), acelera, e para numa nota errada que fica no ar;
  - por baixo de tudo, bem baixo, um grave em Dó menor (o que está de verdade ali).
Tudo VSCO 2 CE (CC0) via painel/ferramentas/orquestra.py. Uso: python3 tema.py SAIDA.wav → demo ~95 s"""
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "painel" / "ferramentas"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "vigia14-krampus" / "trilha"))
from orquestra import Orquestra, SR, midi
from tema_v2 import fita

# melodia original (C maior), em colcheias: (nota, duração em colcheias)
MEL = [("E5", 1), ("G5", 1), ("C6", 2), ("G5", 1), ("E5", 1), ("G5", 2),
       ("A5", 1), ("G5", 1), ("E5", 1), ("C5", 1), ("D5", 4),
       ("E5", 1), ("G5", 1), ("C6", 2), ("B5", 1), ("A5", 1), ("G5", 2),
       ("A5", 1), ("F5", 1), ("D5", 1), ("B4", 1), ("C5", 4)]
BAIXO = ["C3", "G2", "F2", "G2"]     # por compasso (8 colcheias): oom-pah


def tocar(o, t0, col, erro, rng, trava=False, vel=0.5):
    """uma passada da melodia; 'erro' 0..1 controla o quanto ela já "aprendeu errado". Devolve o tempo final."""
    t = t0; comp = 0; pos = 0
    errada = set(rng.choice(len(MEL), size=int(1 + 3 * erro), replace=False))    # notas que viram meio tom erradas
    for i, (nt, d) in enumerate(MEL):
        m = float(midi(nt) + (int(rng.choice([-1, 1])) if i in errada and erro > 0.15 else 0))
        des = rng.normal(0, 0.06 + 0.35 * erro)                                   # cents fora (em semitons)
        dt = rng.normal(0, 0.01 + 0.06 * erro) * col * 4                          # fora do tempo
        seg = d * col * (1 + (rng.random() < 0.25 * erro) * rng.uniform(0.3, 1.2))   # segura demais
        o.toque("glock", m, t + dt, vel=vel, desafina=des, pan=-0.2, dur=min(1.2, seg * 1.5))
        o.toque("piano", m, t + dt + 0.008, vel=vel * 0.7, desafina=des + 0.12 * erro, pan=0.2, dur=max(0.12, seg * 0.55))
        if rng.random() < 0.5 * erro and i % 3 == 0:                              # a nota "gagueja"
            o.toque("glock", m, t + dt + col * 0.33, vel=vel * 0.5, desafina=des, dur=0.2)
        t += seg; pos += d
        if pos >= 8:                                                               # fim de compasso: o baixo
            pos -= 8; comp += 1
    # baixo oom-pah (pizzicato), na tonalidade errada às vezes
    tb, k = t0, 0
    while tb < t - 0.05:
        c = (int((tb - t0) / (col * 8)))
        b = BAIXO[c % 4]
        if rng.random() < 0.55 * erro: b = {"C3": "Db3", "G2": "Ab2", "F2": "Gb2"}.get(b, b)
        o.toque("cb_pizz", float(midi(b) - 12), tb, vel=0.5, desafina=rng.normal(0, 0.1 * erro))
        o.toque("vc_pizz", float(midi(b) + 7 + (12 if k % 2 else 0)), tb + col * 2, vel=0.32, desafina=rng.normal(0, 0.15 * erro))
        tb += col * 4 * (1 + (rng.random() < 0.15 * erro) * 0.5); k += 1         # às vezes um tempo a mais
    return t


def main():
    saida = sys.argv[1]; rng = np.random.default_rng(31); DUR = 100
    o = Orquestra(DUR)
    o.cresc("cb", "C2", 0.5, DUR - 4, 0.12, 0.35); o.cresc("vc", "Eb3", 20, DUR - 26, 0.0, 0.22)   # o que está de verdade ali
    t = 2.0; col = 0.27
    for erro in (0.0, 0.2, 0.42, 0.7):                                            # quatro tentativas, cada uma pior
        t = tocar(o, t, col, erro, rng) + 0.6 + erro
        col *= 1.06
    # a 4ª passada: começa "feliz" e trava no pedaço do meio (disco arranhado), acelerando
    t0 = t; t = t0
    for nt, d in MEL[:6]:
        o.toque("glock", nt, t, vel=0.5, desafina=rng.normal(0, 0.3)); o.toque("piano", nt, t, vel=0.35, desafina=0.2, dur=0.2); t += d * col
    trecho = MEL[2:5]; passo = col
    for rep in range(14):
        for nt, d in trecho:
            o.toque("glock", float(midi(nt) - 0.08 * rep), t, vel=0.5, desafina=rng.normal(0, 0.2)); o.toque("piano", float(midi(nt) - 0.08 * rep), t, vel=0.3, dur=0.15)
            t += d * passo
        passo *= 0.9
    # trava: a nota errada que fica no ar (um Fá# sobre o Dó), e as cordas graves sobem
    o.nota("vlns_trem", "F#5", t, 9, vel=0.4, ataque=0.02, solta=3); o.toque("glock", "F#6", t, vel=0.7)
    o.nota("cb", "C1", t, 9, vel=0.6, ataque=0.05, solta=3); o.nota("vc", "C#2", t, 9, vel=0.5, ataque=0.05, solta=3)
    fim = t + 10
    arq = Path(saida).with_suffix(".o.wav"); o.salvar(str(arq), rev=0.28, corte=min(DUR, fim + 2))
    y, _ = sf.read(str(arq), dtype="float32"); arq.unlink()
    y = fita(y, prof0=4, prof1=28)                                                 # a "fita" piorando aos poucos
    f = int(1.5 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(saida, y / np.abs(y).max() * 0.9, SR); print("ok", saida, round(len(y) / SR, 1), "s")


if __name__ == "__main__":
    main()
