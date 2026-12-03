"""PRA-013 | O Apagão — Short de teste v2 (03/12), 30 s, 1080×1920.
v1 → v2 (usuário: "não dá pra ver nada, quero que seja atrativo e dê vontade de ver o vídeo inteiro"):
- a FOTO abre o Short (0 s), não só aos 21 s: o gancho é a imagem + "ESSA FOTO FOI TIRADA DEPOIS DO APAGÃO."
  A foto original é escuríssima (máx. 27/255): os níveis são esticados para as estrelas e o buraco aparecerem no celular.
- texto GRANDE e centralizado, digitado (máquina de escrever, com o som de cada tecla), em vez de cartela pequena.
- sempre tem algo se mexendo: REC piscando e timecode, osciloscópio desenhando a voz do operador, grão, linhas de
  varredura, falhas de sinal nos cortes.
- a revelação: a foto de novo, aproximando devagar do buraco, e as estrelas em volta APAGANDO uma a uma (o buraco
  cresce) + 3ª fala do operador: "Tem um pedaço do céu faltando."
- som: drone grave contínuo (nunca vazio), pancada sub nos cortes grandes, zumbido elétrico + clique do apagão,
  chiado de rádio, botão, zumbido agudo no ouvido na revelação, rajada de estática no título.
- fim: "ARQUIVO COMPLETO EM BREVE" (o chamado para o vídeo longo).
Voz do operador: Speko/Azure "Caio" pt-BR (v1.wav, v2.wav, v3.wav), passada por rádio (sem mexer no tom).
Imagens: pacote do usuário em /tmp/claude-0/pra013/zip (fora do git).
Uso: python3 montar.py → /tmp/claude-0/pra013/PRA-013_O_Apagao_v2.mp4"""
import subprocess
import cv2
import numpy as np
import soundfile as sf
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

P = Path("/tmp/claude-0/pra013"); FOTO = P / "zip/PRA-013/assets/11_Foto_original_4x3.png"
W, H, FPS, DUR, SR = 1080, 1920, 30, 30.0, 48000
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
F = lambda peso, t: ImageFont.truetype(MONO + peso + ".ttf", t)
BR, VERM, VERDE = (238, 236, 228), (226, 32, 32), (120, 255, 170)
rng = np.random.default_rng(13)

# ------------------------------------------------------------------ tempos
T_FOTO1 = (0.0, 2.4)          # gancho: a foto + "ESSA FOTO FOI TIRADA DEPOIS DO APAGÃO."
T_ENERGIA = (2.4, 5.4)        # "A ESTAÇÃO PERDEU ENERGIA." (o apagão aos 4,8 s)
APAGA = 4.8
T_REC = (5.4, 8.6)            # "O RECEPTOR CONTINUOU GRAVANDO."
T_AUDIO = (8.6, 20.0)         # áudio recuperado: osciloscópio + falas 1 e 2
BOTAO, T1 = 8.8, 9.6
T_REVELA = (20.0, 26.5)       # a foto, as estrelas apagando, fala 3
T3 = 21.6
T_TITULO = (26.5, 30.0)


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
    v = filtro(v, 320, 2900); v = np.repeat(v[::6], 6)[:len(v)]
    v = np.tanh(v / np.abs(v).max() * 2.2) / np.tanh(2.2); v = filtro(v, 300, 3200)
    return v / np.abs(v).max()


def limites(v, lim=0.04):
    a = np.abs(v) > lim * np.abs(v).max(); return np.argmax(a), len(v) - np.argmax(a[::-1])


# ------------------------------------------------------------------ áudio
N = int(DUR * SR); mix = np.zeros(N, np.float32); voz = np.zeros(N, np.float32)
def put(x, t, g=1.0, alvo=None):
    alvo = mix if alvo is None else alvo
    i = int(t * SR); j = min(N, i + len(x));
    if j > i: alvo[i:j] += x[:j - i] * g

def ruido(d, lo, hi): return filtro(rng.standard_normal(int(d * SR)).astype(np.float32), lo, hi)

def boom(t, g=-4):
    n = int(2.2 * SR); tt = np.arange(n) / SR; fr = 34 + 46 * np.exp(-tt * 3)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt * 1.6)
    s += ruido(2.2, 30, 400) / 3 * np.exp(-tt * 9)
    put(s / np.abs(s).max(), t, db(g))

def estatica(t, d=0.3, g=-10):
    s = ruido(d, 500, 9000); s *= np.exp(-np.arange(len(s)) / (d * SR / 2.5)); put(s / np.abs(s).max(), t, db(g))

def clique(t, g=-6, d=0.012):
    n = int(d * SR); c = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / (0.002 * SR))
    c = filtro(np.pad(c, (0, 2000)), 900, 9000); put(c / np.abs(c).max(), t, db(g))

def tecla(t): clique(t, g=-24 + rng.uniform(-3, 2), d=0.006)

# drone grave contínuo (nunca silêncio), sobe na pausa e na revelação
tt = np.arange(N) / SR
dr = (np.sin(2 * np.pi * 41.2 * tt) + 0.7 * np.sin(2 * np.pi * 41.9 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt))
dr += filtro(rng.standard_normal(N).astype(np.float32), 60, 260) * 2.2
env = np.interp(tt, [0, 2.4, 5, 14, 19.5, 20, 26, 26.5, 30], [.55, .45, .5, .6, 1.0, .9, 1.0, .7, .8])
mix += (dr / np.abs(dr).max() * env * db(-24)).astype(np.float32)

boom(0.0, -3); estatica(0.0, 0.35, -9)                                  # abre com pancada na foto
estatica(T_FOTO1[1] - 0.05, 0.18, -12); clique(T_FOTO1[1], -8)
# zumbido elétrico até o apagão; clique seco corta
d = APAGA - T_ENERGIA[0]; t0 = np.arange(int(d * SR)) / SR
hum = sum(np.sin(2 * np.pi * 60 * k * t0) / k ** 1.2 for k in range(1, 10)) + 0.2 * rng.standard_normal(len(t0))
put((hum / np.abs(hum).max() * np.minimum(1, t0 / 0.05)).astype(np.float32), T_ENERGIA[0], db(-20))
clique(APAGA, -2); boom(APAGA, -10)
# chiado de rádio: entra antes do "receptor" sumir, abre no botão, corta no fim da fala 2
v1, v2, v3 = radio(ler("v1.wav")), radio(ler("v2.wav")), radio(ler("v3.wav"))
a2, b2 = limites(v2); T2 = 18.6; FIM2 = T2 + (b2 - a2) / SR
n = int((FIM2 - 7.6) * SR); ch = filtro(rng.standard_normal(n).astype(np.float32), 400, 5000)
ch += (rng.random(n) < 0.0012).astype(np.float32) * rng.standard_normal(n).astype(np.float32) * 6
ch = filtro(ch, 300, 6500); ch /= np.abs(ch).max(); t1 = 7.6 + np.arange(n) / SR
ch *= np.interp(t1, [7.6, 8.4, BOTAO, BOTAO + 0.05, 13, 18, FIM2], [0, db(-26), db(-26), db(-19), db(-19), db(-17), db(-17)])
put(ch, 7.6)
clique(BOTAO, -4); estatica(BOTAO, 0.12, -10)
a1, b1 = limites(v1); a3, b3 = limites(v3)
for v, a, t, g in ((v1, a1, T1, -4), (v2, a2, T2, -8), (v3, a3, T3, -5)):
    put(v[a:], t, db(g)); put(v[a:], t, db(g), alvo=voz)
FIM1, FIM3 = T1 + (b1 - a1) / SR, T3 + (b3 - a3) / SR
estatica(T3 - 0.25, 0.25, -16); clique(T3 - 0.25, -10); estatica(FIM3, 0.15, -16)   # a 3ª fala é outro trecho de fita
# revelação: pancada + zumbido agudo no ouvido
boom(T_REVELA[0], -2)
d = T_REVELA[1] - T_REVELA[0]; t0 = np.arange(int(d * SR)) / SR
zz = np.sin(2 * np.pi * 6900 * t0) * np.interp(t0, [0, 1.5, d - 1, d], [0, 1, 1, 0])
put(zz.astype(np.float32), T_REVELA[0], db(-38))
estatica(T_TITULO[0], 0.45, -6); boom(T_TITULO[0], -6)

# o texto digitado: uma tecla por letra
TXT = {"energia": ("A ESTAÇÃO", "PERDEU ENERGIA."), "rec": ("O RECEPTOR", "CONTINUOU", "GRAVANDO.")}
VEL = 22.0
def digitado(linhas, t0, t):
    total = int(max(0, t - t0) * VEL); out = []
    for l in linhas: out.append(l[:max(0, total)]); total -= len(l)
    return out
for chave, ini in (("energia", T_ENERGIA[0] + 0.25), ("rec", T_REC[0] + 0.25)):
    k = 0
    for l in TXT[chave]:
        for c in l:
            if c != " ": tecla(ini + k / VEL)
            k += 1

pico = np.abs(mix).max(); mix = mix / pico * 0.95; voz = voz / pico * 0.95
sf.write(str(P / "audio_v2.wav"), mix, SR)

# ------------------------------------------------------------------ imagem
foto = cv2.imread(str(FOTO), cv2.IMREAD_GRAYSCALE).astype(np.float32)
foto = cv2.GaussianBlur(foto, (0, 0), 1.3)                             # tira o chuvisco do sensor antes de esticar
foto = np.clip((foto - 13) / 12, 0, 1) ** 1.15                         # níveis: 12..26 → 0..1
foto = cv2.addWeighted(foto, 1.6, cv2.GaussianBlur(foto, (0, 0), 2), -0.6, 0)   # estrelas mais nítidas
fh, fw = foto.shape; BASE = W * 1.35 / fw; CX, CY = 0.323 * fw, 0.324 * fh; RX, RY = 0.165 * fw, 0.16 * fh
yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float32)
DIST = np.sqrt(((xx - CX) / RX) ** 2 + ((yy - CY) / RY) ** 2)
DIST += cv2.GaussianBlur(rng.standard_normal((fh, fw)).astype(np.float32), (0, 0), 18) * 1.6   # borda orgânica


def foto_quadro(t, zoom, apagar=0.0):
    """a foto em tela cheia vertical, centrada no buraco; apagar>0: o buraco cresce e engole as estrelas"""
    f = foto
    if apagar > 0:
        R = 1.0 + 0.45 * apagar
        m = np.clip((R - DIST) / 0.12, 0, 1); f = f * (1 - m)
    s = BASE * zoom; M = np.float32([[s, 0, W / 2 - CX * s], [0, s, H * 0.46 - CY * s]])
    g = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    return np.dstack([g, g, g * 1.04]) * 225


GRAO = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
LINHAS = (1 - 0.10 * ((np.arange(H) % 4) < 2)).astype(np.float32)[:, None, None]
VIN = (1 - 0.55 * np.clip(((np.mgrid[0:H, 0:W][1] - W / 2) / W) ** 2 * 2.2 + ((np.mgrid[0:H, 0:W][0] - H / 2) / H) ** 2 * 1.6, 0, 1)).astype(np.float32)[..., None]


def efeitos(img, k, falha=0.0, grao=9.0):
    g = cv2.resize(GRAO[k % 6], (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    img = img * LINHAS * VIN + g * grao
    if falha > 0:                                                        # falha de sinal: faixas deslocadas + RGB
        for _ in range(int(3 + 6 * falha)):
            y = rng.integers(0, H - 60); h = rng.integers(8, 60); dx = int(rng.integers(-60, 60) * falha)
            img[y:y + h] = np.roll(img[y:y + h], dx, axis=1)
        img[..., 0] = np.roll(img[..., 0], int(10 * falha), axis=1); img[..., 2] = np.roll(img[..., 2], -int(10 * falha), axis=1)
    return img


def centro(d, txt, f, y, cor, sombra=True):
    w = d.textlength(txt, font=f); x = (W - w) / 2
    if sombra: d.text((x, y), txt, font=f, fill=(0, 0, 0, 255), stroke_width=8, stroke_fill=(0, 0, 0, 255))
    d.text((x, y), txt, font=f, fill=cor + (255,))


def camada(t):
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    if T_FOTO1[0] <= t < T_FOTO1[1]:
        f = F("ExtraBold", 84); centro(d, "ESSA FOTO", f, 200, BR); centro(d, "FOI TIRADA", f, 300, BR)
        centro(d, "DEPOIS DO", f, 1590, BR); centro(d, "APAGÃO.", F("ExtraBold", 110), 1690, VERM)
        cantos(d, t)
    elif T_ENERGIA[0] <= t < T_ENERGIA[1]:
        f = F("ExtraBold", 96)
        for i, l in enumerate(digitado(TXT["energia"], T_ENERGIA[0] + 0.25, t)): centro(d, l, f, 820 + i * 120, BR if i == 0 else VERM)
    elif T_REC[0] <= t < T_REC[1]:
        f = F("ExtraBold", 96)
        for i, l in enumerate(digitado(TXT["rec"], T_REC[0] + 0.25, t)): centro(d, l, f, 760 + i * 120, BR)
        rec(d, t)
    elif T_AUDIO[0] <= t < T_AUDIO[1]:
        centro(d, "ÁUDIO RECUPERADO", F("Bold", 52), 300, VERDE, False)
        centro(d, "PRA-013 / REGISTRO 02", F("Medium", 38), 375, (170, 190, 175), False)
        rec(d, t)
        leg = "A energia voltou aqui." if T1 <= t < FIM1 + 1.6 else ("Lá fora, não." if T2 <= t < T_AUDIO[1] else "")
        if 14.6 <= t < T2: leg = "· · ·"
        if leg: legenda(d, leg, 1360)
    elif T_REVELA[0] <= t < T_REVELA[1]:
        if t >= T3: legenda(d, "Tem um pedaço do céu faltando.", 1680, 62)
        centro(d, "PRA-013 · FOTO 01", F("Medium", 36), 160, (200, 200, 200), False)
    elif t >= T_TITULO[0]:
        centro(d, "PRA-013", F("Medium", 54), 700, (200, 200, 200), False)
        centro(d, "O APAGÃO", F("ExtraBold", 150), 780, BR)
        d.rectangle((W / 2 - 60, 980, W / 2 + 60, 986), fill=VERM + (255,))
        if t >= T_TITULO[0] + 0.8:
            centro(d, "ARQUIVO COMPLETO", F("ExtraBold", 66), 1060, VERM); centro(d, "EM BREVE", F("ExtraBold", 66), 1140, VERM)
        if t >= T_TITULO[0] + 1.4: centro(d, "ARQUIVOS DA CUSTÓDIA", F("Medium", 40), 1300, (190, 190, 190), False)
    return cam


def cantos(d, t):
    """marcação de evidência em volta do buraco (cantos, sem seta)"""
    s = BASE * zoom_foto1(t); x0 = W / 2 - RX * s * 1.05; x1 = W / 2 + RX * s * 1.05
    y0 = H * 0.46 - RY * s * 1.05; y1 = H * 0.46 + RY * s * 1.05; L = 50; c = VERM + (230,)
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y), (x + L * sx, y)], fill=c, width=6); d.line([(x, y), (x, y + L * sy)], fill=c, width=6)


def rec(d, t):
    if int(t * 2) % 2 == 0: d.ellipse((70, 92, 106, 128), fill=VERM + (255,))
    d.text((120, 84), "REC", font=F("Bold", 44), fill=BR + (255,))
    s = 3 * 3600 + 17 * 60 + 44 + t; d.text((W - 380, 84), f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d}:{int(s * 30 % 30):02d}",
                                           font=F("Medium", 44), fill=BR + (255,))


def legenda(d, txt, y, tam=66):
    f = F("Bold", tam); w = d.textlength(txt, font=f)
    while w > W - 100: tam -= 4; f = F("Bold", tam); w = d.textlength(txt, font=f)
    d.rounded_rectangle(((W - w) / 2 - 30, y - 18, (W + w) / 2 + 30, y + tam + 26), radius=14, fill=(0, 0, 0, 200))
    d.text(((W - w) / 2, y), txt, font=f, fill=BR + (255,))


def zoom_foto1(t): return 1.0 + 0.06 * (t - T_FOTO1[0]) / (T_FOTO1[1] - T_FOTO1[0])


def osciloscopio(img, t):
    i = int(t * SR); jan = voz[max(0, i - 1200): i + 1200]
    ruido_v = rng.normal(0, 0.012, 240) if t < FIM2 + 0.05 else np.zeros(240)
    if len(jan) < 2400: jan = np.pad(jan, (0, 2400 - len(jan)))
    y = jan[::10][:240] * 9 + ruido_v
    pts = np.stack([np.linspace(80, W - 80, 240), H * 0.5 - np.clip(y, -1, 1) * 330], 1).astype(np.int32)
    cam = np.zeros((H, W), np.float32); cv2.polylines(cam, [pts], False, 1.0, 10, cv2.LINE_AA)
    glow = cv2.GaussianBlur(cam, (0, 0), 16) * 1.4
    fino = np.zeros((H, W), np.float32); cv2.polylines(fino, [pts], False, 1.0, 4, cv2.LINE_AA)
    for k, c in enumerate((0.45, 1.0, 0.65)): img[..., k] += (glow * 90 + fino * 230) * c
    for gx in range(80, W - 79, 115): img[600:1320, gx] += 14                       # a grade do osciloscópio
    for gy in range(600, 1321, 120): img[gy, 80:W - 80] += 14
    return img


def quadro(k):
    t = k / FPS; img = np.zeros((H, W, 3), np.float32) + 8; falha = 0.0; grao = 9.0
    if t < T_FOTO1[1]:
        img = foto_quadro(t, zoom_foto1(t)); falha = max(0, 1 - t / 0.25) + max(0, (t - T_FOTO1[1] + 0.15) / 0.15)
    elif t < T_ENERGIA[1]:
        img += 10 if t < APAGA else 0
        if APAGA <= t < APAGA + 0.12: img += 120 * (1 - (t - APAGA) / 0.12)         # o último clarão
        falha = 0.8 if APAGA <= t < APAGA + 0.1 else 0
    elif t < T_REC[1]:
        falha = 0.6 if t < T_REC[0] + 0.1 else 0
    elif t < T_AUDIO[1]:
        img = osciloscopio(img, t); falha = 0.7 if abs(t - BOTAO) < 0.08 else 0
    elif t < T_REVELA[1]:
        u = (t - T_REVELA[0]) / (T_REVELA[1] - T_REVELA[0])
        img = foto_quadro(t, 1.0 + 0.30 * u, apagar=max(0, (t - T_REVELA[0] - 0.8) / 4.8))
        falha = max(0, 1 - (t - T_REVELA[0]) / 0.3) + (0.8 if abs(t - (T3 - 0.25)) < 0.08 else 0)
    else:
        falha = max(0, 1 - (t - T_TITULO[0]) / 0.35)
    img = efeitos(img, k, falha, grao)
    cam = np.asarray(camada(t)).astype(np.float32); a = cam[..., 3:] / 255
    img = img * (1 - a) + cam[..., :3] * a
    return np.clip(img, 0, 255).astype(np.uint8)


saida = P / "PRA-013_O_Apagao_v2.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", str(P / "audio_v2.wav"), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                       "-pix_fmt", "yuv420p", "-af", "acompressor=threshold=-22dB:ratio=4:attack=5:release=120:makeup=6dB,loudnorm=I=-15:TP=-1.5:LRA=9", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(saida)],
                      stdin=subprocess.PIPE)
for k in range(int(DUR * FPS)): ff.stdin.write(quadro(k).tobytes())
ff.stdin.close(); ff.wait(); print("ok", saida, f"fala1 {T1}–{FIM1:.2f} fala2 {T2}–{FIM2:.2f} fala3 {T3}–{FIM3:.2f}")
