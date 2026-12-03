"""Short 3 de preparação do PRA-013 longo — "AS FOTOS DE POSSE", 30 s, 1080×1920. (03/12)
Gancho: a mesma figura sem rosto, na mesma cadeira do meio, nas fotos de posse de 1912, 1958 e 2019 (imagens do
usuário P16–P18). "Mesma cadeira. Cento e sete anos." As fotos estavam anexadas a um ofício CONFIDENCIAL real da
Aeronáutica (1978, Arquivo Nacional, domínio público; nome e assinatura TARJADOS). "Pela primeira vez, ele está
envelhecendo." Um Contador aparece por 4 quadros. Fim: "QUEM SABE, PESA."
Voz: Gemini "Algenib" (a voz da Custódia, escolhida pelo usuário em 03/12), sem mexer no tom. _util.py = utilitários do Short 2.
Mídia fora do git: /tmp/claude-0/pra-longo/ (imgs/, reais/docs/, t3/).
Uso: python3 montar.py → /tmp/claude-0/pra-longo/PRA-015_Fotos_de_Posse_short.mp4"""
import subprocess
import cv2
import numpy as np
import soundfile as sf
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
P = Path("/tmp/claude-0/pra-longo"); IM = P / "imgs/16x9_LONGO"; T3 = P / "t3"
W, H, FPS, DUR, SR = 1080, 1920, 30, 30.0, 48000
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
F = lambda peso, t: ImageFont.truetype(MONO + peso + ".ttf", t)
BR, VERM, VERDE = (238, 236, 228), (226, 32, 32), (120, 255, 170)
rng = np.random.default_rng(15)
exec(open(AQUI / "_util.py").read())

# ------------------------------------------------------------------ tempos
FOTOS = [(0.0, 2.8, "1912", "P16_A_foto_de_posse_1912_16x9.jpg"), (2.8, 5.6, "1958", "P17_A_foto_de_posse_1958_16x9.jpg"),
         (5.6, 8.6, "2019", "P18_A_foto_de_posse_2019_16x9.jpg")]
T_ZOOM, T_PISCA, T_DOC, T_VELHO, T_FLASH, T_CARD = 8.6, 13.6, 16.6, 20.6, 25.0, 25.15
V1, V2 = 9.0, 21.0
CX, CY = 945, 600                      # a cadeira do meio (igual nas três fotos)

# ------------------------------------------------------------------ áudio
tt = np.arange(N) / SR
dr = np.sin(2 * np.pi * 41.2 * tt) + 0.7 * np.sin(2 * np.pi * 41.9 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt)
dr += filtro(rng.standard_normal(N).astype(np.float32), 60, 260) * 2.2
env = np.interp(tt, [0, 8.6, 13.6, 16.6, 20.6, 25, 30], [.55, .65, .9, .7, 1.0, .7, .8])
mix += (dr / np.abs(dr).max() * env * db(-24)).astype(np.float32)


def obturador(t, g=-6):                # o flash da câmera antiga: estalo + o apito subindo do flash carregando
    clique(t, g, 0.02); clique(t + 0.05, g - 6, 0.01)
    d = 0.9; t0 = np.arange(int(d * SR)) / SR
    put((np.sin(2 * np.pi * np.cumsum(2500 + 4500 * t0 / d) / SR) * np.exp(-t0 * 3)).astype(np.float32), t + 0.08, db(g - 26))


boom(0.0, -3); estatica(0.0, 0.3, -10)
for ini, _, _, _ in FOTOS: obturador(ini + 0.02)
boom(T_ZOOM, -8)
v1, v2 = radio(ler(T3 / "v_cadeira.wav")), radio(ler(T3 / "v_envelhecendo.wav"))
ch = ruido(DUR - V1, 400, 5000); ch /= np.abs(ch).max()
put(ch * np.interp(np.arange(len(ch)) / SR + V1, [V1, V1 + .3, 13.8, 14, 20.8, 21, 24.6, 24.8], [0, 1, 1, 0, 0, 1, 1, 0]), V1, db(-27))
put(v1, V1, db(-4)); put(v2, V2, db(-4))
for k in range(int(3.0 * 10)):        # o piscar entre as fotos: um estalo por troca
    clique(T_PISCA + k / 10, -16 - 6 * (k % 2), 0.008)
d = 3.0; t0 = np.arange(int(d * SR)) / SR
put((np.sin(2 * np.pi * 55 * t0) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 1.6 * t0)))).astype(np.float32) * np.interp(t0, [0, 2.8, 3], [0.3, 1, 0]), T_PISCA, db(-16))
papel = ruido(0.6, 1500, 9000) * np.exp(-np.arange(int(0.6 * SR)) / (0.15 * SR)); put(papel / np.abs(papel).max(), T_DOC, db(-14))
clique(T_DOC, -8)
d = T_FLASH - T_VELHO; t0 = np.arange(int(d * SR)) / SR
put((np.sin(2 * np.pi * 6900 * t0) * np.interp(t0, [0, 1, d - .2, d], [0, 1, 1, 0])).astype(np.float32), T_VELHO, db(-38))
boom(T_VELHO, -9)
estatica(T_FLASH, 0.25, -3); boom(T_FLASH, -1); estatica(T_CARD + 0.1, 0.4, -9)
TXT = {"nunca": ("ELE NUNCA", "SAIU DALI."), "doc": ("ELES GUARDARAM", "AS FOTOS.")}
INI_TXT = {"nunca": T_PISCA + 0.3, "doc": T_DOC + 0.6}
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
sf.write(str(P / "audio_pra015.wav"), (mix / np.abs(mix).max() * 0.95).astype(np.float32), SR)

# ------------------------------------------------------------------ imagens
def carregar(nome): return cv2.cvtColor(cv2.imread(str(IM / nome)), cv2.COLOR_BGR2RGB).astype(np.float32)
FOTO = {ano: carregar(arq) for _, _, ano, arq in FOTOS}
CONT = carregar("P28_Contador_16x9.jpg")

# o ofício real de 1978 (Arquivo Nacional), com nome e assinatura tarjados, e a foto de 1912 presa por um clipe
doc = Image.open(T3 / "doc77-03.png").convert("RGB"); dd = ImageDraw.Draw(doc)
dd.rectangle((395, 660, 880, 752), fill=(12, 12, 12))                      # assinatura + nome do oficial
dd.rectangle((130, 285, 330, 300), fill=(255, 255, 255))                   # (limpa sujeira do scanner)
anexo = Image.fromarray(FOTO["1912"].astype(np.uint8)).resize((420, 236)).rotate(-4, expand=True, fillcolor=(240, 238, 230))
doc.paste(anexo, (450, 820))
dd.rectangle((560, 805, 580, 870), outline=(120, 120, 125), width=4)        # o clipe
DOC = np.asarray(doc).astype(np.float32)


def foto_impressa(img, t, ini, fim):
    """a foto como uma cópia de arquivo no meio da tela, aproximando devagar"""
    u = (t - ini) / (fim - ini); z = 1.0 + 0.10 * u
    s = W / 1920 * z * 1.18; M = np.float32([[s, 0, W / 2 - CX * s], [0, s, H * 0.5 - 540 * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(8, 8, 8))


def figura(img, zoom, tremor=0.0, y=0.5):
    s = W / 1920 * zoom; dx, dy = (rng.normal(0, tremor, 2) if tremor else (0, 0))
    M = np.float32([[s, 0, W / 2 - CX * s + dx], [0, s, H * y - CY * s + dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(8, 8, 8))


def cantos(d, cx, cy, r, cor=VERM):
    L = 70; c = cor + (230,); x0, y0, x1, y1 = cx - r, cy - r * 1.25, cx + r, cy + r * 1.25
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y), (x + L * sx, y)], fill=c, width=7); d.line([(x, y), (x, y + L * sy)], fill=c, width=7)


def legenda(d, txt, y, tam=62):
    f = F("Bold", tam); w = d.textlength(txt, font=f)
    d.rounded_rectangle(((W - w) / 2 - 30, y - 18, (W + w) / 2 + 30, y + tam + 26), radius=14, fill=(0, 0, 0, 200))
    d.text(((W - w) / 2, y), txt, font=f, fill=BR + (255,))


def camada(t):
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    for ini, fim, ano, _ in FOTOS:
        if ini <= t < fim:
            centro(d, ano + ".", F("ExtraBold", 190), 250, VERM if ano == "2019" else BR)
            centro(d, "POSSE DA DIRETORIA", F("Bold", 48), 1530, BR)
            centro(d, "a cadeira do meio", F("Medium", 40), 1600, (200, 200, 200))
            if t > ini + 0.5: cantos(d, W / 2, H * 0.5 + 40, 110)
    if T_ZOOM <= t < T_PISCA:
        cantos(d, W / 2, H * 0.47, 330)
        centro(d, "MESMA CADEIRA." if t < V1 + 2.0 else "107 ANOS.", F("ExtraBold", 96), 190, BR if t < V1 + 2.0 else VERM)
        legenda(d, "Mesma cadeira." if t < V1 + 2.0 else "Cento e sete anos.", 1640)
    elif T_PISCA <= t < T_DOC:
        k = int((t - T_PISCA) * 10) % 3; centro(d, ("1912", "1958", "2019")[k], F("ExtraBold", 120), 1560, BR)
        for i, l in enumerate(digitado(TXT["nunca"], INI_TXT["nunca"], t)): centro(d, l, F("ExtraBold", 96), 170 + i * 116, BR if i == 0 else VERM)
    elif T_DOC <= t < T_VELHO:
        d.rectangle((0, 100, W, 190), fill=(0, 0, 0, 215)); centro(d, "ANEXO 3 · OFÍCIO CONFIDENCIAL · 1978", F("Bold", 38), 125, VERDE, False)
        for i, l in enumerate(digitado(TXT["doc"], INI_TXT["doc"], t)): centro(d, l, F("ExtraBold", 92), 1610 + i * 110, BR if i == 0 else VERM)
    elif T_VELHO <= t < T_FLASH:
        centro(d, "2019", F("ExtraBold", 80), 170, VERM)
        if t >= V2: legenda(d, "Pela primeira vez,", 1600, 58); legenda(d, "ele está envelhecendo.", 1700, 58)
    elif t >= T_CARD:
        centro(d, "QUEM SABE,", F("ExtraBold", 110), 560, BR); centro(d, "PESA.", F("ExtraBold", 150), 690, VERM)
        if t >= T_CARD + 0.9:
            centro(d, "PRA-013 · O APAGÃO", F("Bold", 58), 960, BR)
            centro(d, "ARQUIVO COMPLETO EM BREVE", F("ExtraBold", 54), 1050, VERM)
        if t >= T_CARD + 1.5: centro(d, "ARQUIVOS DA CUSTÓDIA", F("Medium", 40), 1190, (190, 190, 190), False)
        centro(d, "Ficção. Documento: Arquivo Nacional (domínio público).", F("Medium", 28), 1800, (150, 150, 150), False)
    return cam


def sepia_cinza(img, ano):            # tudo um pouco mais lavado, como cópia de arquivo
    g = img.mean(2, keepdims=True); return img * 0.55 + g * 0.45


def quadro(k):
    t = k / FPS; img = np.zeros((H, W, 3), np.float32) + 8; falha = 0.0
    for ini, fim, ano, _ in FOTOS:
        if ini <= t < fim:
            img = sepia_cinza(foto_impressa(FOTO[ano], t, ini, fim), ano); falha = max(0, 1 - (t - ini) / 0.2) * 0.8
            if t - ini < 0.08: img = img * 0.4 + 255 * 0.6                     # o flash
    if T_ZOOM <= t < T_PISCA:
        u = (t - T_ZOOM) / (T_PISCA - T_ZOOM); img = sepia_cinza(figura(FOTO["2019"], 2.6 + 0.9 * u, y=0.47), "")
        falha = max(0, 1 - (t - T_ZOOM) / 0.3)
    elif T_PISCA <= t < T_DOC:
        k3 = int((t - T_PISCA) * 10) % 3; img = sepia_cinza(figura(FOTO[("1912", "1958", "2019")[k3]], 3.4, 1.5, y=0.5), "")
        falha = 0.25
    elif T_DOC <= t < T_VELHO:
        u = (t - T_DOC) / (T_VELHO - T_DOC); s = W / 910 * (1.05 + 0.25 * u)
        M = np.float32([[s, 0, W / 2 - 600 * s], [0, s, H * 0.5 - (620 + 200 * u) * s]])
        img = cv2.warpAffine(DOC, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(8, 8, 8)) * 0.92
        falha = max(0, 1 - (t - T_DOC) / 0.25)
    elif T_VELHO <= t < T_FLASH:
        u = (t - T_VELHO) / (T_FLASH - T_VELHO); img = sepia_cinza(figura(FOTO["2019"], 3.6 + 1.2 * u, 0.6 + 2.5 * u, y=0.52), "")
        img *= 1 - 0.35 * u
    elif T_FLASH <= t < T_CARD:
        s = H / 1080 * 1.3; M = np.float32([[s, 0, W / 2 - 1050 * s], [0, s, H * 0.5 - 600 * s]])
        img = cv2.warpAffine(CONT, M, (W, H), borderValue=(0, 0, 0)) * 1.3; falha = 1.5
    elif t >= T_CARD:
        img = np.zeros((H, W, 3), np.float32) + 8; falha = max(0, 1 - (t - T_CARD) / 0.35)
    img = efeitos(img, k, falha)
    cam = np.asarray(camada(t)).astype(np.float32); a = cam[..., 3:] / 255
    img = img * (1 - a) + cam[..., :3] * a
    return np.clip(img, 0, 255).astype(np.uint8)


saida = P / "PRA-015_Fotos_de_Posse_short.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", str(P / "audio_pra015.wav"), "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                       "-pix_fmt", "yuv420p", "-af", "acompressor=threshold=-22dB:ratio=4:attack=5:release=120:makeup=6dB,loudnorm=I=-15:TP=-1.5:LRA=9",
                       "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(saida)],
                      stdin=subprocess.PIPE)
for k in range(int(DUR * FPS)): ff.stdin.write(quadro(k).tobytes())
ff.stdin.close(); ff.wait(); print("ok", saida)
