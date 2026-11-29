"""Smile Dog — o FUNDO do episódio inteiro (29/11, usuário: "refaça o fundo e coloque pra tocar o episódio todo, o fundo
tem que ser bem feito e bem sinistro").

Tonalidade: Mi frígio (a nota "errada" é o Fá, meio tom acima do Mi). Do fim da abertura até o último quadro nunca para.
Camadas:
  1. sintetizadas (contínuas): sub-grave em Mi1 com batimento lento; "respiração" de quarto escuro (ruído filtrado que
     anda devagar); sinos tortos distantes (parciais inarmônicos) de tempos em tempos; inchaços ao contrário antes de
     cada seção.
  2. orquestra real (VSCO-2): contrabaixo e cellos em Mi sem parar, em frases que se cruzam; e, por seção, uma cor:
       mary     → Dó e Sol nas violas/cellos (Mi menor triste), o Fá entra quando ela morre
       regra    → violinos em trêmulo, Mi + Fá juntos, quase sem som
       versoes  → Si bemol no cello contra o Mi (o trítono)
       ataque   → cluster de violinos subindo + rufos de tímpano bem graves
       noite4   → só o grave (tuba/trombone) e um harmônico agudo e fino
       smile    → tudo incha até o corte
       fecho    → a caixinha (glockenspiel) desafinada sobre o Mi, que sobra sozinho no fim
     e o piano de armário: um cluster grave (Mi+Fá) bem baixo nas viradas.
Os eventos antigos da trilha (mary15, coração, cordas, Shepard, fecho) continuam por cima: isto é a cama embaixo deles.
Uso: compor(dur, secoes, inicio) → estéreo float32 a 48 kHz."""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).parents[2] / "painel" / "ferramentas"))
SR = 48000
rng = np.random.default_rng(13)


def _env(n, a, r):
    e = np.ones(n, np.float32); a, r = int(a * SR), int(r * SR)
    if a: e[:a] = np.linspace(0, 1, a) ** 2
    if r: e[-r:] *= np.linspace(1, 0, r) ** 2
    return e


def sintetico(dur, ini, secoes, fim_sec):
    n = int(dur * SR); out = np.zeros((n, 2), np.float32); t = np.arange(n) / SR
    vivo = np.clip((t - ini) / 6.0, 0, 1).astype(np.float32)          # entra em 6 s depois da abertura
    # 1) sub-grave Mi1 (41,2 Hz) + batimento (41,7 Hz) + 2º harmônico, respirando a cada ~11 s
    lfo = 0.65 + 0.35 * np.sin(2 * np.pi * t / 11.3)
    sub = (np.sin(2 * np.pi * 41.2 * t) + 0.7 * np.sin(2 * np.pi * 41.7 * t) + 0.25 * np.sin(2 * np.pi * 82.4 * t)) * lfo
    out += (sub * vivo * 0.16)[:, None]
    # 2) respiração do quarto: ruído rosa filtrado com o centro andando devagar (duas faixas, uma por canal)
    for c, fase in ((0, 0.0), (1, 2.1)):
        x = np.cumsum(rng.standard_normal(n).astype(np.float32)); x -= np.convolve(x, np.ones(4800) / 4800, "same")
        ondas = []
        for lo, hi in ((180, 420), (420, 900), (900, 1900)):
            ondas.append(sosfilt(butter(2, [lo, hi], "bp", fs=SR, output="sos"), x))
        m = 0.5 + 0.5 * np.sin(2 * np.pi * t / 23.0 + fase)               # o "ar" sobe e desce
        y = ondas[0] * (1 - m) + ondas[1] * m + ondas[2] * 0.25 * m ** 3
        y /= np.abs(y).max() + 1e-9
        out[:, c] += y * vivo * 0.08 * (0.6 + 0.4 * np.sin(2 * np.pi * t / 7.7 + fase))
    # 3) sinos tortos distantes: parciais inarmônicos (1, 2.76, 5.40, 8.93), ataque lento, de tempos em tempos
    k = ini + 9.0
    while k < dur - 8:
        f0 = rng.choice([82.4, 87.3, 123.5, 164.8]); d = 9.0; m = int(d * SR); tt = np.arange(m) / SR
        y = sum(np.sin(2 * np.pi * f0 * r * tt + rng.uniform(0, 6)) * a * np.exp(-tt / (3.5 / r ** 0.5))
                for r, a in ((1, 1.0), (2.76, 0.5), (5.40, 0.28), (8.93, 0.12)))
        y = y * np.minimum(1, tt / 1.2) * 0.07; pan = rng.uniform(-0.8, 0.8)
        i = int(k * SR); j = min(n, i + m)
        out[i:j, 0] += y[:j - i] * (1 - pan) / 2 * 1.4; out[i:j, 1] += y[:j - i] * (1 + pan) / 2 * 1.4
        k += rng.uniform(19, 31)
    # 4) inchaço ao contrário (3 s) chegando em cada seção
    for s, a in secoes.items():
        m = int(3.0 * SR); tt = np.arange(m) / SR
        y = sosfilt(butter(2, [300, 4000], "bp", fs=SR, output="sos"), rng.standard_normal(m).astype(np.float32))
        y = y / np.abs(y).max() * (tt / 3.0) ** 3 * 0.10 + np.sin(2 * np.pi * 87.3 * tt) * (tt / 3.0) ** 4 * 0.12
        i = int((a - 3.0) * SR)
        if i > 0: out[i:i + m] += np.stack([y, y[::-1] * 0 + y], 1)[:n - i]
    # o fim: tudo some devagar nos últimos 4 s do vídeo (não corta)
    out *= np.concatenate([np.ones(max(0, n - int(4 * SR)), np.float32), np.linspace(1, 0, min(n, int(4 * SR))) ** 1.5])[:, None]
    return out


def orquestral(dur, ini, s, fim_sec, arq):
    import orquestra as OQ
    o = OQ.Orquestra(dur + 12)
    # cama: contrabaixo Mi1 e cellos Mi2 em frases de ~24 s que se cruzam (nunca param)
    k = ini; i = 0
    while k < dur:
        o.cresc("cb", "E1", k, 26, 0.10, 0.32 if i % 2 else 0.22, pan=-0.2)
        o.cresc("vc", "E2", k + 12, 26, 0.06, 0.20, pan=0.25)
        o.cresc("vla", "B2" if i % 3 else "E3", k + 6, 26, 0.03, 0.12, pan=-0.35)   # a quinta vazia (som de celular também)
        k += 24; i += 1
    def piano_cluster(t, vel=0.35):
        for nt in ("E1", "F1", "E2"): o.toque("piano", nt, t, vel, din="p")
    # MARY: Mi menor triste (Dó/Sol nas violas e cellos); o Fá quando ela morre
    a, b = s["mary"], s["regra"]
    o.cresc("vla", "G3", a + 6, 40, 0.02, 0.16, pan=-0.4); o.cresc("vla", "C4", a + 40, 44, 0.02, 0.14, pan=0.4)
    o.cresc("vc", "C3", a + 70, 40, 0.03, 0.16); o.cresc("vla", "B3", a + 105, 36, 0.02, 0.15, pan=-0.3)
    o.cresc("vlns", "E5", a + 150, b - a - 150, 0.01, 0.10, pan=0.5)
    o.cresc("vc", "F2", b - 22, 22, 0.04, 0.22)                                   # o Fá (a morte)
    piano_cluster(a + 1.0, 0.25); piano_cluster(b - 1.0, 0.35)
    # REGRA: trêmulo Mi+Fá quase sem som
    a, b = s["regra"], s["versoes"]
    o.cresc("vlns_trem", "E5", a + 2, b - a, 0.01, 0.09, pan=-0.6); o.cresc("vlns_trem", "F5", a + 6, b - a - 4, 0.01, 0.08, pan=0.6)
    # VERSÕES: o trítono (Si bemol contra o Mi)
    a, b = s["versoes"], s["ataque"]
    o.cresc("vc", "A#2", a + 1, b - a, 0.03, 0.20, pan=0.3); o.cresc("vla_trem", "A#3", a + 20, b - a - 20, 0.01, 0.10, pan=-0.5)
    piano_cluster(a + 0.5, 0.3)
    # ATAQUE: cluster de violinos subindo de meio em meio tom + rufos graves
    a, b = s["ataque"], s["noite4"]
    notas = ["E4", "F4", "F#4", "G4", "G#4", "A4"]; passo = (b - a) / len(notas)
    for j, nt in enumerate(notas):
        o.cresc("vlns_trem", nt, a + j * passo, b - a - j * passo, 0.01, 0.05 + 0.02 * j, pan=-0.7 + 0.28 * j)
    for kk in np.arange(a + 30, b - 4, 18): o.golpe("rufo", kk, 0.18, k=int(kk) % 3, transp=-5)
    piano_cluster(b - 0.5, 0.45)
    # NOITE 4: só o grave e um harmônico fino lá em cima
    a, b = s["noite4"], s["smile"]
    o.cresc("tuba", "E1", a + 1, b - a, 0.02, 0.20); o.cresc("trombone", "F2", a + 30, b - a - 30, 0.01, 0.10, pan=0.4)
    o.cresc("vlns", "E6", a + 10, b - a - 10, 0.01, 0.05, pan=-0.6)
    # SMILE: tudo incha até o corte
    a, b = s["smile"], s["fecho"]
    for nt, g in (("vc_trem", "E2"), ("vla_trem", "F3"), ("vlns_trem", "B4"), ("vlns_trem", "C5")):
        o.cresc(nt, g, a - 6, b - a + 4, 0.02, 0.32)
    # FECHO: caixinha desafinada sobre o Mi; o Mi fica sozinho no fim
    a = s["fecho"]
    tema = [("E5", 0.0), ("G5", 0.9), ("B5", 1.8), ("A#5", 2.7)]
    for rep in range(3):
        for nt, d in tema: o.toque("glock", nt, a + 2 + rep * 5.5 + d, 0.18 - rep * 0.04, desafina=-0.3 * rep, pan=0.3)
    o.cresc("vc", "E2", a, fim_sec - a, 0.10, 0.02)
    o.salvar(str(arq), rev=0.45, corte=dur)
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ar", str(SR), "-f", "f32le", "-ac", "2", "-"],
                       capture_output=True, check=True).stdout
    x = np.frombuffer(x, np.float32).reshape(-1, 2).copy(); out = np.zeros((int(dur * SR), 2), np.float32)
    out[:min(len(x), len(out))] = x[:len(out)]
    return out


def compor(dur, secoes, ini, pasta):
    orq = orquestral(dur, ini, secoes, dur, Path(pasta) / "_fundo_orq.wav")
    sin = sintetico(dur, ini, secoes, dur)
    y = orq * 0.55 + sin
    return (y / (np.abs(y).max() + 1e-9) * 0.8).astype(np.float32)
