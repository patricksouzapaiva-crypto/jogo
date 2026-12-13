"""Sons de cozinha do omurice, v2 (sem música): o vídeo vai para o Instagram/TikTok com a música do app por cima,
mas os sons da cozinha fazem parte da cena (pedido do usuário).

v2: a v1 usava amostras soltas do pacote Sonniss e ficou ruim. Agora a base são gravações de cozinha do Mixkit
(uso comercial liberado, sem atribuição), baixadas para /tmp/claude-0/outros/anime-omurice/mixkit/ (fora do git):
  120 faca cortando legumes · 125 fritura · 1819 talher mexendo em louça
  3143 tigela na mesa · 1809 frigideira de ferro pousando · 2933 líquido sendo despejado · 1843 louça
O chiado da frigideira é UMA camada contínua com volume automatizado (sobe e desce com a cena), em vez de
pedaços colados: assim não há emendas. Cada evento entra e sai com fade curto: nenhum estalo, nenhum som de falha.

Uso: python3 sons_cozinha.py  → cozinha.wav e Omurice_AmeNoDaidokoro_sons.mp4 (vídeo com marca + só sons de cozinha)
"""
import subprocess

import numpy as np
import soundfile as sf

BASE = "/tmp/claude-0/outros/anime-omurice"
MK = f"{BASE}/mixkit"
SFX = f"{BASE}/sfx"
SR = 48000
DUR = 31.5
rng = np.random.default_rng(11)


def carrega(caminho, filtro=None):
    cmd = ["ffmpeg", "-v", "error", "-i", caminho]
    if filtro:
        cmd += ["-af", filtro]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    a = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(a, np.float32).reshape(-1, 2).astype(np.float64)


def rms90(x):
    q = x.mean(1)
    n = max(1024, len(q) // 1024 * 1024)
    q = np.pad(q, (0, max(0, n - len(q))))[:n]
    r = np.sqrt((q.reshape(-1, 1024) ** 2).mean(1))
    return np.percentile(r, 90) + 1e-9


S = {
    "faca": carrega(f"{MK}/120.mp3"),
    "frigideira": carrega(f"{SFX}/chiado.flac", "highpass=f=350"),  # chiado com estalinhos, sem grave (o 119 do Mixkit
                                                     # tinha 74% da energia abaixo de 400 Hz: soava como aspirador)
    "ovo_cai": carrega(f"{SFX}/fritura.flac", "highpass=f=250"),
    "fritura": carrega(f"{MK}/125.mp3"),
    "mexer": carrega(f"{MK}/1819.mp3"),              # talher batendo em louça: os ovos sendo batidos
    "tigela": carrega(f"{MK}/3143.mp3", "lowpass=f=5000"),
    "panela_pousa": carrega(f"{MK}/1809.mp3"),
    "despejar": carrega(f"{MK}/2933.mp3", "asetrate=48000*0.8,aresample=48000,lowpass=f=4500"),  # mais grosso, como molho
    "louca": carrega(f"{MK}/1843.mp3", "lowpass=f=6000"),
    "ambiente": carrega(f"{SFX}/cozinhando.flac", "lowpass=f=3000"),
}
for n in S:                                         # nivela pelo volume da parte ativa (-20 dB): ganhos comparáveis
    S[n] *= 10 ** (-20 / 20) / rms90(S[n])

# ambiente de cozinha bem baixo o tempo todo (laço com cruzamento de 1 s, para não acabar no meio)
c, cf = S["ambiente"][SR:], SR
amb = c.copy()
while len(amb) < (DUR + 2) * SR:
    r = np.linspace(0, 1, cf)[:, None]
    amb = np.concatenate([amb[:-cf], amb[-cf:] * (1 - r) + c[:cf] * r, c[cf:]])
S["ambiente"] = amb

y = np.zeros((int(DUR * SR), 2))


def poe(nome, t, ini, fim, db, f_in=0.008, f_out=0.04, env=None):
    x = S[nome][int(ini * SR):int(fim * SR)].copy()
    n_in, n_out = max(1, int(f_in * SR)), max(1, int(f_out * SR))
    x[:n_in] *= np.linspace(0, 1, n_in)[:, None]
    x[-n_out:] *= np.linspace(1, 0, n_out)[:, None]
    if env is not None:                              # env: lista de (tempo no vídeo, dB), interpolada
        tt = t + np.arange(len(x)) / SR
        ts, ds = zip(*env)
        x *= 10 ** (np.interp(tt, ts, ds) / 20)[:, None]
    a = int(t * SR)
    b = min(len(y), a + len(x))
    y[a:b] += x[:b - a] * 10 ** (db / 20)


# fundo: cozinha baixinha
poe("ambiente", 0, 0, DUR, -28, f_in=0.8, f_out=2.0)

# 01 cebola (0–1.88): faca na tábua no ritmo da lâmina (golpes reais da gravação, um a cada ~0.4 s)
golpes = [0.39, 0.93, 1.39, 1.79, 2.35, 3.02]       # inícios dos golpes na gravação 120
for t, g in zip((0.30, 0.70, 1.08, 1.46), golpes):
    poe("faca", t, g - 0.02, g + 0.22, -4 + rng.normal(0, 1.0), f_in=0.004, f_out=0.06)

# 02–03 frigideira (1.88–8.0): uma camada contínua de chiado com o volume acompanhando a cena
poe("frigideira", 1.88, 0.5, 8.0, 0, f_in=0.05, f_out=0.6, env=[
    (1.88, -9), (3.70, -8),       # 02 frango na manteiga
    (3.75, -6), (5.20, -5),       # 04 arroz saltando: fogo alto
    (5.62, -14), (7.30, -15),     # 03 ketchup: chiado ao fundo
    (7.50, -40)])
poe("fritura", 1.90, 0.25, 2.2, -10, f_in=0.02, f_out=0.3)        # o frango encosta na manteiga
poe("fritura", 5.20, 0.70, 2.1, -9, f_in=0.02, f_out=0.3)         # o arroz volta para a frigideira
poe("panela_pousa", 5.22, 0.15, 0.85, -16, f_in=0.005, f_out=0.1)  # a frigideira bate leve no fogão

# 05 tigela saindo do arroz (7.5–9.38): louça tocando a mesa, discreto
poe("tigela", 7.62, 0.22, 0.60, -14, f_in=0.004, f_out=0.08)

# 06 ovo (9.38–10.94): casca abrindo (ataque do 119) e a gema caindo na tigela
poe("louca", 9.45, 0.10, 0.22, -26, f_in=0.003, f_out=0.05)
poe("louca", 10.20, 0.10, 0.30, -22, f_in=0.003, f_out=0.06)

# 07 ovos batidos (10.94–12.5): talher em louça, gravação real em vez de toques picotados
poe("mexer", 10.98, 2.0, 3.55, -8, f_in=0.08, f_out=0.25)

# 08–10 frigideira dos ovos (12.5–18.8): o ovo cai na manteiga (estalo de fritura) e o chiado continua
poe("ovo_cai", 12.50, 0.0, 1.8, -7, f_in=0.01, f_out=0.4)
poe("frigideira", 12.50, 8.0, 14.6, 0, f_in=0.15, f_out=0.8, env=[
    (12.50, -6), (13.40, -6),     # 08 cai e chia forte
    (14.38, -11), (16.80, -12),   # 09 omelete enrolando: fogo baixo
    (16.88, -16), (18.70, -26)])  # 10 sai da frigideira
poe("panela_pousa", 15.05, 0.15, 0.85, -20, f_in=0.005, f_out=0.1)  # sacudidela no cabo ao enrolar
poe("louca", 18.55, 0.10, 0.45, -18, f_in=0.004, f_out=0.08)          # o omelete assenta no prato
poe("panela_pousa", 20.10, 0.15, 0.85, -19, f_in=0.005, f_out=0.12)  # frigideira pousada ao fundo

# 11 o corte (20.62–22.5): lâmina macia no omelete, bem baixo
poe("faca", 20.95, 0.57, 0.80, -20, f_in=0.03, f_out=0.12)

# 12 molho (22.5–26.25): despejar grosso e lento
poe("despejar", 22.75, 0.0, 1.9, -17, f_in=0.12, f_out=0.5)

# 13 colherada (26.25–fim): só a louça leve no começo; o resto fica com o ambiente
poe("louca", 26.40, 0.10, 0.45, -22, f_in=0.004, f_out=0.08)

# acabamento: fade no fim, sem graves embolados, volume moderado (a música do app entra por cima)
f_out = int(2.0 * SR)
y[-f_out:] *= np.linspace(1, 0, f_out)[:, None]
y = y / (np.abs(y).max() + 1e-9) * 0.8
sf.write(f"{BASE}/_cozinha_bruto.wav", y, SR, subtype="PCM_24")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/_cozinha_bruto.wav", "-af",
                "highpass=f=80,loudnorm=I=-20:TP=-2:LRA=15", "-ar", "48000", f"{BASE}/cozinha.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/Omurice_AmeNoDaidokoro.mp4", "-i", f"{BASE}/cozinha.wav",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-movflags", "+faststart", f"{BASE}/Omurice_AmeNoDaidokoro_sons.mp4"], check=True)
print("ok", f"{BASE}/Omurice_AmeNoDaidokoro_sons.mp4")
