"""Sons de cozinha do omurice, v3: estilo ASMR (sem música; a música do app entra por cima).

Histórico: v1 (amostras Sonniss) e v2 (Mixkit) soaram estranhas; a v2 ainda tinha um chiado com ronco grave
(aspirador) e um ambiente de fundo. Na referência que o usuário mandou, os sons são próximos, secos, nítidos
e contínuos: cada cena tem o seu som, sem buracos de silêncio e sem ruído de fundo.

v3: gravações reais do FSD50K, só as de licença CC0 (domínio público), achadas pelas descrições do conjunto
Atotti/fsd50k-cc0-Qwen3-Omni-captioned no Hugging Face, em /tmp/claude-0/outros/anime-omurice/fsd/ (fora do git).
Mais dois sons do Mixkit (uso comercial liberado). Sem leito de ambiente. Cada evento entra e sai com fade.

  326848 faca de chef na tábua · 360797 fritura seca com estalos · 341937 explosão de fritura em óleo quente
  233168 molho grosso espremido de bisnaga · 29779 colher em tigela de cerâmica · 187331 estalo seco (casca)
  377329 gota caindo em tigela · 362443 batedor de metal em tigela · 108678 líquido grosso despejado
  274480 espátula batendo na frigideira · 144198 líquido viscoso despejado
  Mixkit 120 (corpo de madeira da tábua) · Mixkit 1809 (frigideira de ferro pousando)

Uso: python3 sons_cozinha.py  → cozinha.wav e Omurice_AmeNoDaidokoro_sons.mp4 (vídeo com marca + só sons de cozinha)
"""
import subprocess

import numpy as np
import soundfile as sf

BASE = "/tmp/claude-0/outros/anime-omurice"
FSD = f"{BASE}/fsd"
MK = f"{BASE}/mixkit"
SR = 48000
DUR = 31.5
rng = np.random.default_rng(5)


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
    return np.percentile(np.sqrt((q.reshape(-1, 1024) ** 2).mean(1)), 90) + 1e-9


HP = "highpass=f=150"                             # nada de grave embolado (era o "aspirador")
S = {
    "faca": carrega(f"{FSD}/326848.wav", HP),
    "tabua": carrega(f"{MK}/120.mp3", "highpass=f=120,lowpass=f=6000"),
    "fritura": carrega(f"{FSD}/360797.wav", "highpass=f=400"),
    "estouro": carrega(f"{FSD}/341937.wav", "highpass=f=400"),
    "bisnaga": carrega(f"{FSD}/233168.wav", HP),
    "colher": carrega(f"{FSD}/29779.wav", "highpass=f=200,lowpass=f=7000"),
    "casca": carrega(f"{FSD}/187331.wav", "highpass=f=300,lowpass=f=6000"),
    "gota": carrega(f"{FSD}/377329.wav", HP),
    "batedor": carrega(f"{FSD}/362443.wav", HP),
    "ovo_despeja": carrega(f"{FSD}/108678.wav", HP),
    "espatula": carrega(f"{FSD}/274480.wav", "highpass=f=250"),
    "molho": carrega(f"{FSD}/144198.wav", "highpass=f=120,lowpass=f=6000"),
    "panela": carrega(f"{MK}/1809.mp3", HP),
}
for n in S:                                        # nivela pela parte ativa (-20 dB): ganhos comparáveis
    S[n] *= 10 ** (-20 / 20) / rms90(S[n])

# fritura bem baixa ao fundo (a frigideira continua no fogo atrás da cena): evita silêncio morto entre os sons
c, cf = S["fritura"][int(0.5 * SR):], int(0.8 * SR)
fundo = c.copy()
while len(fundo) < (DUR + 1) * SR:
    r = np.linspace(0, 1, cf)[:, None]
    fundo = np.concatenate([fundo[:-cf], fundo[-cf:] * (1 - r) + c[:cf] * r, c[cf:]])
S["fundo"] = fundo

y = np.zeros((int(DUR * SR), 2))


def poe(nome, t, ini, fim, db, f_in=0.006, f_out=0.05, env=None):
    x = S[nome][int(ini * SR):int(fim * SR)].copy()
    n_in, n_out = max(1, int(f_in * SR)), max(1, int(f_out * SR))
    x[:n_in] *= np.linspace(0, 1, n_in)[:, None]
    x[-n_out:] *= np.linspace(1, 0, n_out)[:, None]
    if env is not None:                            # env: (tempo no vídeo, dB), interpolado
        tt = t + np.arange(len(x)) / SR
        ts, ds = zip(*env)
        x *= 10 ** (np.interp(tt, ts, ds) / 20)[:, None]
    a = int(t * SR)
    b = min(len(y), a + len(x))
    y[a:b] += x[:b - a] * 10 ** (db / 20)


# 01 cebola (0–1.88): faca de chef na tábua, um golpe a cada descida da lâmina
for t, g in zip((0.30, 0.70, 1.08, 1.46), (0.39, 0.93, 1.39, 1.79)):
    j = rng.normal(0, 0.8)
    poe("faca", t, 0.42, 0.80, -2 + j, f_in=0.003, f_out=0.08)
    poe("tabua", t, g - 0.01, g + 0.20, -9 + j, f_in=0.003, f_out=0.06)

# 02/04/03 frigideira (1.88–8): fritura seca contínua, volume acompanhando a cena
poe("fritura", 1.88, 0.05, 7.2, 0, f_in=0.03, f_out=0.6, env=[
    (1.88, -5), (3.70, -6),       # 02 frango na manteiga
    (3.75, -3), (5.60, -3),       # 04 arroz saltando, fogo alto
    (5.62, -12), (7.40, -15),     # 03 ketchup: fritura ao fundo
    (8.00, -40)])
poe("estouro", 1.90, 0.0, 1.0, -6, f_in=0.004, f_out=0.4)    # o frango encosta na manteiga
poe("estouro", 5.18, 2.58, 3.80, -3, f_in=0.004, f_out=0.4)  # o arroz cai de volta na frigideira
poe("panela", 5.20, 0.15, 0.85, -12, f_in=0.004, f_out=0.1)
poe("bisnaga", 5.75, 0.0, 1.35, -3, f_in=0.004, f_out=0.12)  # ketchup espremido no arroz

poe("fundo", 7.3, 0.0, DUR - 7.3, -33, f_in=0.8, f_out=1.5)

# 05 tigela saindo do arroz (7.5–9.38)
poe("colher", 7.62, 0.0, 0.45, -14, f_in=0.003, f_out=0.12)

# 06 ovo (9.38–10.94): casca abrindo e a gema caindo na tigela
poe("casca", 9.45, 0.04, 0.40, -8, f_in=0.003, f_out=0.08)
poe("gota", 10.15, 0.90, 1.55, -6, f_in=0.003, f_out=0.15)

# 07 ovos batidos (10.94–12.5): batedor de metal na tigela
poe("batedor", 10.96, 0.50, 2.10, -2, f_in=0.02, f_out=0.2)

# 08–10 ovos na frigideira (12.5–18.8): cai no óleo quente e chia, depois baixa enquanto enrola
poe("ovo_despeja", 12.40, 0.10, 1.10, -8, f_in=0.01, f_out=0.2)
poe("estouro", 12.55, 0.0, 6.4, 0, f_in=0.004, f_out=0.8, env=[
    (12.55, -2), (14.30, -6),     # 08
    (14.38, -11), (16.80, -13),   # 09 omelete enrolando
    (16.88, -15), (18.80, -30)])  # 10 sai da frigideira
poe("espatula", 15.00, 0.45, 0.90, -10, f_in=0.003, f_out=0.1)  # espátula no cabo ao enrolar

# 10 omelete sobre o arroz (16.88–20.62): desliza e assenta; a frigideira é pousada ao fundo
poe("bisnaga", 18.45, 2.05, 2.60, -12, f_in=0.01, f_out=0.12)
poe("panela", 20.10, 0.15, 0.85, -16, f_in=0.004, f_out=0.12)

# 11 o corte (20.62–22.5): a faca afunda no omelete macio
poe("bisnaga", 20.95, 0.70, 1.30, -10, f_in=0.02, f_out=0.15)

# 12 molho (22.5–26.25): líquido grosso despejado devagar
poe("molho", 22.70, 0.60, 4.00, -8, f_in=0.08, f_out=0.6)

# 13 colherada (26.25–fim): colher na louça e o molho pingando da colher
poe("colher", 26.35, 0.0, 0.45, -12, f_in=0.003, f_out=0.12)
poe("gota", 27.80, 3.00, 3.60, -14, f_in=0.003, f_out=0.15)
poe("gota", 28.70, 5.15, 5.80, -16, f_in=0.003, f_out=0.15)
poe("gota", 29.60, 7.30, 7.90, -19, f_in=0.003, f_out=0.15)

# acabamento: fade no fim, volume presente (ASMR), sem graves
f_out = int(2.0 * SR)
y[-f_out:] *= np.linspace(1, 0, f_out)[:, None]
y = y / (np.abs(y).max() + 1e-9) * 0.8
sf.write(f"{BASE}/_cozinha_bruto.wav", y, SR, subtype="PCM_24")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/_cozinha_bruto.wav", "-af",
                "highpass=f=100,acompressor=threshold=-24dB:ratio=2.5:attack=5:release=120,"
                "loudnorm=I=-18:TP=-1.5:LRA=11", "-ar", "48000", f"{BASE}/cozinha.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/Omurice_AmeNoDaidokoro.mp4", "-i", f"{BASE}/cozinha.wav",
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-movflags", "+faststart", f"{BASE}/Omurice_AmeNoDaidokoro_sons.mp4"], check=True)
print("ok", f"{BASE}/Omurice_AmeNoDaidokoro_sons.mp4")
