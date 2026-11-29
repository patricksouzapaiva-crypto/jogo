"""Ep. 14 Krampus — tema da trilha (29/11; usuário: "principalmente a trilha sonora… potencial de viralizar").
Ideia: "Noite Feliz" (Stille Nacht, Franz Gruber, 1818, Oberndorf, perto de Salzburgo: domínio público) numa caixinha de
música que vai DESAFINANDO e PERDENDO CORDA (cada vez mais lenta, notas que falham), por cima de um bordão grave em
semitom (Mi–Fá), sinos de trenó arrastados uma oitava abaixo, os sinos de vaca do Krampus chegando de longe, correntes,
sino de igreja e prato tocado com arco. Termina num silêncio e três batidas.
Tudo gravação real CC0 (VSCO 2 CE) via painel/ferramentas/orquestra.py.
Uso: python3 tema.py SAIDA.wav  → demonstração de ~100 s pra aprovação"""
import sys, glob
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "painel" / "ferramentas"))
from orquestra import Orquestra, carregar, reamostrar, SR, BASE

SONS = Path(__file__).resolve().parents[3] / "painel" / "sons"
# Stille Nacht em Dó, 6/8 (duração em colcheias)
NOITE_FELIZ = [("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6),
               ("D5", 4), ("D5", 2), ("B4", 6), ("C5", 4), ("C5", 2), ("G4", 6),
               ("A4", 4), ("A4", 2), ("C5", 3), ("B4", 1), ("A4", 2), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6),
               ("A4", 4), ("A4", 2), ("C5", 3), ("B4", 1), ("A4", 2), ("G4", 3), ("A4", 1), ("G4", 2), ("E4", 6),
               ("D5", 4), ("D5", 2), ("F5", 3), ("D5", 1), ("B4", 2), ("C5", 6), ("E5", 6),
               ("C5", 3), ("G4", 1), ("E4", 2), ("G4", 3), ("F4", 1), ("D4", 2), ("C4", 12)]


def caixinha(o, t0, colcheia=0.30, ate=None, desafina_max=0.9, falhas=0.25, rng=None, vel=0.55, freio=1.6):
    """a caixinha perdendo corda: o andamento vai freando (colcheia × até `freio`), a afinação escorrega pra baixo e
    oscila, e no fim notas falham. Devolve o tempo da última nota."""
    rng = rng or np.random.default_rng(14); t = t0; notas = NOITE_FELIZ[:ate] if ate else NOITE_FELIZ; n = len(notas)
    for i, (nt, d) in enumerate(notas):
        p = i / max(1, n - 1)
        desaf = -desafina_max * p ** 1.5 + 0.18 * np.sin(i * 1.7) * p          # escorrega e "balança"
        if not (p > 0.55 and rng.random() < falhas * p):                           # notas que não tocam
            o.toque("glock", nt, t, vel=vel * (1 - 0.35 * p), desafina=desaf + 12, pan=-0.15, molhado=1.0)
        t += d * colcheia * (1 + (freio - 1) * p ** 2)
    return t


def sfx(buf, arq, t, vel=1.0, transp=0.0, passa_baixa=None, pan=0.0, dur=None):
    x = carregar(str(arq)) if str(arq).endswith(".wav") else _mp3(arq)
    if transp: x = reamostrar(x, 2 ** (-transp / 12))
    if dur: x = x[: int(dur * SR)].copy(); f = min(len(x), int(0.3 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    if passa_baixa: x = sosfilt(butter(2, passa_baixa, fs=SR, output="sos"), x, axis=0)
    i = int(t * SR); x = x[: len(buf) - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x)] += x * vel * np.array([l, r], np.float32) * 1.414


def _mp3(arq):
    import subprocess, io
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-f", "wav", "-ar", str(SR), "-ac", "2", "-"],
                         capture_output=True, check=True).stdout
    x, _ = sf.read(io.BytesIO(raw), dtype="float32"); return x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.1


def main():
    saida = sys.argv[1]; DUR = 104; rng = np.random.default_rng(5)
    o = Orquestra(DUR)
    # 1) bordão grave em semitom (Mi–Fá), contrabaixo + cellos, inchando devagar
    for k, t in enumerate(range(6, 84, 13)):
        n = ("E2", "F2")[k % 2]
        o.cresc("cb", n, t, 14, 0.15, 0.55 + 0.05 * k)
        o.cresc("vc", n.replace("2", "3"), t + 0.5, 13.5, 0.05, 0.3 + 0.04 * k)
    # 2) a caixinha: primeira vez quase limpa; segunda (mais perto do fim) desafinando e falhando
    caixinha(o, 14, colcheia=0.30, ate=14, desafina_max=0.25, falhas=0.0, rng=rng)
    caixinha(o, 44, colcheia=0.32, desafina_max=1.1, falhas=0.45, rng=rng, vel=0.6, freio=2.3)
    # 3) violinos em trêmulo, agudo, em cluster (Mi5, Fá5, Sol5) crescendo até a batida
    for n, pan in (("E5", -0.4), ("F5", 0.4), ("G#5", 0.0)):
        o.cresc("vlns_trem", n, 62, 21, 0.02, 0.7, pan=pan)
    o.cresc("vla_trem", "B3", 64, 19, 0.05, 0.6)
    for t in (70, 74, 77, 79, 80.5, 81.6, 82.4):                  # tímpanos que aceleram (os passos)
        o.golpe("timp", t, vel=0.35 + 0.08 * (t - 70) / 3, k=int(t))
    o.golpe("rufo", 79.5, vel=0.7)
    # 4) o impacto depois das batidas: bumbo + tam-tam + cluster grave
    o.golpe("bumbo", 92.6, vel=1.3); o.golpe("gongo", 92.6, vel=0.9)
    for n in ("C2", "C#2", "G2"): o.nota("cb" if n.endswith("2") else "vc", n, 92.6, 6, vel=0.8, ataque=0.01, solta=3)
    o.nota("vlns_trem", "C#6", 92.6, 7, vel=0.35, ataque=0.01, solta=3)
    caixinha(o, 97.5, colcheia=0.45, ate=4, desafina_max=1.5, falhas=0.0, vel=0.35)     # a caixinha volta, quebrada
    arq_o = Path(saida).with_suffix(".orq.wav")
    o.salvar(str(arq_o), rev=0.38, silencios=[(83.4, 6.4, 0.35)])

    # 5) sons por cima: vento, sinos de vaca chegando, sinos de trenó uma oitava abaixo, corrente, sino de igreja
    buf = np.zeros((int(DUR * SR) + SR * 4, 2), np.float32)
    vento = _mp3(SONS / "ep11_vento_pinheiros.mp3")
    k = min(len(vento), len(buf)); buf[:k] += vento[:k] * 0.55
    VACA = sorted(glob.glob(str(BASE / "VSCO 1 Percussion/varMetal/various/cowbell_*.wav")))
    t = 3.0
    while t < 82:                                                   # passos de quem carrega sinos: cada vez mais perto
        p = t / 82; perto = p ** 2
        sfx(buf, VACA[int(rng.integers(len(VACA)))], t, vel=0.08 + 0.9 * perto, transp=-(9 - 4 * p),
            passa_baixa=900 + 5000 * perto, pan=float(np.sin(t * 0.7)) * 0.5)
        t += (1.9 - 1.2 * p) * (0.8 + 0.4 * rng.random())
    TRENO = sorted(glob.glob(str(BASE / "Miscellania Raw/Misc 2/sleighbell*.wav")))
    for t in np.arange(30, 60, 2.6):
        sfx(buf, TRENO[int(rng.integers(len(TRENO)))], float(t), vel=0.35, transp=-12, passa_baixa=2500, pan=0.4)
    CORR = BASE / "Miscellania Raw/Misc 1/chain_grind.wav"
    for t in (36, 58, 71, 78): sfx(buf, CORR, t, vel=0.25 + 0.01 * t, transp=-3, passa_baixa=3000, pan=-0.3)
    SINO = BASE / "Percussion/TB_hit_C4_v4_rr1.wav"
    for t in (10, 40): sfx(buf, SINO, t, vel=0.55, transp=5, passa_baixa=2200)
    for t in (64,): sfx(buf, BASE / "Percussion/susCymb1-bow-2.wav", t, vel=0.6)
    for t, v in ((86.2, 1.0), (87.4, 1.05), (88.6, 1.15)):            # as três batidas (no silêncio)
        sfx(buf, SONS / "ep10_batida_madeira.mp3", t, vel=v, dur=0.9)
    sfx(buf, BASE / "Percussion/susCymb1-bow-4.wav", 93, vel=0.5)
    # mistura
    orq, _ = sf.read(str(arq_o), dtype="float32")
    n = min(len(orq), len(buf)); y = orq[:n] * 0.8 + buf[:n] * 1.6
    y[int(83.4 * SR):int(85.9 * SR)] *= np.linspace(1, 0.15, int(2.5 * SR))[:, None]   # só o vento some antes das batidas
    y = y[: int(DUR * SR)]; f = int(2.5 * SR); y[-f:] *= np.linspace(1, 0, f)[:, None]
    y /= np.abs(y).max() / 0.9
    sf.write(saida, y, SR); arq_o.unlink()
    print("ok", saida)


if __name__ == "__main__":
    main()
