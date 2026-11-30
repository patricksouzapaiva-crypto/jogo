"""Sorria — tema v2 (30/11). v1 reprovada: "tem que ser mais pesado e realmente uma trilha, assim fica só parecendo erro".
→ O "errado" agora é de COMPOSIÇÃO, intencional, dentro de uma trilha pesada de cinema:
  - a melodia "feliz" (original, Dó maior) vira o tema da criatura: lenta e pesada nos metais graves, harmonizada por
    acordes MENORES que brigam com ela (bitonal: a alegria imposta por cima do horror) — soa como sorriso forçado;
  - ostinato de cordas graves em 7/8 (ritmo que manca, "psicótico"), tímpanos e bumbo marcando, metais em golpes;
  - abre com a melodia numa caixinha distante; cresce; clímax com a orquestra inteira em fortíssimo; corte seco para a
    caixinha sozinha, certinha (o sorriso); golpe grave no fim;
  - grave levemente saturado (peso). VSCO 2 CE (CC0) via orquestra.py. Uso: python3 tema_pesado.py SAIDA.wav"""
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "painel" / "ferramentas"))
from orquestra import Orquestra, SR, midi

# a melodia original (a mesma da v1, tema.py), em colcheias
MEL = [("E5", 1), ("G5", 1), ("C6", 2), ("G5", 1), ("E5", 1), ("G5", 2),
       ("A5", 1), ("G5", 1), ("E5", 1), ("C5", 1), ("D5", 4),
       ("E5", 1), ("G5", 1), ("C6", 2), ("B5", 1), ("A5", 1), ("G5", 2),
       ("A5", 1), ("F5", 1), ("D5", 1), ("B4", 1), ("C5", 4)]

ACORDES = [("C2", "Eb3", "G3"), ("Ab1", "Eb3", "C4"), ("Db2", "Ab3", "F4"), ("G1", "D3", "B3")]   # menor por baixo
OST = [("C2", 2), ("C2", 1), ("Eb2", 2), ("C2", 1), ("Db2", 1)]     # 7/8: 2+1+2+1+1 colcheias


def ostinato(o, t0, t1, col, vel0, vel1, acel=0.0, rng=None):
    t, k = t0, 0
    while t < t1:
        p = (t - t0) / max(0.1, t1 - t0); v = vel0 + (vel1 - vel0) * p
        nt, d = OST[k % len(OST)]
        o.toque("cb_spic", nt, t, vel=v, din="f" if v > 0.6 else "p")
        o.toque("vc_spic", midi(nt) + 12, t + 0.005, vel=v * 0.8, din="f" if v > 0.6 else "p")
        if k % len(OST) == 0:
            o.golpe("timp", t, vel=0.3 + 0.5 * p, k=k)
        t += d * col * (1 - acel * p); k += 1
    return t


def tema_metais(o, t0, sem, vel, oit=-1, harmonia=True, din="m"):
    """a melodia feliz, lenta e pesada, nos metais graves; os acordes menores por baixo (um por compasso)"""
    t = t0; pos = 0.0; c = 0
    for nt, d in MEL:
        m = midi(nt) + 12 * oit; dur = d * sem
        o.nota("trombone", m, t, dur * 0.95, vel=vel, ataque=0.03, solta=0.4, din=din)
        o.nota("trompa", m + 12, t, dur * 0.95, vel=vel * 0.8, ataque=0.03, solta=0.4, din=din)
        o.nota("tuba", m - 12, t, dur * 0.95, vel=vel * 0.7, ataque=0.03, solta=0.4, din=din)
        if harmonia and pos == 0:
            for j, n in enumerate(ACORDES[c % 4]):
                o.nota(("cb", "vc", "vla")[j], n, t, 8 * sem, vel=vel * 0.9, ataque=0.2, solta=1.0)
            o.nota("orgao_ped", ACORDES[c % 4][0], t, 8 * sem, vel=vel * 0.7, ataque=0.2, solta=1.0)
        pos += d
        if pos >= 8: pos -= 8; c += 1
        t += dur
    return t


def caixinha(o, t0, col, vel=0.4, desafina=-0.25):
    t = t0
    for nt, d in MEL:
        o.toque("glock", nt, t, vel=vel, desafina=desafina); t += d * col
    return t


def main():
    saida = sys.argv[1]; rng = np.random.default_rng(7); DUR = 112
    o = Orquestra(DUR)
    # 1) abertura: grave + prato com arco + a caixinha distante, lenta
    o.cresc("cb", "C1", 0.3, 14, 0.0, 0.6); o.cresc("orgao_ped", "C1", 0.3, 14, 0.0, 0.5)
    o.golpe("prato_susp", 0.5, vel=0.4)
    fim_cx = caixinha(o, 1.5, 0.42, vel=0.35)
    # 2) o pulso em 7/8 entra; o tema nos metais (mezzo), cordas agudas crescendo
    col = 0.2
    t2 = 13.0
    ostinato(o, t2, 60.0, col, 0.35, 0.75, rng=rng)
    tema_metais(o, t2 + 2.8, 0.42, 0.42, din="m")
    for n, pan in (("C5", -0.4), ("Db5", 0.4)): o.cresc("vlns_trem", n, 34, 26, 0.0, 0.6, pan=pan)
    o.cresc("vla_trem", "G4", 40, 20, 0.0, 0.5)
    for t in np.arange(36, 60, col * 7 * 2): o.golpe("bumbo", float(t), vel=0.5 + 0.02 * (t - 36))
    for t in np.arange(44, 60, col * 7): o.nota("trompa_stac", "C4", float(t + col * 3), 0.2, vel=0.5, din="f")   # golpes no contratempo
    # 3) respiro curto (só o grave + um golpe) e o CLÍMAX: a melodia em fortíssimo, orquestra inteira, metade do andamento
    o.golpe("bumbo", 60.0, vel=1.3); o.golpe("gongo", 60.0, vel=0.9); o.golpe("prato", 60.0, vel=0.6)
    o.cresc("cb", "C1", 60.2, 3.6, 0.6, 0.2)
    t3 = 64.0
    ostinato(o, t3, 98.0, col * 0.95, 0.75, 0.95, rng=rng)
    fim_cl = tema_metais(o, t3, 0.36, 0.85, din="f")
    for n in ("C5", "E5", "G5"):                                                  # a "alegria" imposta lá em cima
        o.cresc("vlns", n, t3, fim_cl - t3, 0.3, 0.7)
    for t in np.arange(t3, fim_cl, 0.36 * 8): o.golpe("bumbo", float(t), vel=1.0); o.golpe("timp", float(t), vel=0.8)
    # 4) corte seco: a caixinha sozinha, certinha (o sorriso); golpe grave final
    t4 = fim_cl + 0.4
    fim4 = caixinha(o, t4, 0.3, vel=0.5, desafina=0.0)
    o.golpe("bumbo", fim4 + 0.6, vel=1.2)
    for g, n in (("cb", "C1"), ("tuba", "C1"), ("orgao_ped", "C1"), ("trombone", "Db2")):
        o.nota(g, n, fim4 + 0.6, 5, vel=0.9, ataque=0.03, solta=3, din="f")
    corte = fim4 + 7
    arq = Path(saida).with_suffix(".o.wav")
    o.salvar(str(arq), rev=0.33, corte=corte, silencios=[(fim_cl + 0.05, 0.35, 0.05)])
    y, _ = sf.read(str(arq), dtype="float32"); arq.unlink()
    # peso: o grave (< 180 Hz) saturado de leve e somado de volta
    g = sosfilt(butter(4, 180, fs=SR, output="sos"), y, axis=0)
    y = y + 0.35 * np.tanh(g * 4) / 4 * 3
    f = int(1.2 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(saida, y / np.abs(y).max() * 0.92, SR); print("ok", saida, round(len(y) / SR, 1), "s", "clímax", t3, "caixinha", round(t4, 1))


if __name__ == "__main__":
    main()
