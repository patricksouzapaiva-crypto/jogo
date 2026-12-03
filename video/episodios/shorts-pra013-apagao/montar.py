"""PRA-013 | O Apagão — teaser 1, v3 (03/12), 30 s, 1080×1920.
v2 → v3 (usuário: "esse primeiro temos que melhorar ainda mais"; os teasers 2 e 3 ficaram bons):
- agora tem HISTÓRIA em imagens, no ritmo dos teasers 2 e 3: o céu faltando (gancho) → a cidade apaga → a estação
  de rádio que continuou no ar → o operador e o receptor gravando → o áudio recuperado → a rua, todos olhando pra
  cima → o céu de novo, o buraco crescendo. Imagens do usuário P05, P01, P02, P03, P27, P04 (lote "Fitas Vazadas").
- mesma marca visual dos outros: ano/hora gigante, texto digitado, cantos vermelhos, cartela "QUEM SABE, PESA.".
- voz do operador: Gemini "Algenib" (a voz da Custódia), gravação leve. Enquanto as falas não forem regravadas
  (cota do Gemini), o script usa as v1/v2/v3.wav que estiverem em /tmp/claude-0/pra013.
Uso: python3 montar.py → /tmp/claude-0/pra013/PRA-013_O_Apagao_v3.mp4"""
import subprocess
import cv2
import numpy as np
import soundfile as sf
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
P = Path("/tmp/claude-0/pra013"); IMG = Path("/tmp/claude-0/pra-longo/imgs")
W, H, FPS, DUR, SR = 1080, 1920, 30, 30.0, 48000
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
F = lambda peso, t: ImageFont.truetype(MONO + peso + ".ttf", t)
BR, VERM, VERDE = (238, 236, 228), (226, 32, 32), (120, 255, 170)
rng = np.random.default_rng(13)
exec(open(AQUI.parent / "shorts-pra015-posse/_util.py").read())

# ------------------------------------------------------------------ tempos
T_CEU, T_CIDADE, APAGA, T_ESTACAO, T_OPER, T_AUDIO, T_RUA, T_REVELA, T_CARD = 0.0, 2.6, 3.5, 5.4, 8.2, 11.0, 18.6, 21.8, 26.4
BOTAO, T1 = 11.3, 12.0


def limites(v, lim=0.04):
    a = np.abs(v) > lim * np.abs(v).max(); return np.argmax(a), len(v) - np.argmax(a[::-1])


v1, v2, v3 = (radio(ler(P / f"v{i}.wav")) for i in (1, 2, 3))
(a1, b1), (a2, b2), (a3, b3) = limites(v1), limites(v2), limites(v3)
FIM1 = T1 + (b1 - a1) / SR
T2 = max(FIM1 + 2.6, 16.6); FIM2 = T2 + (b2 - a2) / SR       # a pausa entre as falas
T3 = T_REVELA + 1.2; FIM3 = T3 + (b3 - a3) / SR

# ------------------------------------------------------------------ áudio
VOZ = np.zeros(N, np.float32)
tt = np.arange(N) / SR
dr = np.sin(2 * np.pi * 41.2 * tt) + 0.7 * np.sin(2 * np.pi * 41.9 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt)
dr += filtro(rng.standard_normal(N).astype(np.float32), 60, 260) * 2.2
env = np.interp(tt, [0, 2.6, 3.5, 11, 16, T2, 21.8, 26.4, 30], [.6, .45, .55, .6, 1.0, .8, 1.0, .7, .8])
mix += (dr / np.abs(dr).max() * env * db(-24)).astype(np.float32)

boom(0.0, -3); estatica(0.0, 0.35, -9)
# a cidade: o zumbido elétrico dos postes até o clique seco do apagão
d = APAGA - T_CIDADE; t0 = np.arange(int(d * SR)) / SR
hum = sum(np.sin(2 * np.pi * 60 * k * t0) / k ** 1.2 for k in range(1, 10)) + 0.2 * rng.standard_normal(len(t0))
put((hum / np.abs(hum).max() * np.minimum(1, t0 / 0.05)).astype(np.float32), T_CIDADE, db(-17))
estatica(T_CIDADE - 0.05, 0.15, -12); clique(APAGA, -1); boom(APAGA, -7)
# a estação: o vento no morro e o pisca da torre
vento = ruido(T_OPER - T_ESTACAO, 150, 1200); put(vento / np.abs(vento).max() * np.interp(np.arange(len(vento)) / SR, [0, .5, 2.3, 2.8], [0, 1, 1, 0]), T_ESTACAO, db(-22))
clique(T_ESTACAO, -10)
# o operador: o motor da fita e o chiado do receptor, que segue até cortar com "Lá fora, não."
n = int((FIM2 - T_OPER) * SR); ch = filtro(rng.standard_normal(n).astype(np.float32), 400, 5000)
ch += (rng.random(n) < 0.0012).astype(np.float32) * rng.standard_normal(n).astype(np.float32) * 6
ch = filtro(ch, 300, 6500); ch /= np.abs(ch).max(); t1 = T_OPER + np.arange(n) / SR
ch *= np.interp(t1, [T_OPER, T_OPER + .6, BOTAO, BOTAO + .05, 15, T2, FIM2], [0, db(-27), db(-27), db(-20), db(-20), db(-17), db(-17)])
put(ch, T_OPER)
mot = np.sin(2 * np.pi * 50 * np.arange(int(2.8 * SR)) / SR) * 0.4 + ruido(2.8, 800, 3000); put(mot / np.abs(mot).max(), T_OPER, db(-30))
clique(T_OPER, -9); clique(BOTAO, -4); estatica(BOTAO, 0.12, -10)
for v, a, t, g in ((v1, a1, T1, -3), (v2, a2, T2, -6), (v3, a3, T3, -4)):
    put(v[a:], t, db(g)); i = int(t * SR); j = min(N, i + len(v) - a); VOZ[i:j] += v[a:a + j - i]
# a pausa: um pulso grave subindo
d = T2 - (FIM1 + 0.3); t0 = np.arange(int(d * SR)) / SR
put((np.sin(2 * np.pi * 48 * t0) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 1.1 * t0)))).astype(np.float32) * np.interp(t0, [0, d], [0.2, 1]), FIM1 + 0.3, db(-18))
# a rua: vozes distantes abafadas (ruído filtrado em rajadas) e um cachorro? não: só o silêncio da rua com o drone
estatica(T_RUA, 0.2, -12); clique(T_RUA, -8)
# a revelação
boom(T_REVELA, -2); estatica(T3 - 0.25, 0.25, -16); clique(T3 - 0.25, -10)
d = T_CARD - T_REVELA; t0 = np.arange(int(d * SR)) / SR
put((np.sin(2 * np.pi * 6900 * t0) * np.interp(t0, [0, 1.5, d - .6, d], [0, 1, 1, 0])).astype(np.float32), T_REVELA, db(-38))
estatica(T_CARD, 0.45, -6); boom(T_CARD, -6)

TXT = {"cidade": ("00:00.", "A REGIÃO INTEIRA", "APAGOU."), "estacao": ("SÓ UMA ESTAÇÃO", "DE RÁDIO", "CONTINUOU NO AR."),
       "oper": ("O RECEPTOR", "GRAVOU TUDO."), "rua": ("LÁ FORA,", "TODO MUNDO", "OLHAVA PRA CIMA.")}
INI_TXT = {"cidade": T_CIDADE + 0.15, "estacao": T_ESTACAO + 0.2, "oper": T_OPER + 0.25, "rua": T_RUA + 0.25}
VEL = 24.0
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
pico = np.abs(mix).max(); VOZ /= pico
sf.write(str(P / "audio_v3.wav"), (mix / pico * 0.95).astype(np.float32), SR)

# ------------------------------------------------------------------ imagens
def rgb(f): return cv2.cvtColor(cv2.imread(str(f)), cv2.COLOR_BGR2RGB).astype(np.float32)
CEU = rgb(IMG / "9x16_SHORTS/P05_O_ceu_faltando_9x16.jpg")
CEU = np.clip((CEU - 4) / 26, 0, 1) ** 0.9 * 235                    # as estrelas aparecem no celular
CIDADE = rgb(IMG / "9x16_SHORTS/P01_A_cidade_apagada_9x16.jpg")
RUA = rgb(IMG / "9x16_SHORTS/P04_A_rua_no_escuro_9x16.jpg")
ESTACAO, OPER, RECEP = (rgb(IMG / f"16x9_LONGO/{n}") for n in ("P02_A_estacao_PRA_013_16x9.jpg", "P03_O_operador_16x9.jpg", "P27_O_receptor_16x9.jpg"))
CX, CY = 0.57 * W, 0.45 * H                                          # o buraco na P05 vertical
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
DIST = np.sqrt(((xx - CX) / (0.30 * W)) ** 2 + ((yy - CY) / (0.19 * H)) ** 2)
DIST += cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 18) * 1.6


def enquadra(img, cx, cy, zoom):
    """preenche a tela vertical com a imagem, centrada em (cx, cy) da imagem, com zoom"""
    h, w = img.shape[:2]; s = max(W / w, H / h) * zoom
    M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(8, 8, 8))


def ceu(t, zoom, apagar=0.0):
    img = enquadra(CEU, CX, CY, zoom)
    if apagar > 0:
        m = np.clip((1 + 0.5 * apagar - DIST) / 0.12, 0, 1)
        m = cv2.warpAffine(m, np.float32([[zoom, 0, W / 2 - CX * zoom], [0, zoom, H / 2 - CY * zoom]]), (W, H))
        img = img * (1 - m[..., None])
    return img


def cantos(d, cx, cy, rx, ry, cor=VERM):
    L = 60; c = cor + (230,)
    for (x, y, sx, sy) in ((cx - rx, cy - ry, 1, 1), (cx + rx, cy - ry, -1, 1), (cx - rx, cy + ry, 1, -1), (cx + rx, cy + ry, -1, -1)):
        d.line([(x, y), (x + L * sx, y)], fill=c, width=7); d.line([(x, y), (x, y + L * sy)], fill=c, width=7)


def rec(d, t):
    if int(t * 2) % 2 == 0: d.ellipse((70, 92, 106, 128), fill=VERM + (255,))
    d.text((120, 84), "REC", font=F("Bold", 44), fill=BR + (255,))
    s = 23 * 3600 + 59 * 60 + 52 + t
    d.text((W - 380, 84), f"{int(s // 3600) % 24:02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d}:{int(s * 30 % 30):02d}", font=F("Medium", 44), fill=BR + (255,))


def legenda(d, txt, y, tam=62):
    f = F("Bold", tam); w = d.textlength(txt, font=f)
    d.rounded_rectangle(((W - w) / 2 - 30, y - 18, (W + w) / 2 + 30, y + tam + 26), radius=14, fill=(0, 0, 0, 200))
    d.text(((W - w) / 2, y), txt, font=f, fill=BR + (255,))


def bloco(d, chave, t, y0, tam=92, cor_ult=VERM):
    linhas = digitado(TXT[chave], INI_TXT[chave], t)
    for i, l in enumerate(linhas): centro(d, l, F("ExtraBold", tam), y0 + i * int(tam * 1.2), cor_ult if i == len(TXT[chave]) - 1 else BR)


def camada(t):
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    if t < T_CIDADE:
        centro(d, "ESSA FOTO FOI TIRADA", F("ExtraBold", 68), 180, BR); centro(d, "NA NOITE DO", F("ExtraBold", 68), 265, BR)
        centro(d, "APAGÃO.", F("ExtraBold", 130), 350, VERM)
        cantos(d, W / 2, H / 2, 390, 420)
    elif t < T_ESTACAO:
        bloco(d, "cidade", t, 200, 88)
    elif t < T_OPER:
        bloco(d, "estacao", t, 170, 84, BR); centro(d, "PRA-013", F("Bold", 56), 1640, VERM)
    elif t < T_AUDIO:
        bloco(d, "oper", t, 1450, 92); rec(d, t)
    elif t < T_RUA:
        rec(d, t); centro(d, "ÁUDIO RECUPERADO", F("Bold", 52), 300, VERDE, False)
        centro(d, "PRA-013 / REGISTRO 02 / 00:03", F("Medium", 38), 375, (170, 190, 175), False)
        if T1 <= t < FIM1 + 1.4: legenda(d, "A energia voltou aqui.", 1420)
        elif FIM1 + 1.4 <= t < T2: legenda(d, "· · ·", 1420)
        elif T2 <= t: legenda(d, "Lá fora, não.", 1420)
    elif t < T_REVELA:
        bloco(d, "rua", t, 170, 88)
    elif t < T_CARD:
        centro(d, "PRA-013 · FOTO 01", F("Medium", 36), 160, (200, 200, 200), False)
        if t >= T3: legenda(d, "Tem um pedaço do céu faltando.", 1680, 50)
    else:
        centro(d, "QUEM SABE,", F("ExtraBold", 110), 560, BR); centro(d, "PESA.", F("ExtraBold", 150), 690, VERM)
        if t >= T_CARD + 0.7:
            centro(d, "PRA-013 · O APAGÃO", F("Bold", 58), 960, BR)
            centro(d, "ARQUIVO COMPLETO EM BREVE", F("ExtraBold", 54), 1050, VERM)
        if t >= T_CARD + 1.2: centro(d, "ARQUIVOS DA CUSTÓDIA", F("Medium", 40), 1190, (190, 190, 190), False)
        centro(d, "Ficção.", F("Medium", 28), 1800, (150, 150, 150), False)
    return cam


def osciloscopio(img, t):
    i = int(t * SR); jan = VOZ[max(0, i - 1200): i + 1200]
    if len(jan) < 2400: jan = np.pad(jan, (0, 2400 - len(jan)))
    y = jan[::10][:240] * 9 + (rng.normal(0, 0.012, 240) if t < FIM2 + 0.05 else 0)
    pts = np.stack([np.linspace(80, W - 80, 240), H * 0.5 - np.clip(y, -1, 1) * 330], 1).astype(np.int32)
    cam = np.zeros((H, W), np.float32); cv2.polylines(cam, [pts], False, 1.0, 10, cv2.LINE_AA)
    glow = cv2.GaussianBlur(cam, (0, 0), 16) * 1.4
    fino = np.zeros((H, W), np.float32); cv2.polylines(fino, [pts], False, 1.0, 4, cv2.LINE_AA)
    for k, c in enumerate((0.45, 1.0, 0.65)): img[..., k] += (glow * 90 + fino * 230) * c
    return img


def quadro(k):
    t = k / FPS; img = np.zeros((H, W, 3), np.float32) + 8; falha = 0.0
    if t < T_CIDADE:
        img = ceu(t, 1.05 + 0.05 * t / T_CIDADE); falha = max(0, 1 - t / 0.25)
    elif t < T_ESTACAO:
        u = (t - T_CIDADE) / (T_ESTACAO - T_CIDADE); img = enquadra(CIDADE, 540, 1100, 1.15 + 0.06 * u)
        if t < APAGA:                                                           # as luzes da cidade ainda acesas
            luz = cv2.GaussianBlur(np.clip(img - 60, 0, 255), (0, 0), 6) * 3
            img = img * 2.2 + luz + 18 * (0.6 + 0.4 * np.sin(t * 90))
        elif t < APAGA + 0.1: img = img + 140 * (1 - (t - APAGA) / 0.1)
        else: img = img * 0.8
        falha = 0.9 if abs(t - APAGA) < 0.08 else max(0, 1 - (t - T_CIDADE) / 0.2)
    elif t < T_OPER:
        u = (t - T_ESTACAO) / (T_OPER - T_ESTACAO); img = enquadra(ESTACAO, 600 + 640 * u, 540, 1.0 + 0.05 * u) * 2.4
        falha = max(0, 1 - (t - T_ESTACAO) / 0.2)
    elif t < T_AUDIO:
        u = (t - T_OPER) / (T_AUDIO - T_OPER)
        img = enquadra(OPER, 1130, 420, 1.0 + 0.10 * u) if u < 0.55 else enquadra(RECEP, 1450, 560, 1.15 + 0.15 * u)
        falha = max(0, 1 - (t - T_OPER) / 0.2) + (0.7 if abs(u - 0.55) < 0.03 else 0)
    elif t < T_RUA:
        img = enquadra(RECEP, 1450, 560, 1.4) * 0.22; img = osciloscopio(img, t); falha = 0.7 if abs(t - BOTAO) < 0.08 else 0
    elif t < T_REVELA:
        u = (t - T_RUA) / (T_REVELA - T_RUA); img = enquadra(RUA, 540, 1150, 1.1 + 0.1 * u) * 1.6
        falha = max(0, 1 - (t - T_RUA) / 0.25)
    elif t < T_CARD:
        u = (t - T_REVELA) / (T_CARD - T_REVELA)
        img = ceu(t, 1.0 + 0.15 * u, apagar=max(0, (t - T_REVELA - 0.6) / 3.6))
        falha = max(0, 1 - (t - T_REVELA) / 0.3) + (0.8 if abs(t - (T3 - 0.25)) < 0.08 else 0)
    else:
        falha = max(0, 1 - (t - T_CARD) / 0.35)
    img = efeitos(img, k, falha)
    cam = np.asarray(camada(t)).astype(np.float32); a = cam[..., 3:] / 255
    img = img * (1 - a) + cam[..., :3] * a
    return np.clip(img, 0, 255).astype(np.uint8)


import os
if os.environ.get("PREVIEW"):
    for t in map(float, os.environ["PREVIEW"].split(",")):
        Image.fromarray(quadro(int(t * FPS))).resize((540, 960)).save(f"/tmp/claude-0/pra013/prev_{t:05.1f}.png")
    raise SystemExit
saida = P / "PRA-013_O_Apagao_v3.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", str(P / "audio_v3.wav"), "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                       "-pix_fmt", "yuv420p", "-af", "acompressor=threshold=-22dB:ratio=4:attack=5:release=120:makeup=6dB,loudnorm=I=-15:TP=-1.5:LRA=9",
                       "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(saida)],
                      stdin=subprocess.PIPE)
for k in range(int(DUR * FPS)): ff.stdin.write(quadro(k).tobytes())
ff.stdin.close(); ff.wait()
print("ok", saida, f"fala1 {T1}–{FIM1:.2f} fala2 {T2:.2f}–{FIM2:.2f} fala3 {T3:.2f}–{FIM3:.2f}")
