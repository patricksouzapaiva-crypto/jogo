"""Capa do EP01 (1280×720): o céu com o buraco + título. Mídia fora do git."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
P = "/tmp/claude-0/pra-longo/"; MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-"
im = cv2.cvtColor(cv2.imread(P + "imgs/16x9_LONGO/P05_O_ceu_faltando_16x9.jpg"), cv2.COLOR_BGR2RGB).astype(np.float32)
im = cv2.resize(im, (1280, 720), interpolation=cv2.INTER_AREA)
im = np.clip((im / 255) ** 0.85 * 7.5, 0, 1) * 255
yy, xx = np.mgrid[0:720, 0:1280]; im *= (1 - 0.55 * np.clip(((xx - 640) / 1280) ** 2 * 2 + ((yy - 360) / 720) ** 2 * 1.8, 0, 1))[..., None]
im += np.random.default_rng(3).normal(0, 6, (720, 1280, 1)); im *= (1 - 0.08 * ((np.arange(720) % 4) < 2))[:, None, None]
c = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(c)
def t(x, y, s, f, cor): d.text((x, y), s, font=f, fill=cor, stroke_width=6, stroke_fill=(0, 0, 0))
t(48, 40, "▶ PLAY", ImageFont.truetype(MONO + "Bold.ttf", 34), (235, 235, 230))
t(60, 470, "4 MIN E 12 S", ImageFont.truetype(MONO + "ExtraBold.ttf", 120), (238, 236, 228))
t(64, 610, "QUE A GENTE NÃO DEVIA TER VISTO", ImageFont.truetype(MONO + "ExtraBold.ttf", 52), (226, 32, 32))
t(900, 40, "PRA-013", ImageFont.truetype(MONO + "Bold.ttf", 52), (120, 255, 170))
c.save(P + "ep01/capa_ep01.jpg", quality=92)
