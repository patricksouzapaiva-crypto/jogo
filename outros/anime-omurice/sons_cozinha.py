"""Sons de cozinha do omurice (sem música): o vídeo vai para o Instagram/TikTok com a música do app por cima,
mas os sons da cozinha fazem parte da cena (pedido do usuário).

Sons: Sonniss GDC Game Audio Bundle (royalty-free, uso comercial liberado), baixados para
/tmp/claude-0/outros/anime-omurice/sfx/ (fora do git). Cada evento entra e sai com fade curto:
nenhum estalo, nenhum som de falha.

Uso: python3 sons_cozinha.py  → cozinha.wav e Omurice_AmeNoDaidokoro_sons.mp4 (vídeo com marca + só sons de cozinha)
"""
import subprocess

import numpy as np
import soundfile as sf

BASE = "/tmp/claude-0/outros/anime-omurice"
SFX = f"{BASE}/sfx"
SR = 48000
DUR = 31.5
rng = np.random.default_rng(7)


def carrega(nome):
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{SFX}/{nome}.flac", "-ac", "2", "-ar", str(SR),
                        "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(a, np.float32).reshape(-1, 2).astype(np.float64)


S = {n: carrega(n) for n in ["faca", "chiado", "fritura", "cozinhando", "talher", "talheres", "prato",
                             "ovo", "tomate", "despejar", "faca_madeira"]}
def rms90(x):
    q = x.mean(1)
    n = len(q) // 1024 * 1024
    r = np.sqrt((q[:n].reshape(-1, 1024) ** 2).mean(1))
    return np.percentile(r, 90) + 1e-9


for n in S:                                    # nivela pelo volume da parte ativa (-20 dB), os ganhos ficam comparáveis
    S[n] *= 10 ** (-20 / 20) / rms90(S[n])
# leito longo: a gravação da cozinha emendada nela mesma com cruzamento suave de 1 s
c = S["cozinhando"][int(1.0 * SR):]
cf = int(1.0 * SR)
leito = c.copy()
while len(leito) < (DUR + 3) * SR:
    r = np.linspace(0, 1, cf)[:, None]
    leito = np.concatenate([leito[:-cf], leito[-cf:] * (1 - r) + c[:cf] * r, c[cf:]])
S["leito"] = leito

y = np.zeros((int(DUR * SR), 2))


def poe(nome, t, ini, fim, db, f_in=0.01, f_out=0.03):
    x = S[nome][int(ini * SR):int(fim * SR)].copy()
    n_in, n_out = max(1, int(f_in * SR)), max(1, int(f_out * SR))
    x[:n_in] *= np.linspace(0, 1, n_in)[:, None]
    x[-n_out:] *= np.linspace(1, 0, n_out)[:, None]
    a = int(t * SR)
    b = min(len(y), a + len(x))
    y[a:b] += x[:b - a] * 10 ** (db / 20)


# leito: cozinha ao fundo o tempo todo
poe("leito", 0, 0.0, DUR, -12, f_in=0.6, f_out=2.0)

# 01 cebola: faca na tábua, ritmo rápido
for t in (0.15, 0.47, 0.80, 1.12, 1.45, 1.75):
    poe("faca", t + rng.normal(0, 0.012), 1.03, 1.26, -3 + rng.normal(0, 1))
# 02 frango na manteiga e 04 arroz saltando: chiado
poe("chiado", 1.95, 0.0, 3.9, -8, f_in=0.04, f_out=0.4)
poe("fritura", 3.75, 0.0, 2.0, -8, f_in=0.05, f_out=0.3)
# 03 ketchup
poe("chiado", 5.62, 4.0, 7.6, -20, f_in=0.2, f_out=0.4)
poe("tomate", 5.70, 0.05, 1.6, -5, f_in=0.02, f_out=0.2)
# 05 tigela saindo do arroz no prato
poe("prato", 7.72, 0.0, 0.5, -10, f_out=0.1)
# 06 ovo quebrando
poe("ovo", 9.50, 0.12, 1.0, -4, f_in=0.005, f_out=0.15)
# 07 ovos batidos: toquinhos de hashi na tigela de vidro
t = 11.0
while t < 12.45:
    poe("talheres", t + rng.normal(0, 0.008), 0.12, 0.24, -6 + rng.normal(0, 1.5), f_out=0.03)
    t += 0.14
# 08 ovos caindo na manteiga: líquido + chiado subindo
poe("despejar", 12.50, 0.0, 1.6, -5, f_in=0.05, f_out=0.3)
poe("chiado", 12.85, 6.0, 9.0, -10, f_in=0.3, f_out=0.4)
# 09 omelete enrolando: chiado baixo e duas batidinhas no cabo
poe("chiado", 14.38, 9.0, 17.0, -15, f_in=0.2, f_out=0.6)
poe("talher", 14.78, 0.12, 0.42, -16, f_out=0.08)
poe("talher", 15.13, 0.12, 0.42, -17, f_out=0.08)
# 10 omelete pousando no arroz
poe("ovo", 17.75, 1.20, 1.60, -13, f_in=0.01, f_out=0.1)
poe("prato", 17.80, 0.0, 0.35, -22, f_out=0.08)
# 11 faca correndo no omelete
poe("faca_madeira", 20.80, 0.0, 1.2, -10, f_in=0.03, f_out=0.25)
# 12 molho
poe("despejar", 22.70, 1.4, 3.2, -6, f_in=0.1, f_out=0.4)
# 13 colher no prato
poe("talher", 26.38, 0.12, 0.50, -10, f_out=0.08)

# acabamento: sem graves embolados, fade no fim, volume moderado (a música do app entra por cima)
f_out = int(2.0 * SR)
y[-f_out:] *= np.linspace(1, 0, f_out)[:, None]
y = y / (np.abs(y).max() + 1e-9) * 0.8
sf.write(f"{BASE}/_cozinha_bruto.wav", y, SR, subtype="PCM_24")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/_cozinha_bruto.wav", "-af",
                "highpass=f=70,loudnorm=I=-20:TP=-2:LRA=15", "-ar", "48000", f"{BASE}/cozinha.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/Omurice_AmeNoDaidokoro.mp4", "-i", f"{BASE}/cozinha.wav",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-movflags", "+faststart", f"{BASE}/Omurice_AmeNoDaidokoro_sons.mp4"], check=True)
print("ok", f"{BASE}/Omurice_AmeNoDaidokoro_sons.mp4")
