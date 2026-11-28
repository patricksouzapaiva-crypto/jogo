"""Smile Dog — sons perturbadores (28/11), um por momento do roteiro (ver ROTEIRO.md, "SONS PERTURBADORES").
Tudo sintetizado aqui, a partir de ruído, senoides e da própria voz do Vigia (nenhuma voz nova).
Saída: SD/sons_perturbadores/<nome>.wav (48 kHz, estéreo) e SD/sons_perturbadores_amostra.mp4 (um depois do outro,
com o nome na tela, para ouvir e aprovar)."""
import os, subprocess, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, lfilter, iirpeak, resample, stft, istft
from PIL import Image, ImageDraw, ImageFont

SD = Path(os.environ.get("SD_TMP", "/tmp/claude-0/sd")); OUT = SD / "sons_perturbadores"; OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
rng = np.random.default_rng(66)


def ler(p, ss=None, to=None):
    a = ["ffmpeg", "-v", "error"] + (["-ss", str(ss), "-to", str(to)] if ss is not None else []) + \
        ["-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).copy()


def bp(x, lo, hi, o=2):
    b, a = butter(o, [lo / (SR / 2), hi / (SR / 2)], "band"); return lfilter(b, a, x).astype(np.float32)


def lp(x, f, o=2):
    b, a = butter(o, f / (SR / 2)); return lfilter(b, a, x).astype(np.float32)


def pico(x, f0, q):
    b, a = iirpeak(f0, q, SR); return lfilter(b, a, x).astype(np.float32)


def env(n, a, r):
    e = np.ones(n, np.float32); a, r = int(a * SR), int(r * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e


def eco(x, atraso, ganho, n=4):
    y = np.concatenate([x, np.zeros(int(atraso * SR * n), np.float32)])
    for k in range(1, n + 1):
        i = int(atraso * SR * k); y[i:i + len(x)] += x * ganho ** k
    return y


def tom(x, semitons):
    """muda o tom esticando no tempo (fica mais grave E mais lento, como fita)"""
    f = 2 ** (semitons / 12); return resample(x, int(len(x) / f)).astype(np.float32)


def norm(x, pico_=0.8):
    return (x / (np.abs(x).max() + 1e-9) * pico_).astype(np.float32)


def salvar(nome, x, largura=0.0):
    x = norm(x)
    # um pouco de estéreo: o lado direito atrasado alguns ms
    d = int(largura * SR); r = np.concatenate([np.zeros(d, np.float32), x])[:len(x)]
    st = np.stack([x, r * 0.9 + x * 0.1 if d else x], 1)
    with wave.open(str(OUT / f"{nome}.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
    return st


# 1) "espalhe a palavra" ao contrário, grave, num telefone, por baixo
def sussurro_invertido():
    v = ler(SD / "gancho_bruto.wav", 21.95, 24.3)
    v = tom(v[::-1], -7)
    v = bp(v, 300, 3000, 3)
    v = v + bp(rng.normal(0, 1, len(v)).astype(np.float32), 2000, 6000) * 0.02
    return eco(v * env(len(v), 0.4, 0.8), 0.19, 0.45, 5)


# 2) o disquete chia ao derreter e o chiado vira um ganido
def chiado_ganido():
    n = int(4.5 * SR); t = np.arange(n) / SR
    chi = bp(rng.normal(0, 1, n).astype(np.float32), 3000, 9000) * env(n, 0.3, 2.5) * 0.5
    f = 1150 * np.exp(-t * 0.35) + 380                                         # desce como um ganido
    fase = 2 * np.pi * np.cumsum(f) / SR
    vib = 1 + 0.03 * np.sin(2 * np.pi * 6.5 * t)
    gan = (np.sin(fase * vib) + 0.35 * np.sin(2 * fase * vib) + 0.15 * np.sin(3 * fase)) * env(n, 1.4, 1.6) * 0.35
    gan = gan * (0.6 + 0.4 * rng.random(n).astype(np.float32))                # áspero
    return eco(chi + gan.astype(np.float32), 0.11, 0.35, 4)


# 3) ofego de cachorro lento demais, perto do ouvido
def ofego_lento():
    um = []
    for _ in range(6):
        d = rng.uniform(0.22, 0.3); n = int(d * SR)
        x = bp(rng.normal(0, 1, n).astype(np.float32), 500, 2600) * np.sin(np.linspace(0, np.pi, n)) ** 2
        um.append(x); um.append(np.zeros(int(rng.uniform(0.05, 0.12) * SR), np.float32))
    x = np.concatenate(um)
    x = tom(x, -10)                                                            # 3× mais lento e grave
    return pico(x, 700, 2) * 0.6 + lp(x, 900) * 0.8


# 4) caixinha de música desafinada: 4 notas, para no meio da 4ª
def caixinha():
    notas = [(659.3, 0.0), (783.9, 0.55), (987.8, 1.1), (932.3, 1.65)]       # a última sai do tom
    n = int(3.6 * SR); x = np.zeros(n, np.float32); t = np.arange(int(1.8 * SR)) / SR
    for i, (f, quando) in enumerate(notas):
        f *= 2 ** (rng.uniform(-0.45, 0.45) / 12)
        som = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)) * np.exp(-t * 2.2)
        if i == 3: som = som[:int(0.09 * SR)] * env(int(0.09 * SR), 0, 0.01)   # a mola trava
        k = int(quando * SR); x[k:k + len(som)] += som.astype(np.float32)
    clic = np.zeros(n, np.float32); k = int(1.74 * SR); clic[k:k + 300] = rng.normal(0, 1, 300) * np.exp(-np.arange(300) / 40)
    return eco(x * 0.5 + pico(clic, 2500, 3) * 0.6, 0.23, 0.3, 3)


# 5) um modem que "ri": o apito de conexão com a cadência de uma risada
def modem_risada():
    n = int(4.0 * SR); t = np.arange(n) / SR
    risada = np.zeros(n, np.float32); x0 = 0.3
    for k in range(9):                                                        # "ha ha ha" que acelera e cai
        d = 0.16 - k * 0.008; i = int(x0 * SR); m = int(d * SR)
        risada[i:i + m] = np.sin(np.linspace(0, np.pi, m)) * (1 - k * 0.06); x0 += d + 0.09 - k * 0.006
    f = 1650 + 450 * np.sin(2 * np.pi * 7 * t) - 600 * t / 4
    tom_ = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + np.sin(2 * np.pi * 2100 * t) * 0.2
    ruido = bp(rng.normal(0, 1, n).astype(np.float32), 1000, 4000) * 0.25
    x = (tom_ + ruido) * risada
    return bp(x.astype(np.float32), 300, 3400, 3)                              # banda de telefone


# 6) estática que desenha um sorriso no espectrograma (escondido)
def espectro_sorriso():
    w, h = 400, 160
    img = Image.new("L", (w, h), 0); d = ImageDraw.Draw(img)
    d.arc([40, -120, 360, 130], 20, 160, fill=255, width=7)                    # a boca
    for i in range(14):                                                        # os dentes
        x = 92 + i * 16; d.line([(x, 86 + abs(i - 6.5) * -2.6), (x, 112 - abs(i - 6.5) * 2.2)], fill=200, width=3)
    d.ellipse([110, 20, 140, 44], fill=255); d.ellipse([260, 20, 290, 44], fill=255)   # os olhos
    m = np.asarray(img, np.float32)[::-1] / 255                                # agudo em cima
    nper = 1024; dur = 3.0
    _, _, Z = stft(rng.normal(0, 1, int(dur * SR)), SR, nperseg=nper)
    F, T = Z.shape
    lo, hi = int(F * 0.08), int(F * 0.62)
    mag = np.zeros((F, T), np.float32)
    mm = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((T, hi - lo), Image.BILINEAR), np.float32) / 255
    mag[lo:hi] = mm
    fase = np.exp(1j * rng.uniform(0, 2 * np.pi, (F, T)))
    _, x = istft(mag * fase * 3 + Z * 0.08, SR, nperseg=nper)
    return x.astype(np.float32) * env(len(x), 0.3, 0.4)


# 7) o canto do quarto: sub-grave quase inaudível + unhas no chão
def canto_do_quarto():
    n = int(6.0 * SR); t = np.arange(n) / SR
    sub = (np.sin(2 * np.pi * 19 * t) * 0.6 + np.sin(2 * np.pi * 31 * t + np.sin(t)) * 0.4) * env(n, 2.0, 2.0)
    unhas = np.zeros(n, np.float32)
    for q in [2.2, 2.45, 2.62, 3.9, 4.05, 4.22, 4.31]:
        i = int(q * SR); unhas[i:i + 500] += rng.normal(0, 1, 500) * np.exp(-np.arange(500) / 45)
    unhas = pico(unhas, 3200, 4) * 0.7 + pico(unhas, 900, 3) * 0.4
    return (sub * 0.7 + unhas).astype(np.float32)


# 8) dentes rangendo (uma fração de segundo, dentro do barulho do HD)
def dentes():
    n = int(1.2 * SR); x = np.zeros(n, np.float32); q = 0.0
    while q < 1.0:
        i = int(q * SR); x[i:i + 120] += rng.normal(0, 1, 120) * np.exp(-np.arange(120) / 20); q += rng.uniform(0.004, 0.02)
    x = pico(x, 2400, 2) + pico(x, 5200, 3) * 0.6
    return x * env(n, 0.15, 0.4)


SONS = [("1 · sussurro invertido", "MARY_E.LOG — \"Ele falava com ela.\"", sussurro_invertido, 0.012),
        ("2 · chiado que vira ganido", "MARY_E.LOG — o disquete derrete", chiado_ganido, 0.008),
        ("3 · ofego lento", "NOITE 1 → NOITE 2", ofego_lento, 0.02),
        ("4 · caixinha desafinada", "REGRA.TXT — \"OU ELE VEM.\"", caixinha, 0.01),
        ("5 · modem que ri", "VERSOES\\ — as miniaturas", modem_risada, 0.0),
        ("6 · sorriso no espectrograma", "ATAQUE.HTM — a página recarrega", espectro_sorriso, 0.0),
        ("7 · o canto do quarto", "NOITE 4 — o canto esquerdo", canto_do_quarto, 0.015),
        ("8 · dentes", "SMILE.JPG carregando", dentes, 0.006)]


def amostra():
    """um depois do outro, sobre o zumbido do CRT, com o nome na tela"""
    peda, cartas, t = [], [], 0.0
    zum = lambda n: (sum(np.sin(2 * np.pi * 60 * k * np.arange(n) / SR) / k ** 1.6 for k in range(1, 6)) * 0.012).astype(np.float32)
    for nome, onde, fn, larg in SONS:
        st = salvar(nome.split(" · ")[1].replace(" ", "_"), fn(), larg)
        pausa = np.zeros((int(1.5 * SR), 2), np.float32)
        bloco = np.concatenate([pausa, st * 0.7, pausa])
        cartas.append((t, t + len(bloco) / SR, nome, onde)); t += len(bloco) / SR
        peda.append(bloco)
    a = np.concatenate(peda); a += zum(len(a))[:, None]
    a = np.clip(a, -1, 1)
    wav = SD / "sons_perturbadores_amostra.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 54)
    fn_ = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 34)
    lista = []
    for i, (a0, a1, nome, onde) in enumerate(cartas):
        img = Image.new("RGB", (1920, 1080), (4, 4, 6)); d = ImageDraw.Draw(img)
        d.text((160, 440), nome, font=fb, fill=(215, 215, 210)); d.text((160, 530), onde, font=fn_, fill=(150, 150, 150))
        p = SD / f"carta_{i}.png"; img.save(p); lista.append(f"file '{p}'\nduration {a1 - a0:.3f}")
    lista.append(f"file '{SD / f'carta_{len(cartas) - 1}.png'}'")
    (SD / "cartas.txt").write_text("\n".join(lista))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(SD / "cartas.txt"), "-i", str(wav),
                    "-c:v", "libx264", "-r", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-af", "loudnorm=I=-18:TP=-1.5", "-shortest", "-movflags", "+faststart",
                    str(SD / "sons_perturbadores_amostra.mp4")], check=True)
    print("ok", SD / "sons_perturbadores_amostra.mp4")


if __name__ == "__main__":
    amostra()
