"""Short 2 de preparação do PRA-013 longo — "ESSE VÍDEO É REAL" (GIMBAL), 30 s, 1080×1920. (03/12)
Ideia: usar um vídeo OFICIAL e verdadeiro (GIMBAL, Marinha dos EUA, 2015; liberado pelo Pentágono em 2020; obra do
governo americano = domínio público) e relê-lo dentro da ficção: "eles liberaram de propósito"; o objeto é um dos
CONTADORES (arquivo PRA-021) e está contando. A voz conta de 1 a 3, a fita pula, e de 10 a 12. "A contagem já começou."
O áudio original (pilotos reais) NÃO é usado. Cartela final: "Ficção. Imagens: Marinha dos EUA (domínio público)."
Voz: Gemini "Algenib" (a voz da Custódia, escolhida pelo usuário em 03/12), gravação leve, sem mexer no tom.
Mídia fora do git: /tmp/claude-0/pra-longo/ (marinha/M1_gimbal.mp4, contagem.wav).
Uso: python3 montar.py → /tmp/claude-0/pra-longo/PRA-014_Gimbal_short.mp4"""
import subprocess
import cv2
import numpy as np
import soundfile as sf
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

P = Path("/tmp/claude-0/pra-longo"); SRC = P / "marinha/M1_gimbal.mp4"
W, H, FPS, DUR, SR = 1080, 1920, 30, 30.0, 48000
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
F = lambda peso, t: ImageFont.truetype(MONO + peso + ".ttf", t)
BR, VERM, VERDE = (238, 236, 228), (226, 32, 32), (120, 255, 170)
rng = np.random.default_rng(14)

T_GANCHO, T_LIBER, T_LUZ, T_ANAL, T_PULO, T_FIM_CONT, T_JA, T_CARD = 0.0, 2.6, 6.6, 10.4, 15.5, 20.4, 20.4, 24.2
CA = (0.0, 4.55)            # "Um. Dois. Três." no contagem.wav (Algenib)
CB = (14.75, 19.33)         # "Dez. Onze. Doze."
INI_A, INI_B = 10.8, 15.7
NUM_A = [(0.0, "UM"), (1.476, "DOIS"), (3.343, "TRÊS")]
NUM_B = [(14.97, "DEZ"), (16.61, "ONZE"), (18.307, "DOZE")]
T_DOZE = INI_B + (NUM_B[2][0] - CB[0])


def ler(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def filtro(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X, len(x)).astype(np.float32)


def db(v): return 10 ** (v / 20)


def radio(v):
    """gravação de arquivo, leve: tira o grave e o agudo extremos e satura de leve (sem mexer no tom)"""
    v = filtro(v, 180, 5500); v = np.tanh(v / np.abs(v).max() * 1.4) / np.tanh(1.4)
    return v / np.abs(v).max()


# ------------------------------------------------------------------ áudio
N = int(DUR * SR); mix = np.zeros(N, np.float32)
def put(x, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(x))
    if j > i: mix[i:j] += x[:j - i] * g
def ruido(d, lo, hi): return filtro(rng.standard_normal(int(d * SR)).astype(np.float32), lo, hi)
def boom(t, g=-4):
    n = int(2.2 * SR); tt = np.arange(n) / SR; fr = 34 + 46 * np.exp(-tt * 3)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 1.6) + ruido(2.2, 30, 400) / 3 * np.exp(-tt * 9)
    put(s / np.abs(s).max(), t, db(g))
def estatica(t, d=0.3, g=-10):
    s = ruido(d, 500, 9000); s *= np.exp(-np.arange(len(s)) / (d * SR / 2.5)); put(s / np.abs(s).max(), t, db(g))
def clique(t, g=-6, d=0.012):
    n = int(d * SR); c = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / (0.002 * SR))
    c = filtro(np.pad(c, (0, 2000)), 900, 9000); put(c / np.abs(c).max(), t, db(g))
def tecla(t): clique(t, g=-24 + rng.uniform(-3, 2), d=0.006)

tt = np.arange(N) / SR
dr = np.sin(2 * np.pi * 41.2 * tt) + 0.7 * np.sin(2 * np.pi * 41.9 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt)
dr += filtro(rng.standard_normal(N).astype(np.float32), 60, 260) * 2.2
env = np.interp(tt, [0, 10, 10.4, 20, 20.4, 24, 30], [.55, .6, .8, 1.0, .5, .9, .8])
mix += (dr / np.abs(dr).max() * env * db(-24)).astype(np.float32)
# o zumbido do sensor infravermelho por baixo do vídeo
t0 = np.arange(int(T_ANAL * SR)) / SR
put((np.sin(2 * np.pi * 400 * t0) * 0.3 + filtro(rng.standard_normal(len(t0)).astype(np.float32), 2000, 6000)) * 0.4, 0, db(-34))

boom(0.0, -3); estatica(0.0, 0.35, -9)
for tc in (T_LIBER, T_LUZ): estatica(tc - 0.04, 0.15, -14); clique(tc, -10)
boom(T_ANAL, -6); estatica(T_ANAL, 0.3, -8)
cont = ler(P / "contagem.wav"); a = radio(cont[int(CA[0] * SR):int(CA[1] * SR)]); b = radio(cont[int(CB[0] * SR):int(CB[1] * SR)])
put(a, INI_A, db(-5)); put(b, INI_B, db(-5))
# chiado de rádio por baixo da contagem; a fita pula entre o 3 e o 10
d = T_FIM_CONT - INI_A + 0.2; ch = ruido(d, 400, 5000); ch /= np.abs(ch).max(); put(ch, INI_A - 0.1, db(-24))
estatica(T_PULO - 0.05, 0.3, -6); clique(T_PULO, -4); clique(T_PULO + 0.09, -8)
boom(T_DOZE + 0.45, -1); clique(T_DOZE + 0.45, -2)                     # o corte seco depois do "doze"
dz = T_CARD - (T_DOZE + 0.6); t0 = np.arange(int(dz * SR)) / SR
put((np.sin(2 * np.pi * 6900 * t0) * np.interp(t0, [0, .8, dz - .5, dz], [0, 1, 1, 0])).astype(np.float32), T_DOZE + 0.6, db(-38))
estatica(T_CARD, 0.45, -6); boom(T_CARD, -6)

TXT = {"liber": ("ELES LIBERARAM", "DE PROPÓSITO."), "luz": ("PRA VOCÊ ACHAR", "QUE É SÓ", "UMA LUZ."),
       "ja": ("A CONTAGEM", "JÁ COMEÇOU.")}
INI_TXT = {"liber": T_LIBER + 0.2, "luz": T_LUZ + 0.2, "ja": T_JA + 1.0}
VEL = 22.0
def digitado(linhas, t0, t):
    total = int(max(0, t - t0) * VEL); out = []
    for l in linhas: out.append(l[:max(0, total)]); total -= len(l)
    return out
for k, ini in INI_TXT.items():
    n = 0
    for l in TXT[k]:
        for c in l:
            if c != " ": tecla(ini + n / VEL)
            n += 1
sf.write(str(P / "audio_pra014.wav"), (mix / np.abs(mix).max() * 0.95).astype(np.float32), SR)

# ------------------------------------------------------------------ vídeo de origem (GIMBAL)
cap = cv2.VideoCapture(str(SRC)); QS = []
while True:
    ok, f = cap.read()
    if not ok: break
    QS.append(cv2.cvtColor(f[26:454, 104:532], cv2.COLOR_BGR2GRAY))       # o quadro do infravermelho, sem a borda
NQ = len(QS)


def gimbal(ts, lado=1080, zoom=1.0):
    q = QS[min(NQ - 1, int(ts * 29.97))].astype(np.float32)
    if zoom > 1:
        h, w = q.shape; c = int(h / zoom); y0 = (h - c) // 2; x0 = (w - c) // 2; q = q[y0:y0 + c, x0:x0 + c]
    q = cv2.resize(q, (lado, lado), interpolation=cv2.INTER_CUBIC)
    return np.dstack([q, q, q])


GRAO = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
LINHAS = (1 - 0.10 * ((np.arange(H) % 4) < 2)).astype(np.float32)[:, None, None]
yy, xx = np.mgrid[0:H, 0:W]
VIN = (1 - 0.55 * np.clip(((xx - W / 2) / W) ** 2 * 2.2 + ((yy - H / 2) / H) ** 2 * 1.6, 0, 1)).astype(np.float32)[..., None]


def efeitos(img, k, falha=0.0, grao=9.0):
    g = cv2.resize(GRAO[k % 6], (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    img = img * LINHAS * VIN + g * grao
    if falha > 0:
        for _ in range(int(3 + 6 * falha)):
            y = rng.integers(0, H - 60); h = rng.integers(8, 60); dx = int(rng.integers(-60, 60) * falha)
            img[y:y + h] = np.roll(img[y:y + h], dx, axis=1)
        img[..., 0] = np.roll(img[..., 0], int(10 * falha), axis=1); img[..., 2] = np.roll(img[..., 2], -int(10 * falha), axis=1)
    return img


def centro(d, txt, f, y, cor, sombra=True):
    w = d.textlength(txt, font=f); x = (W - w) / 2
    if sombra: d.text((x, y), txt, font=f, fill=(0, 0, 0, 255), stroke_width=8, stroke_fill=(0, 0, 0, 255))
    d.text((x, y), txt, font=f, fill=cor + (255,))


def numero(t):
    for ini, lst, base in ((INI_A, NUM_A, CA[0]), (INI_B, NUM_B, CB[0])):
        for k, (s, palavra) in enumerate(lst):
            ts = ini + s - base; te = ini + (lst[k + 1][0] - base if k + 1 < len(lst) else (CA[1] if lst is NUM_A else CB[1]) - base)
            if ts <= t < min(te, ts + 1.3): return palavra
    return ""


def camada(t):
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    if t < T_LIBER:
        centro(d, "ESSE VÍDEO", F("ExtraBold", 96), 190, BR); centro(d, "É REAL.", F("ExtraBold", 120), 305, VERM)
        centro(d, "MARINHA DOS EUA · 2015", F("Bold", 46), 1630, BR)
        centro(d, "liberado pelo Pentágono em 2020", F("Medium", 38), 1700, (200, 200, 200))
    elif t < T_LUZ:
        for i, l in enumerate(digitado(TXT["liber"], INI_TXT["liber"], t)): centro(d, l, F("ExtraBold", 92), 220 + i * 112, BR if i == 0 else VERM)
    elif t < T_ANAL:
        for i, l in enumerate(digitado(TXT["luz"], INI_TXT["luz"], t)): centro(d, l, F("ExtraBold", 92), 120 + i * 112, BR)
    elif t < T_FIM_CONT:
        centro(d, "ARQUIVO PRA-021", F("Bold", 50), 150, VERDE, False)
        centro(d, "OS CONTADORES", F("ExtraBold", 72), 215, VERM)
        frase = "ELE NÃO ESTÁ VOANDO." if t < 13.4 else ("ESTÁ CONTANDO." if t < T_PULO else "")
        if frase: centro(d, frase, F("ExtraBold", 70), 1560, BR)
        n = numero(t)
        if n: centro(d, n, F("ExtraBold", 150), 1660 if not frase else 1650 + 0 * 0, VERM)
        # cantos vermelhos em volta do objeto
        L, c, s = 70, VERM + (230,), 250; x0, y0, x1, y1 = W / 2 - s, H / 2 - s, W / 2 + s, H / 2 + s
        for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            d.line([(x, y), (x + L * sx, y)], fill=c, width=7); d.line([(x, y), (x, y + L * sy)], fill=c, width=7)
    elif t < T_CARD:
        for i, l in enumerate(digitado(TXT["ja"], INI_TXT["ja"], t)): centro(d, l, F("ExtraBold", 104), 820 + i * 128, BR if i == 0 else VERM)
    else:
        centro(d, "QUEM SABE,", F("ExtraBold", 110), 560, BR); centro(d, "PESA.", F("ExtraBold", 150), 690, VERM)
        if t >= T_CARD + 0.9:
            centro(d, "PRA-013 · O APAGÃO", F("Bold", 58), 960, BR)
            centro(d, "ARQUIVO COMPLETO EM BREVE", F("ExtraBold", 54), 1050, VERM)
        if t >= T_CARD + 1.5: centro(d, "ARQUIVOS DA CUSTÓDIA", F("Medium", 40), 1190, (190, 190, 190), False)
        centro(d, "Ficção. Imagens: Marinha dos EUA (domínio público).", F("Medium", 28), 1800, (150, 150, 150), False)
    return cam


def quadro(k):
    t = k / FPS; img = np.zeros((H, W, 3), np.float32) + 8; falha = 0.0
    if t < T_ANAL:
        g = gimbal(3.0 + t); img[500:1580] = g
        falha = max(0, 1 - t / 0.25) + (0.7 if min(abs(t - T_LIBER), abs(t - T_LUZ)) < 0.08 else 0)
    elif t < T_FIM_CONT:
        u = t - T_ANAL; zoom = 3.2 + 0.08 * u                               # câmera lenta, cada vez mais perto
        g = gimbal(14.0 + u * 0.45, 1500, zoom); img[210:1710] = g[:, 210:1290]
        falha = max(0, 1 - u / 0.3) + (1.2 if abs(t - T_PULO) < 0.15 else 0)
    elif t < T_CARD:
        falha = 1.0 if t < T_JA + 0.1 else 0
    else:
        falha = max(0, 1 - (t - T_CARD) / 0.35)
    img = efeitos(img, k, falha)
    cam = np.asarray(camada(t)).astype(np.float32); a = cam[..., 3:] / 255
    img = img * (1 - a) + cam[..., :3] * a
    return np.clip(img, 0, 255).astype(np.uint8)


saida = P / "PRA-014_Gimbal_short.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", str(P / "audio_pra014.wav"), "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                       "-pix_fmt", "yuv420p", "-af", "acompressor=threshold=-22dB:ratio=4:attack=5:release=120:makeup=6dB,loudnorm=I=-15:TP=-1.5:LRA=9",
                       "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(saida)],
                      stdin=subprocess.PIPE)
for k in range(int(DUR * FPS)): ff.stdin.write(quadro(k).tobytes())
ff.stdin.close(); ff.wait(); print("ok", saida, f"doze em {T_DOZE:.2f}s")
