"""Ep. 14 Krampus — tema v2 (30/11). v1 (caixinha perdendo corda) reprovada: "pensei em algo mais macabro, como se
fosse uma versão contrária da Noite Feliz, versão contrária de Jingle Bells, uma versão distorcida que você reconhece
mas não te traz a sensação boa e bonitinha da música original".
→ As duas melodias (domínio público: Gruber 1818; Pierpont 1857) em DÓ MENOR (Mi→Mib, Lá→Láb, Si→Sib), lentas, num piano
de armário desafinado dobrado por uma caixinha meio tom "errada" (batimento), com acordes graves em menor/diminuto, o
baixo em trítono, sinos de trenó uma oitava abaixo e FITA DEFORMANDO (wow & flutter) que piora e, no fim, a fita
parando (o tom despenca até o silêncio).
Uso: python3 tema_v3.py SAIDA.wav
v3 (30/11, usuário sobre a v2): "tem uma batida meio de tambor e um chacoalho que não gostei no fim; o Jingle Bells mais
devagar e mais pesado, ainda está feliz demais; a Noite Feliz está quase perfeita, um pouco mais pesada".
→ sem rufo/bumbo/gongo; sinos de trenó baixos e constantes (sem acelerar); Jingle a 0,95 s por tempo, sem acelerar, uma
oitava abaixo, dobrado por trombone/tuba/cellos, sem caixinha, baixo sustentado em trítono (nada de pizzicato saltitante);
Noite Feliz com metais graves e pedal de órgão por baixo."""
import sys, glob
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "painel" / "ferramentas"))
from orquestra import Orquestra, SR, BASE, midi
from tema import NOITE_FELIZ, sfx, _mp3, SONS

MENOR = {"E": "Eb", "A": "Ab", "B": "Bb"}


def menor(n):
    return MENOR.get(n[0], n[0]) + n[1:] if len(n) == 2 else n


# Jingle Bells (refrão), em semínimas
JINGLE = [("E4", 1), ("E4", 1), ("E4", 2), ("E4", 1), ("E4", 1), ("E4", 2), ("E4", 1), ("G4", 1), ("C4", 1.5), ("D4", .5),
          ("E4", 4), ("F4", 1), ("F4", 1), ("F4", 1.5), ("F4", .5), ("F4", 1), ("E4", 1), ("E4", 1), ("E4", .5), ("E4", .5),
          ("E4", 1), ("D4", 1), ("D4", 1), ("E4", 1), ("D4", 2), ("G4", 2),
          ("E4", 1), ("E4", 1), ("E4", 2), ("E4", 1), ("E4", 1), ("E4", 2), ("E4", 1), ("G4", 1), ("C4", 1.5), ("D4", .5),
          ("E4", 4), ("F4", 1), ("F4", 1), ("F4", 1.5), ("F4", .5), ("F4", 1), ("E4", 1), ("E4", 1), ("E4", .5), ("E4", .5),
          ("G4", 1), ("G4", 1), ("F4", 1), ("D4", 1), ("C4", 4)]


def melodia(o, notas, t0, unid, oit=0, vel=0.7, desaf=0.0, cx=True, acel=0.0, rng=None, piora=0.0):
    """toca a melodia em menor no piano desafinado (+ caixinha meio 'errada' uma oitava acima)"""
    rng = rng or np.random.default_rng(3); t = t0; n = len(notas)
    for i, (nt, d) in enumerate(notas):
        p = i / max(1, n - 1); nm = midi(menor(nt)) + 12 * oit
        err = desaf + piora * p * (rng.random() - 0.5) * 1.2
        o.toque("piano", nm, t, vel=vel, desafina=err - 0.15, pan=-0.2)
        o.toque("piano", nm - 12, t + 0.012, vel=vel * 0.45, desafina=err + 0.2, pan=0.2)      # oitava de baixo, "suja"
        if cx: o.toque("glock", nm + 12, t + 0.02, vel=vel * 0.32, desafina=0.35 + err, pan=0.3)  # batimento
        t += d * unid * (1 - acel * p)
    return t


def fita(y, t_ini=0.0, prof0=8.0, prof1=40.0, para=None, dur_para=3.0):
    """wow & flutter (cents) crescendo ao longo do trecho; se `para`, a fita desacelera até parar ali"""
    n = len(y); tt = np.arange(n) / SR
    prof = np.interp(tt, [0, tt[-1]], [prof0, prof1])
    cents = prof * (0.7 * np.sin(2 * np.pi * 0.55 * tt) + 0.3 * np.sin(2 * np.pi * 6.3 * tt + 1))
    vel = 2 ** (cents / 1200)
    if para is not None:
        a = np.clip((tt - para) / dur_para, 0, 1); vel = vel * (1 - a) ** 1.4 + 1e-4
    pos = np.cumsum(vel); pos = pos[pos < n - 1]
    out = np.stack([np.interp(pos, np.arange(n), y[:, c]) for c in range(2)], 1)
    if len(out) < n: out = np.vstack([out, np.zeros((n - len(out), 2))])
    return out.astype(np.float32)


def main():
    saida = sys.argv[1]; DUR = 132; rng = np.random.default_rng(9)
    # ---------- PARTE A: Noite Feliz em menor (0–44 s) ----------
    A = Orquestra(48)
    col = 0.31
    fim = melodia(A, NOITE_FELIZ, 4.0, col, oit=1, vel=0.55, rng=rng, piora=0.6)
    # acordes graves por frase (Dó m, Fá m, Sol com 9ª menor, Lá♭, Ré♭ napolitano) — sustentados, frios
    ACS = [["C2", "G2", "Eb3"], ["C2", "G2", "Eb3"], ["G1", "D2", "Ab3"], ["F2", "C3", "Ab3"], ["Ab1", "Eb2", "C3"],
           ["Ab1", "Eb2", "C3"], ["Db2", "Ab2", "F3"], ["G1", "D2", "B2"], ["C2", "G2", "Eb3"], ["C2", "G2", "Eb3"]]
    frases = [(4.0 + 12 * col * k, ac) for k, ac in enumerate(ACS)]
    for k, (t, ac) in enumerate(frases):
        d = (frases[k + 1][0] if k + 1 < len(frases) else fim + 2) - t + 0.6
        for j, nt in enumerate(ac): A.cresc("cb" if j == 0 else "vc", nt, t, d, 0.25, 0.4 + 0.03 * k)
        A.cresc("trombone", ac[1], t, d, 0.05, 0.22 + 0.02 * k); A.cresc("tuba", ac[0], t, d, 0.08, 0.3 + 0.02 * k)
        A.cresc("orgao_ped", ac[0], t, d, 0.1, 0.22)
    A.cresc("vlns_trem", "F#5", 4.0 + 72 * col, 12, 0.0, 0.25)                # um agudo "errado" que entra devagar
    arq = Path(saida).with_suffix(".a.wav"); A.salvar(str(arq), rev=0.42)
    a, _ = sf.read(str(arq), dtype="float32"); arq.unlink(); a = fita(a, prof0=6, prof1=32)

    # ---------- PARTE B: Jingle Bells em menor (46–90 s), arrastado e acelerando até quebrar ----------
    B = Orquestra(48)
    sem = 0.95
    fimb = melodia(B, JINGLE, 1.0, sem, oit=-1, vel=0.7, cx=False, acel=0.0, rng=rng, piora=0.9, desaf=-0.1)
    t = 1.0
    for nt, d in JINGLE:                                              # a melodia dobrada por metais e cellos, pesada
        nm = midi(menor(nt)) - 12
        B.nota("trombone", nm, t, d * sem * 0.92, vel=0.5, ataque=0.05, solta=0.5)
        B.nota("vc", nm, t, d * sem * 0.92, vel=0.4, ataque=0.06, solta=0.5)
        B.nota("tuba", nm - 12, t, d * sem * 0.92, vel=0.35, ataque=0.06, solta=0.5)
        t += d * sem
    # baixo em trítono (Dó–Fá#) em pizzicato a cada tempo, acelerando junto
    t, k = 1.0, 0
    while t < fimb:                                                    # pedal sustentado, Dó ↔ Fá# a cada 4 tempos
        p = t / fimb; n = "C2" if k % 2 == 0 else "F#1"; d = min(4 * sem, fimb - t)
        B.cresc("cb", n, t, d + 0.4, 0.3, 0.5 + 0.2 * p); B.cresc("orgao_ped", n, t, d + 0.4, 0.15, 0.3 + 0.1 * p)
        t += 4 * sem; k += 1
    for n, pan in (("C5", -0.4), ("C#5", 0.4), ("G5", 0.0)): B.cresc("vlns_trem", n, fimb * 0.45, fimb * 0.55 + 0.5, 0.0, 0.75, pan=pan)
    B.cresc("vc_trem", "F#2", fimb * 0.5, fimb * 0.5 + 0.5, 0.05, 0.8)
    arq = Path(saida).with_suffix(".b.wav"); B.salvar(str(arq), rev=0.35)
    b, _ = sf.read(str(arq), dtype="float32"); arq.unlink(); b = fita(b, prof0=10, prof1=70)
    B0 = 50.0

    # ---------- PARTE C: o fim — silêncio, batidas, impacto, e a Noite Feliz em menor com a fita parando ----------
    C = Orquestra(20)
    for g, n in (("cb", "C2"), ("tuba", "C1"), ("trombone", "C#2"), ("vc", "G2"), ("orgao_ped", "C1")):
        C.nota(g, n, 6.0, 5, vel=0.8, ataque=0.08, solta=3)            # o impacto sem tambor: um acorde grave que cai
    melodia(C, NOITE_FELIZ[:4], 9.5, 0.5, oit=1, vel=0.45, cx=True)
    arq = Path(saida).with_suffix(".c.wav"); C.salvar(str(arq), rev=0.45)
    c, _ = sf.read(str(arq), dtype="float32"); arq.unlink(); c = fita(c, prof0=20, prof1=40, para=13.2, dur_para=3.5)
    C0 = B0 + fimb + 0.4

    # ---------- mistura com os sons ----------
    tot = int(DUR * SR); y = np.zeros((tot + SR * 4, 2), np.float32)

    def por(x, t, g=1.0):
        i = int(t * SR); x = x[: len(y) - i]; y[i:i + len(x)] += x * g
    vento = _mp3(SONS / "ep11_vento_pinheiros.mp3"); k = min(len(vento), tot); y[:k] += vento[:k] * 0.4
    por(a / max(1e-9, np.abs(a).max()) * 0.8, 0)
    por(b / max(1e-9, np.abs(b).max()) * 0.85, B0)
    por(c / max(1e-9, np.abs(c).max()) * 0.9, C0)
    TRENO = sorted(glob.glob(str(BASE / "Miscellania Raw/Misc 2/sleighbell*.wav")))
    t, k = B0 + 1.0, 0                                            # sinos de trenó no tempo do Jingle, uma oitava abaixo
    while t < B0 + fimb:
        if t > B0 + fimb - 8: break                                  # nada de chacoalho no fim
        sfx(y, TRENO[k % len(TRENO)], t, vel=0.22, transp=-12, passa_baixa=2200, pan=0.35)
        t += 2 * 0.95; k += 1
    SINO = BASE / "Percussion/TB_hit_C4_v4_rr1.wav"
    for t in (2.0, 21.2, 38.6): sfx(y, SINO, t, vel=0.5, transp=6, passa_baixa=2000)          # sino de igreja, grave
    VACA = sorted(glob.glob(str(BASE / "VSCO 1 Percussion/varMetal/various/cowbell_*.wav")))
    for j, t in enumerate(np.arange(B0 + 14, B0 + fimb - 8, 2.8)):
        p = (t - B0) / fimb; sfx(y, VACA[j % len(VACA)], float(t), vel=0.1 + 0.35 * p ** 2, transp=-8, passa_baixa=1200 + 4000 * p)
    CORR = BASE / "Miscellania Raw/Misc 1/chain_grind.wav"
    for t in (B0 + 20, B0 + 32): sfx(y, CORR, t, vel=0.45, transp=-3, passa_baixa=3000, pan=-0.3)
    sfx(y, BASE / "Percussion/susCymb1-bow-2.wav", 44, vel=0.6)
    # o silêncio antes das batidas: corta tudo (inclusive o vento) e só ficam as batidas
    i0 = int((C0 - 0.2) * SR); i1 = int((C0 + 5.6) * SR); f = int(0.15 * SR)
    y[i0:i0 + f] *= np.linspace(1, 0, f)[:, None]; y[i0 + f:i1] = 0
    for t, v in ((C0 + 2.0, 1.0), (C0 + 3.2, 1.05), (C0 + 4.4, 1.15)):
        sfx(y, SONS / "ep10_batida_madeira.mp3", t, vel=v, dur=0.9)
    por(c / max(1e-9, np.abs(c).max()) * 0.9 * 0, C0)            # (c já está posto acima)
    y = y[:tot]; f = int(1.5 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    y = sosfilt(butter(2, 28, "hp", fs=SR, output="sos"), y, axis=0)
    y /= np.abs(y).max() / 0.9
    sf.write(saida, y, SR); print("ok", saida, f"B={B0:.1f}–{B0 + fimb:.1f} C={C0:.1f}")


if __name__ == "__main__":
    main()
