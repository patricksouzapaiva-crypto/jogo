"""O QUE É A CRIATURA? #3 — Sorria (01/12): prepara a mídia da montagem (tudo fora do git):
- reais_prontos/<nome>.jpg: as imagens REAIS escolhidas, no "papel de dossiê" sobre elas mesmas desfocadas, com o
  crédito (autor · licença, de reais/creditos.json) em cima — molde do #2;
- imagens/NN_<nome>.png: as ilustrações do usuário (Drive, Sorria_Arquivo_3) e os fundos do sorriso de sangue (ID52/53/55);
- clipes/<código>.mp4: os clipes do usuário (Flow/Hailuo, 720p) em 1920×1080 (lanczos), sem som.
Uso: python3 preparar_midia.py"""
import json, re, shutil, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps

AQUI = Path(__file__).parent
RP = AQUI / "reais_prontos"; RP.mkdir(exist_ok=True)
IM = AQUI / "imagens"; IM.mkdir(exist_ok=True)
CL = AQUI / "clipes"; CL.mkdir(exist_ok=True)
DR = Path("/tmp/claude-0/sorria/drive")
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
REAIS = ["duchenne_04", "duchenne_41", "duchenne_14", "duchenne_15", "duchenne_16", "duchenne_19", "duchenne_37",
         "duchenne_43", "duchenne_46", "fungo_01", "fungo_04", "fungo_05", "fungo_06", "fungo_08", "werther_00",
         "werther_15", "werther_36"]
TITULO = {"duchenne": "Duchenne de Boulogne · Mécanisme de la physionomie humaine (1862)",
          "fungo": "Ophiocordyceps · a formiga-zumbi", "werther": "Goethe · Os Sofrimentos do Jovem Werther (1774)"}


def credito(c, nome):
    autor = re.sub(r"<[^>]+>", "", c.get("autor", "")).strip().replace("\n", " ")
    autor = re.sub(r"\s*\(\d{4} - \d{4}\).*", "", autor)[:60]
    lic = c.get("licenca", "")
    lic = "domínio público" if lic in ("Public domain", "CC0") else lic
    return " · ".join(x for x in (TITULO[nome.split("_")[0]], autor, lic, "Wikimedia Commons") if x)


def reais():
    cred = json.loads((AQUI / "reais" / "creditos.json").read_text())
    f_rot = ImageFont.truetype(FONTE, 22)
    for nome in REAIS:
        arq = AQUI / "reais" / f"{nome}.jpg"
        im = ImageOps.exif_transpose(Image.open(arq)).convert("RGB")
        fundo = ImageOps.fit(im, (1920, 1080)).resize((480, 270)).filter(ImageFilter.GaussianBlur(10)).resize((1920, 1080))
        fundo = ImageEnhance.Brightness(ImageEnhance.Color(fundo).enhance(0.5)).enhance(0.35)
        mh, mw = 820, 1500
        r = min(mw / im.width, mh / im.height)
        foto = ImageEnhance.Color(im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)).enhance(0.85)
        b = 18
        papel = Image.new("RGB", (foto.width + 2 * b, foto.height + 2 * b), (226, 219, 204)); papel.paste(foto, (b, b))
        papel = papel.rotate(-0.8 if len(nome) % 2 else 0.8, resample=Image.BICUBIC, expand=True, fillcolor=(0, 0, 0, 0)).convert("RGBA")
        sombra = Image.new("RGBA", papel.size, (0, 0, 0, 0)); sombra.paste((0, 0, 0, 160), mask=papel.split()[3])
        sombra = sombra.filter(ImageFilter.GaussianBlur(14))
        x, y = (1920 - papel.width) // 2, 120 + (850 - papel.height) // 2
        fundo = fundo.convert("RGBA"); fundo.alpha_composite(sombra, (x + 10, y + 14)); fundo.alpha_composite(papel, (x, y))
        d = ImageDraw.Draw(fundo)
        d.text((212, 70), "IMAGEM REAL", font=f_rot, fill=(200, 48, 44))
        d.text((212 + 190, 70), credito(cred.get(f"{nome}.jpg", {}), nome).upper()[:110], font=f_rot, fill=(216, 208, 196))
        fundo.convert("RGB").save(RP / f"{nome}.jpg", quality=92)
    print("reais:", len(REAIS))


def ilustracoes():
    for f in sorted((DR / "ar" / "imagens").glob("S*.png")):
        cod, resto = f.stem.split("_", 1)
        shutil.copy(f, IM / f"{cod[1:]}_{resto}.png")
    for cod, nome in (("ID52_sorriso_ficha_1", "52_sorriso_ficha"), ("ID53_sorriso_espelho_1", "53_sorriso_espelho"),
                      ("ID55_sorriso_parede_1", "55_sorriso_parede")):
        shutil.copy(DR / "id" / "arquivos" / f"{cod}.png", IM / f"{nome}.png")
    # 01/12 (rascunho: a Polaroid entrou com o FUNDO VERDE): a Polaroid recortada (identidade/camadas) sobre a mesa de metal
    mesa = Image.open(DR / "id" / "arquivos" / "ID41_mesa_1.png").convert("RGBA").resize((1920, 1080))
    pol = Image.open(AQUI / "identidade" / "camadas" / "ID45_polaroid_sorriso_1.png").convert("RGBA")
    e = 860 / pol.height; pol = pol.resize((int(pol.width * e), 860), Image.LANCZOS).rotate(-4, expand=True, resample=Image.BICUBIC)
    sombra = Image.new("RGBA", pol.size, (0, 0, 0, 0)); sombra.paste((0, 0, 0, 170), mask=pol.split()[3])
    x, y = (1920 - pol.width) // 2, (1080 - pol.height) // 2
    mesa.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(16)), (x + 14, y + 18)); mesa.alpha_composite(pol, (x, y))
    mesa.convert("RGB").save(IM / "45_polaroid_sorriso.png")
    print("ilustrações:", len(list(IM.glob("*.png"))))


def clipes():
    for f in sorted(Path("/tmp/claude-0/sorria/clipes").glob("C*.mp4")):
        s = CL / f.name
        if s.exists(): continue
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", "scale=1920:1080:flags=lanczos,setsar=1,fps=24",
                        "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", str(s)], check=True)
    print("clipes:", len(list(CL.glob("*.mp4"))))


reais(); ilustracoes(); clipes()
