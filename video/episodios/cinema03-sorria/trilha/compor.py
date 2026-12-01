"""Trilha de "O QUE É A CRIATURA? #3 — Sorria" (01/12), composta sobre os tempos da montagem (montar_roteiro.py →
trilha/plano.json). Tudo a partir do TEMA APROVADO (tema_pesado.py, 30/11): a melodia "feliz" original lenta e pesada nos
metais graves sobre acordes menores (sorriso forçado), o ostinato que manca em 7/8, a caixinha que repete a melodia.
Regras: bordão grave contínuo do começo ao fim (nunca silêncio, "nada de vazio parecendo erro"); nas falas do filme a
música desce 9 dB (nunca some); o veredito cai no carimbo "DIAGNÓSTICO".
Uso: python3 compor.py episodio plano.json saida.mp3"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parents[2] / "painel" / "ferramentas"))
from orquestra import Orquestra, SR  # noqa: E402
import tema_pesado as T  # noqa: E402

rng = np.random.default_rng(13)


def encher(f, a, b, **kw):
    """repete o motivo f(o, t, ...) -> t_fim de a até b (com respiro curto entre as repetições)"""
    t = a
    while t < b - 6:
        t = f(t, **kw) + 1.2
    return t


def episodio(plano, saida):
    fim = plano["fim"]; o = Orquestra(fim + 10)
    t = 0.0
    while t < fim:                                   # o bordão (Dó grave), em ondas de 18 s que se cruzam
        o.cresc("cb", "C2", t, 20, 0.14, 0.2); o.cresc("vc", "G2", t + 9, 20, 0.05, 0.09, pan=0.3); t += 18
    col = 0.21

    def cx(t, vel=0.32, d=-0.25, c=0.46):          # a caixinha distante, a melodia inteira (~13 s)
        return T.caixinha(o, t, c, vel=vel, desafina=d)

    def ost(t, ate, v0=0.25, v1=0.45):
        return T.ostinato(o, t, ate, col, v0, v1, rng=rng)

    def metais(t, vel=0.35, din="m"):
        return T.tema_metais(o, t, 0.44, vel, din=din)

    def pad(a, b, notas=("Eb3", "G3"), vel=0.12):
        for k, n in enumerate(notas):
            o.cresc("vla", n, a, b - a, vel * 0.6, vel, pan=(-0.3, 0.3)[k % 2])

    for nome, a, b in plano["secoes"]:
        d = b - a
        if nome == "gancho":
            o.golpe("prato_susp", a + 0.3, vel=0.35); t = cx(a + 1.0, 0.3)
            ost(t + 0.5, b - 1, 0.2, 0.55); o.cresc("vlns_trem", "Db5", max(a, b - 14), min(14, d), 0.0, 0.35)
        elif nome == "apresenta":
            o.golpe("bumbo", a, vel=0.8); metais(a + 0.4, 0.4)
        elif nome in ("pistas", "julgamento"):
            ost(a, b, 0.22, 0.38); pad(a, b)
            for k in range(int(d // 40)): cx(a + 20 + 40 * k, 0.22)
        elif nome == "corrente":
            pad(a, b, ("C3", "Eb3")); encher(lambda t, **_: cx(t, 0.3, -0.35), a + 0.5, b)
        elif nome == "parasita":
            ost(a, b, 0.3, 0.55); metais(a + 1.0, 0.3)
            o.cresc("vc_trem", "C3", a, d, 0.05, 0.3)
        elif nome == "doenca":
            pad(a, b, ("D3", "Ab3")); encher(lambda t, **_: cx(t, 0.28, -0.6, 0.55), a + 0.5, b)
        elif nome == "culpa":
            pad(a, b, ("C3", "Ab3"), 0.22); o.cresc("vlns_trem", "C5", a, d, 0.1, 0.3)
            ost(a, b, 0.2, 0.35)
            encher(lambda t, **_: cx(t, 0.26, -0.15, 0.6), a + 3, b)
        elif nome in ("duchenne", "werther", "kuru"):
            pad(a, b, ("C3", "G3") if nome != "kuru" else ("Bb2", "F3"), 0.2)
            ost(a, b, 0.18, 0.34)
            encher(lambda t, **_: cx(t, 0.26, -0.3, 0.55), a + 1.0, b)
        elif nome == "spoiler":
            o.golpe("gongo", a + 0.2, vel=0.5)
            ost(a + 1.5, b - 4, 0.3, 0.8); metais(a + 6, 0.45, "m")
            for n, p in (("C5", -0.4), ("Db5", 0.4)): o.cresc("vlns_trem", n, a + d * 0.4, d * 0.6, 0.0, 0.5, pan=p)
            for tt in np.arange(a + d * 0.5, b - 3, col * 7 * 2): o.golpe("bumbo", float(tt), vel=0.45)
        elif nome == "decisao":
            ost(a, b, 0.35, 0.6); o.cresc("vlns_trem", "Db5", a, d, 0.0, 0.35)
        elif nome == "veredito":
            pass                                   # o clímax entra pelo plano["veredito"] (abaixo)
        elif nome == "porque":
            pad(a, b, ("C3", "Eb3"), 0.14); ost(a, b, 0.25, 0.5)
            for k in range(int(d // 45)): cx(a + 10 + 45 * k, 0.24)
        elif nome == "fecho":
            pad(a, b, ("C3", "G3"), 0.2); o.cresc("vc", "Eb3", a, d, 0.08, 0.14)
            ost(a, max(a + 10, b - 34), 0.16, 0.26)
            cx(a + 3, 0.28, -0.2, 0.55)
            cx(max(a + 2, b - 30), 0.4, 0.0, 0.5)   # a caixinha sozinha, certinha (o sorriso), no fim
    v = plano.get("veredito")
    if v:                                          # o carimbo DIAGNÓSTICO: golpe + a melodia em fortíssimo
        o.golpe("bumbo", v, vel=1.3); o.golpe("gongo", v, vel=0.9); o.golpe("prato", v, vel=0.5)
        fv = T.tema_metais(o, v + 0.4, 0.36, 0.8, din="f")
        for n in ("C5", "E5", "G5"): o.cresc("vlns", n, v + 0.4, fv - v, 0.25, 0.6)
        for tt in np.arange(v + 0.4, fv, 0.36 * 8): o.golpe("timp", float(tt), vel=0.7)
    for g in plano.get("golpes", []):
        o.golpe("timp", g, 0.55, int(g))
    wav = Path(saida).with_suffix(".wav"); o.salvar(wav, rev=0.33, corte=fim)
    y, sr = sf.read(wav)
    g = sosfilt(butter(4, 180, fs=sr, output="sos"), y, axis=0)          # o peso do grave (como no tema)
    y = y + 0.35 * np.tanh(g * 4) / 4 * 3
    env = np.ones(len(y))
    for a, b in plano.get("furos", []):            # fala do filme: a música desce 9 dB e volta devagar
        i, j, r = int(a * sr), int(b * sr), int(1.2 * sr)
        env[i:j] = np.minimum(env[i:j], 0.35)
        env[max(0, i - r):i] = np.minimum(env[max(0, i - r):i], np.linspace(1, 0.35, i - max(0, i - r)))
        env[j:j + r] = np.minimum(env[j:j + r], np.linspace(0.35, 1, len(env[j:j + r])))
    y = y * env[:, None]; y = y / np.abs(y).max() * 0.9
    sf.write(wav, y, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", f"afade=t=out:st={fim - 4:.2f}:d=4", "-b:a", "192k",
                    str(saida)], check=True); wav.unlink()
    print("ok", saida, f"{fim:.1f}s")


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "episodio":
    episodio(json.load(open(sys.argv[2])), sys.argv[3])
