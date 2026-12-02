"""Trilha de fundo dos CONTOS DO ABRIGO (kaidan para ouvir no escuro, 02/12). Usuário: "a trilha sonora de fundo é uma
das principais coisas nesse estilo de vídeo, e faz uma enorme diferença se for boa ou ruim".

Princípios (o público usa para DORMIR):
  - nada de pancada, nada de susto na música; volume quase constante (sem picos), graves macios, agudos aparados;
  - nunca loop audível: tudo gerado com acaso controlado (cada nota, cada gota de chuva é nova);
  - "ma" (間): espaço entre as frases; a música aparece e some, o ambiente segura o silêncio;
  - cada conto tem o seu LUGAR sonoro (a cidade, a neve, a montanha, o mar, o pátio do poço), com cruzamento lento
    de 6 s entre eles; a chuva é a cama que liga tudo (some só na neve);
  - escala japonesa miyako-bushi em ré (ré–mi♭–sol–lá–si♭): melancólica sem ser tensa; no fim, a música resolve
    para a escala yo (ré–mi–sol–lá–si), mais aberta: descanso.

Camadas:
  CHUVA     sintetizada (ruído rosa filtrado + gotas individuais + goteira do telhado) somada a gravações reais em
            janelas aleatórias com cruzamento — infinita, sem repetir;
  LUGAR     gravações reais do banco do canal (insetos, nevasca, vento nos pinheiros, corujas, riacho, mar);
  BORDÃO    cordas reais (VSCO-2): violoncelo e viola em ondas lentas de 20–30 s, quase inaudíveis;
  KOTO      cordas beliscadas (Karplus-Strong, com a dobra de tom do koto), frases de 2–5 notas a cada 15–35 s;
  BIWA      (só no conto do Hōichi) beliscada grave com o "sawari" (o zumbido da corda encostando);
  SHAKUHACHI sopro longo com meri (entra abaixo e sobe), raro;
  SINO      taça de templo (rin) e o sino grande (gongo real uma oitava abaixo), raríssimos, muito longe.

Uso: python3 trilha_kaidan.py demo saida.mp3            (1 min de cada lugar, para aprovar)
     python3 trilha_kaidan.py plano plano.json saida.mp3 (os tempos reais da montagem)"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

FERR = Path(__file__).resolve().parents[2] / "painel" / "ferramentas"; SONS = FERR.parent / "sons"
sys.path.insert(0, str(FERR))
from orquestra import Orquestra, SR  # noqa: E402
from sintetizar_trilha import hz  # noqa: E402

rng = np.random.default_rng(2026)
MIYAKO = ["D3", "Eb3", "G3", "A3", "Bb3", "D4", "Eb4", "G4", "A4", "Bb4", "D5"]
YO = ["D3", "E3", "G3", "A3", "B3", "D4", "E4", "G4", "A4", "B4", "D5"]

# o LUGAR de cada parte: (gravações, volume, chuva 0–1, cor da música)
LUGARES = {
    "abertura": ([], 0.0, 1.0, "casa"),
    "mujina": (["ep08_campo_noite", "ep09_mata_noite"], 0.35, 0.35, "cidade"),
    "yukionna": (["ep11_nevasca", "ep11_vento_pinheiros"], 0.55, 0.0, "neve"),
    "rokurokubi": (["ep10_arrozal_noite", "ep09_mata_noite"], 0.45, 0.25, "montanha"),   # 02/12: o riacho e a ep06_mata_noite tinham estalos
    "hoichi": (["ep12_mar_noite"], 0.6, 0.55, "mar"),
    "okiku": (["ep10_arrozal_noite", "ep09_mata_noite"], 0.45, 0.2, "poco"),
    "fecho": ([], 0.0, 1.0, "descanso"),
}


def carregar_mp3(nome):
    y, sr = sf.read(str(SONS / f"{nome}.mp3"), always_2d=True)
    if sr != SR:
        import math
        idx = np.arange(0, len(y), sr / SR); y = np.stack([np.interp(idx, np.arange(len(y)), y[:, c]) for c in range(y.shape[1])], 1)
    if y.shape[1] == 1: y = np.repeat(y, 2, 1)
    return y.astype(np.float32)


def leito(nomes, dur):
    """ambiente contínuo a partir de gravações curtas: janelas aleatórias de 8–20 s, cruzadas em 3 s (nunca a mesma
    emenda; entra a outra gravação de vez em quando)"""
    fontes = [carregar_mp3(n) for n in nomes]; n = int(dur * SR); out = np.zeros((n, 2), np.float32)
    t = 0; cf = int(3 * SR)
    while t < n:
        src = fontes[0] if (len(fontes) == 1 or rng.random() < 0.7) else fontes[int(rng.integers(1, len(fontes)))]
        L = int(rng.uniform(8, 20) * SR); L = min(L, len(src) - 1)
        a = int(rng.integers(0, max(1, len(src) - L))); pedaco = src[a:a + L].copy()
        if rng.random() < 0.5: pedaco = pedaco[:, ::-1]                      # troca os lados (estéreo)
        env = np.ones(len(pedaco)); r = min(cf, len(pedaco) // 2)
        env[:r] = np.sin(np.linspace(0, np.pi / 2, r)) ** 2; env[-r:] = np.cos(np.linspace(0, np.pi / 2, r)) ** 2
        fim = min(n, t + len(pedaco)); out[t:fim] += (pedaco * env[:, None])[:fim - t]
        t += len(pedaco) - r
    return out


def chuva(dur):
    """chuva sintetizada: cama de ruído rosa (filtrada, respirando devagar) + gotas + goteira no telhado"""
    n = int(dur * SR); out = np.zeros((n, 2), np.float32)
    for c in range(2):
        w = rng.standard_normal(n).astype(np.float32)
        rosa = sosfilt(butter(1, 900, fs=SR, output="sos"), w)                 # aproxima o rosa
        rosa = sosfilt(butter(2, [180, 7000], "band", fs=SR, output="sos"), rosa)
        resp = 0.8 + 0.2 * np.sin(2 * np.pi * np.arange(n) / SR / rng.uniform(17, 29) + rng.random() * 6)
        out[:, c] = rosa * resp * 0.5
    gotas = int(dur * 55)                                                      # gotas individuais
    for _ in range(gotas):
        i = int(rng.integers(0, n - 2000)); L = int(rng.integers(120, 600)); tt = np.arange(L) / SR
        f = rng.uniform(1800, 5200); g = np.sin(2 * np.pi * f * tt * (1 - tt * 18)) * np.exp(-tt * rng.uniform(90, 260))
        p = rng.uniform(0, 1); out[i:i + L, 0] += g * (1 - p) * 0.05; out[i:i + L, 1] += g * p * 0.05
    t = rng.uniform(1, 4)                                                      # goteira: pinga do beiral, irregular
    while t < dur - 1:
        i = int(t * SR); L = int(0.25 * SR); tt = np.arange(L) / SR; f = rng.uniform(700, 1100)
        g = np.sin(2 * np.pi * f * tt * (1 + tt * 3)) * np.exp(-tt * 28) * 0.07
        out[i:i + L, 0] += g * 0.6; out[i:i + L, 1] += g * 0.4; t += rng.uniform(1.3, 6.5)
    real = leito(["ep10_chuva_mata", "chuva_externa", "ep09_seul_chuva"], dur) * 0.55
    return out * 0.6 + real


def koto(f, vel=0.15, dur=5.0, sawari=0.0):
    """corda beliscada com a dobra de tom no ataque (o dedo pressiona a corda atrás da ponte)"""
    n = int(dur * SR); p0 = SR / f; buf = rng.uniform(-1, 1, int(p0) + 2); out = np.zeros(n); pos = 0.0
    curva = 1 + 0.012 * np.exp(-np.arange(n) / SR / 0.08) * (1 if rng.random() < 0.5 else 0)
    for i in range(n):
        k = int(pos) % len(buf); out[i] = buf[k]
        buf[k] = 0.997 * 0.5 * (buf[k] + buf[(k + 1) % len(buf)]); pos += curva[i]
    t = np.arange(n) / SR; s = out * np.exp(-t * 0.7)
    if sawari: s = np.tanh(s * (1 + 6 * sawari)) * 0.8 + s * 0.2             # o zumbido da biwa
    s = sosfilt(butter(2, 4200, fs=SR, output="sos"), s)
    return s / (np.abs(s).max() + 1e-9) * vel


def shakuhachi(f, dur, vel=0.08):
    n = int(dur * SR); t = np.arange(n) / SR
    fi = f * 2 ** ((-70 * np.exp(-t / 0.5) + 14 * np.sin(2 * np.pi * 4.6 * t) * np.clip((t - dur * 0.6) / (dur * 0.3), 0, 1)) / 1200)
    ph = 2 * np.pi * np.cumsum(fi) / SR; tom = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    ar = sosfilt(butter(2, [f * 0.8, f * 3.5], "band", fs=SR, output="sos"), rng.standard_normal(n))
    ar /= np.abs(ar).max() + 1e-9
    env = np.minimum(1, t / 0.6) * np.clip((dur - t) / 1.5, 0, 1)
    s = (tom * 0.75 + ar * 0.35) * env
    return s / (np.abs(s).max() + 1e-9) * vel


def rin(f, vel=0.05, dur=14.0):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for r, a, d in ((1.0, 1.0, 0.16), (2.71, 0.45, 0.28), (5.12, 0.2, 0.5), (8.2, 0.08, 0.8)):
        s += a * np.sin(2 * np.pi * f * r * t + rng.random() * 6) * np.exp(-t * d) * (1 + 0.15 * np.sin(2 * np.pi * 0.7 * t))
    return s * np.minimum(1, t / 0.004) * vel


def amaciar(x, crista_db):
    """limitador por envelope: nenhum pico passa 'crista_db' acima do volume médio dos últimos ~3 s (sapo alto,
    respingo, uma nota mais forte) — o ataque é rápido e a volta é lenta, sem bombear"""
    a = np.abs(x).max(1)
    rms = np.sqrt(sosfilt(butter(1, 0.3, fs=SR, output="sos"), a ** 2).clip(1e-12))
    pico = sosfilt(butter(1, 30, fs=SR, output="sos"), a)
    teto = rms * 10 ** (crista_db / 20)
    g = np.minimum(1.0, teto / np.maximum(pico, 1e-9))
    g = sosfilt(butter(1, 4, fs=SR, output="sos"), g)                        # volta suave
    return x * np.clip(g, 0.05, 1.0)[:, None].astype(np.float32)


class Mix:
    def __init__(self, dur): self.n = int(dur * SR); self.y = np.zeros((self.n, 2), np.float32); self.seco = np.zeros_like(self.y)

    def por(self, x, t, pan=0.0, vel=1.0, seco=False):
        i = int(t * SR); x = np.asarray(x, np.float32)
        if x.ndim == 1: x = np.stack([x * (1 - pan) * 0.71 * 1.41, x * (1 + pan) * 0.71 * 1.41], 1) / 2
        j = min(self.n, i + len(x))
        if j > i: (self.seco if seco else self.y)[i:j] += x[:j - i] * vel


def frase_koto(M, t, escala, vel=0.12, sawari=0.0, oitava=0):
    """2–5 notas descendo ou subindo por grau, com tempo livre (rubato), às vezes uma nota repetida (eco)"""
    k = int(rng.integers(3, len(escala) - 3)); n = int(rng.integers(2, 6)); passo = int(rng.choice([-1, -1, 1]))
    for j in range(n):
        f = hz(escala[max(0, min(len(escala) - 1, k))]) * 2 ** oitava
        M.por(koto(f, vel * rng.uniform(0.7, 1.0), dur=5.5, sawari=sawari), t, pan=rng.uniform(-0.35, 0.35))
        if rng.random() < 0.2: M.por(koto(f * 2, vel * 0.35, dur=4.0), t + 0.09, pan=0.2)   # harmônico
        t += rng.uniform(0.6, 1.6) * (1 + 0.25 * j); k += passo
    return t


def compor(plano, dur, saida):
    """plano: [(nome, ini, fim)] com os nomes de LUGARES"""
    M = Mix(dur); o = Orquestra(dur + 5)
    cama = np.zeros((M.n, 2), np.float32)
    ch = chuva(dur)
    for nome, a, b in plano:                                              # chuva + lugar, cruzando em 6 s
        sons, vlug, vch, cor = LUGARES[nome]
        i, j = int(max(0, a - 3) * SR), int(min(dur, b + 3) * SR); L = j - i
        env = np.ones(L); r = min(int(6 * SR), L // 2)
        env[:r] = np.sin(np.linspace(0, np.pi / 2, r)) ** 2; env[-r:] = np.cos(np.linspace(0, np.pi / 2, r)) ** 2
        if vch: cama[i:j] += ch[i:j] * vch * env[:, None] * 0.55
        if sons: cama[i:j] += leito(sons, L / SR)[:L] * vlug * env[:, None] * 0.6
        # música, pela cor do lugar
        esc = YO if cor == "descanso" else MIYAKO
        t = a + rng.uniform(2, 6)
        while t < b - 6:                                                  # bordão: ondas lentas, quase inaudíveis
            o.cresc("vc", "D2" if cor != "neve" else "D3", t, 24, 0.02, 0.07, pan=-0.2)
            if rng.random() < 0.6: o.cresc("vla", rng.choice(["A3", "D4", "G3"]), t + 8, 20, 0.0, 0.035, pan=0.25)
            t += rng.uniform(20, 28)
        t = a + rng.uniform(5, 12)
        while t < b - 8:                                                  # koto / biwa
            if cor == "mar":
                t = frase_koto(M, t, esc, vel=0.11, sawari=0.6, oitava=-1)
            elif cor == "neve":
                t = frase_koto(M, t, esc, vel=0.07, oitava=1)              # alto e frágil, como gelo
            else:
                t = frase_koto(M, t, esc, vel=0.09 if cor != "descanso" else 0.07)
            t += rng.uniform(14, 32)                                       # ma: o espaço
        if cor in ("montanha", "mar", "poco", "casa") and b - a > 40:      # shakuhachi, raro
            t = a + rng.uniform(20, 40)
            while t < b - 12:
                nota = rng.choice(["A4", "D5", "G4", "Bb4"] if cor != "descanso" else ["A4", "D5", "B4"])
                M.por(shakuhachi(hz(nota), rng.uniform(6, 9), 0.05), t, pan=rng.uniform(-0.3, 0.3))
                t += rng.uniform(55, 95)
        t = a + rng.uniform(25, 50)
        while t < b - 10:                                                  # sinos, raríssimos
            if rng.random() < 0.5: M.por(rin(hz(rng.choice(["D5", "A5"])), 0.035), t, pan=rng.uniform(-0.5, 0.5))
            else: o.golpe("gongo", t, vel=0.12, transp=-12)
            t += rng.uniform(60, 110)
    trans = Path(saida).with_suffix(".orq.wav"); o.salvar(str(trans), rev=0.45, corte=dur)
    orq, _ = sf.read(str(trans), always_2d=True); trans.unlink()
    # reverb longo (sala de madeira e papel) só na música beliscada
    ir_n = int(3.8 * SR); tt = np.arange(ir_n) / SR
    ir = rng.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-tt / 1.0)[:, None]
    ir = sosfilt(butter(2, 3200, fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    mol = np.stack([fftconvolve(M.y[:, c], ir[:, c])[:M.n] for c in range(2)], 1)
    musica = M.y * 0.6 + mol * 0.9 + orq[:M.n] * 0.5
    y = amaciar(cama, 9.0) * 0.9 + amaciar(musica, 14.0) * 0.55   # nada pode pular acima do resto (quem dorme acorda)
    y = sosfilt(butter(2, 9000, fs=SR, output="sos"), y, axis=0)           # nada de agudo cortante
    y = sosfilt(butter(2, 35, "hp", fs=SR, output="sos"), y, axis=0)
    y = y / (np.abs(y).max() + 1e-9) * 0.85
    wav = Path(saida).with_suffix(".tmp.wav"); sf.write(str(wav), y, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af",
                    f"acompressor=threshold=-32dB:ratio=3:attack=8:release=600:makeup=1,alimiter=limit=0.35:attack=3:release=200,loudnorm=I=-24:TP=-6:LRA=5,afade=t=in:d=4,afade=t=out:st={dur - 6:.2f}:d=6", "-b:a", "192k", str(saida)], check=True)
    wav.unlink(); print("ok", saida, f"{dur:.0f}s")


if __name__ == "__main__":
    if sys.argv[1] == "demo":
        partes = ["abertura", "mujina", "yukionna", "rokurokubi", "hoichi", "okiku", "fecho"]; L = 60.0
        plano = [(p, k * L, (k + 1) * L) for k, p in enumerate(partes)]
        compor(plano, L * len(partes), sys.argv[2])
    else:
        P = json.load(open(sys.argv[2])); compor([tuple(x) for x in P["secoes"]], P["fim"], sys.argv[3])
