"""Fichas 02-A..G sobre a P4 em branco do pacote de identidade, como as fichas novas do #1: cabeçalho
"REGISTRO 02-X" redatilografado (Special Elite, mesmo tamanho e posição do original), "ÚLTIMO ABRIGO · ARQUIVO" e
"ESCALA DO ABRIGO" da camada original; lamparinas apagadas da 01-A; arquivado = as cinco acesas (01-B) + carimbo.
Saída: $ABRIGO_ID/reg02/02-X_{Inicio,Arquivado,Apenas_Texto}.png"""
import os
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

ID = Path(os.environ.get("ABRIGO_ID", "/tmp/claude-0/abrigo/identidade"))
FONTE = os.environ.get("ABRIGO_FONTES", "/tmp/claude-0/abrigo/fontes") + "/SpecialElite-Regular.ttf"
OUT = ID / "reg03"; OUT.mkdir(exist_ok=True)
TINTA = (26, 23, 18); X0, TAM, PASSO = 226, 75, 70
LAMP = (slice(1480, 1830), slice(1540, 3040)); CARIMBO = (slice(660, 1080), slice(1760, 3010))

FICHAS = {
    "7": [(638, ["LOCAL: Campo de batalha de Gettysburg,", "Pensilvânia, Estados Unidos."]), (898, ["DATA: Setembro de 2020."]),
          (1160, ["FONTE: Celular de Greg Yuelling,", "de dentro do carro."])],
    "6": [(638, ["LOCAL: Pub Tyler's Kiln, Canterbury,", "Inglaterra."]), (898, ["DATA: Agosto a outubro de 2017."]),
          (1160, ["FONTE: Câmeras do pub (dono Allister", "Collins), via Inside Edition."])],
    "5": [(638, ["LOCAL: Zoológico de Amarillo, Texas,", "Estados Unidos."]), (898, ["DATA: 21 de maio de 2022, 1h25."]),
          (1160, ["FONTE: Câmera de segurança do zoológico,", "divulgada pela prefeitura."])],
    "4": [(638, ["LOCAL: Elizabethton, Tennessee,", "Estados Unidos."]), (898, ["DATA: 1º de outubro de 2022."]),
          (1160, ["FONTE: Câmera da casa de Ashley Scott,", "via Kennedy News e Fox News."])],
    "3": [(638, ["LOCAL: Vila Maú, Marapanim (PA).", "Paróquia do Menino Deus."]), (898, ["DATA: 20 de fevereiro de 2022, 3h29."]),
          (1160, ["FONTE: Câmeras de rua da vila,", "cedidas por Marco Barroso ao DOL."])],
    "2": [(638, ["LOCAL: Nashville, Tennessee,", "Estados Unidos."]), (898, ["DATA: 21 de fevereiro de 2021, 23h37."]),
          (1160, ["FONTE: Câmera do quarto, TikTok", "de @joshdean0222."])],
    "1": [(638, ["LOCAL: Green Street, Enfield,", "norte de Londres."]), (898, ["DATA: 1977 a 1979."]),
          (1160, ["FONTE: Fotos de Graham Morris (Daily", "Mirror) e fitas gravadas na casa."])],
}


def camada_texto(letra, blocos):
    orig = cv2.imread(str(ID / "01-A_Apenas_Texto.png"), cv2.IMREAD_UNCHANGED)
    a = orig[..., 3].copy(); a[560:1400] = 0
    hdr = a[230:360, :1900]; xs = np.where((hdr > 40).sum(0) > 0)[0]; ys = np.where((hdr > 40).sum(1) > 0)[0]
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min() + 230, ys.max() + 230
    a[200:400, :1900] = 0
    m = Image.new("L", (orig.shape[1], orig.shape[0]), 0); d = ImageDraw.Draw(m)
    tam = 40
    while ImageFont.truetype(FONTE, tam + 1).getbbox("REGISTRO 01-A")[3] - ImageFont.truetype(FONTE, tam + 1).getbbox("REGISTRO 01-A")[1] <= y1 - y0: tam += 1
    ft = ImageFont.truetype(FONTE, tam); bb = ft.getbbox(f"REGISTRO 03-{letra}")
    d.text((x0 - bb[0], y0 - bb[1]), f"REGISTRO 03-{letra}", font=ft, fill=255)
    ft = ImageFont.truetype(FONTE, TAM)
    for topo, linhas in blocos:
        for k, s in enumerate(linhas):
            y = topo + k * PASSO - ft.getbbox("D")[1]; d.text((X0, y), s, font=ft, fill=255)
            assert X0 + ft.getlength(s) < (1740 if y < 1100 else 2900), s
    a = np.maximum(a, np.asarray(m))
    out = np.zeros_like(orig); out[..., :3] = TINTA[::-1]; out[..., 3] = a
    return out


def sobre(base, cam):
    al = cam[..., 3:4].astype(np.float32) / 255
    return (base * (1 - al) + cam[..., :3] * al).astype(np.uint8)


if __name__ == "__main__":
    p4 = cv2.imread(str(ID / "P4_Ficha_em_Branco.png"), cv2.IMREAD_UNCHANGED)[..., :3]
    ini_a = cv2.imread(str(ID / "01-A_Inicio.jpg")); acesas = cv2.imread(str(ID / "01-B_Arquivado_5_Lamparinas.jpg"))
    carimbo = cv2.imread(str(ID / "01-A_Arquivado_4_Lamparinas.jpg"))
    for letra, blocos in FICHAS.items():
        txt = camada_texto(letra, blocos); cv2.imwrite(str(OUT / f"03-{letra}_Apenas_Texto.png"), txt)
        base = p4.copy(); base[LAMP] = ini_a[LAMP]; ini = sobre(base, txt)
        arq = ini.copy(); arq[LAMP] = acesas[LAMP]; arq[CARIMBO] = carimbo[CARIMBO]
        cv2.imwrite(str(OUT / f"03-{letra}_Inicio.png"), ini); cv2.imwrite(str(OUT / f"03-{letra}_Arquivado.png"), arq)
        print("ok", letra, flush=True)
