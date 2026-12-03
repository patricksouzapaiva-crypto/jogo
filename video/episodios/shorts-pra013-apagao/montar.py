"""PRA-013 | O Apagão — Short de teste (03/12), 30 s, 1080×1920, sem narração (roteiro e artes do usuário).
Imagens: o pacote do usuário (PRA-013/assets, fora do git em /tmp/claude-0/pra013/zip). Voz do operador: 2 falas
(Speko/Azure "Caio", pt-BR, tom de informe de rotina), passadas por "rádio" (banda de 300–3000 Hz, amostragem 8 kHz,
leve saturação) — desgaste sem mexer no tom. Sons feitos aqui: zumbido elétrico, clique seco, chiado de rádio, botão.
Tempos: LEIA-ME do usuário; a 2ª fala foi posta para TERMINAR aos ~21 s (o chiado corta junto com o "não", e a foto
entra seca aos 21 s), então a pausa sem texto (10) vai de 13 s até o começo da fala.
Uso: python3 montar.py → /tmp/claude-0/pra013/PRA-013_O_Apagao.mp4"""
import subprocess
import numpy as np
import soundfile as sf
from pathlib import Path

P = Path("/tmp/claude-0/pra013"); A = P / "zip/PRA-013/assets"; SR = 48000; DUR = 30.0
rng = np.random.default_rng(13)


def ler(n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(P / n), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def filtro(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X, len(x)).astype(np.float32)


def db(v): return 10 ** (v / 20)


def radio(v):
    v = filtro(v, 320, 2900)
    v = np.repeat(v[::6], 6)[:len(v)]                                   # 8 kHz, cara de gravação de receptor
    v = np.tanh(v / np.abs(v).max() * 2.2) / np.tanh(2.2)               # leve saturação
    return filtro(v, 300, 3200)


def inicio_fala(v, lim=0.02):
    i = np.argmax(np.abs(v) > lim * np.abs(v).max()); return i


mix = np.zeros(int(DUR * SR), np.float32)
def put(x, t, g=1.0):
    i = int(t * SR); j = min(len(mix), i + len(x)); mix[i:j] += x[:j - i] * g

# 0–0,45 s: zumbido elétrico; aos 0,45 s um clique seco o interrompe
t = np.arange(int(0.45 * SR)) / SR
hum = sum(np.sin(2 * np.pi * 60 * k * t) / k ** 1.3 for k in range(1, 9)) + 0.15 * rng.standard_normal(len(t))
hum *= np.minimum(1, t / 0.02); put(hum.astype(np.float32) * db(-24), 0)
clk = rng.standard_normal(int(0.012 * SR)).astype(np.float32) * np.exp(-np.arange(int(0.012 * SR)) / (0.002 * SR))
put(filtro(np.pad(clk, (0, 2000)), 800, 9000) * db(-6) / np.abs(clk).max(), 0.45)

# o chiado de rádio: entra baixo aos 5,6 s (antes do texto 02 sumir) e vai até o fim da última palavra
v1, v2 = radio(ler("v1.wav")), radio(ler("v2.wav"))
T1 = 10.0                                                               # "A energia voltou aqui." (LEIA-ME)
fim2 = 20.92; ult = len(v2) - np.argmax(np.abs(v2[::-1]) > 0.03 * np.abs(v2).max())
T2 = fim2 - ult / SR                                                    # "Lá fora, não." termina ~21 s
n = int((fim2 - 5.6) * SR); ch = filtro(rng.standard_normal(n).astype(np.float32), 400, 5000)
ch += (rng.random(n) < 0.0009).astype(np.float32) * rng.standard_normal(n).astype(np.float32) * 6   # estalos
ch = filtro(ch, 300, 6000); ch /= np.abs(ch).max()
env = np.minimum(1, np.arange(n) / (1.2 * SR)); tt = 5.6 + np.arange(n) / SR
env *= np.where(tt < 7.0, db(-22), db(-17))                              # depois do botão o canal "abre"
put(ch * env, 5.6)

# 7,0 s: o botão do receptor (clique + rajada curta de squelch)
b = int(0.09 * SR); bt = rng.standard_normal(b).astype(np.float32) * np.exp(-np.arange(b) / (0.018 * SR))
put(filtro(np.pad(bt, (0, 4000)), 500, 4000) / np.abs(bt).max() * db(-12), 7.0)

put(v1 / np.abs(v1).max() * db(-7), T1 - inicio_fala(v1) / SR)
put(v2 / np.abs(v2).max() * db(-10), T2)                                # mais baixo
mix[int((fim2 + 0.03) * SR):] = 0                                       # corte seco: foto e preto em silêncio
mix = mix / np.abs(mix).max() * 0.94; sf.write(str(P / "audio.wav"), mix, SR)
print(f"fala 1 aos {T1:.2f} s · fala 2 de {T2:.2f} a {fim2:.2f} s")

# imagem: o pacote do usuário, cortes secos
quadros = [("01_00s_A_estacao", 0, 3), ("02_03s_O_receptor", 3, 7), ("03_07s_Registro_02", 7, T1),
           ("04_Fala_1_A_energia_voltou_aqui", T1, 13), ("10_Fundo_preto_texturizado", 13, T2),
           ("05_Fala_2_La_fora_nao", T2, 21), ("06_21s_Foto_vertical", 21, 23), ("07_Preto_total", 23, 25),
           ("08_25s_Titulo", 25, 26), ("09_26s_Titulo_e_credito", 26, 30)]
lista = P / "lista.txt"
with open(lista, "w") as f:
    for nome, a, b in quadros: f.write(f"file '{A / (nome + '.png')}'\nduration {b - a:.3f}\n")
    f.write(f"file '{A / (quadros[-1][0] + '.png')}'\n")
saida = P / "PRA-013_O_Apagao.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-i", str(P / "audio.wav"),
                "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-c:a", "aac",
                "-b:a", "192k", "-t", str(DUR), "-movflags", "+faststart", str(saida)], check=True)
print("ok", saida)
