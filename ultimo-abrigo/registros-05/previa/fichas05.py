"""Fichas 05-1..7 (Registros 05; 05-4 e 05-3 com o carimbo EM ABERTO) sobre a P4 em branco do pacote de identidade, como as fichas novas do #1: cabeçalho
"REGISTRO 02-X" redatilografado (Special Elite, mesmo tamanho e posição do original), "ÚLTIMO ABRIGO · ARQUIVO" e
"ESCALA DO ABRIGO" da camada original; lamparinas apagadas da 01-A; arquivado = as cinco acesas (01-B) + carimbo.
Saída: $ABRIGO_ID/reg02/02-X_{Inicio,Arquivado,Apenas_Texto}.png"""
import os
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

ID = Path(os.environ.get("ABRIGO_ID", "/tmp/claude-0/abrigo/identidade"))
FONTE = os.environ.get("ABRIGO_FONTES", "/tmp/claude-0/abrigo/fontes") + "/SpecialElite-Regular.ttf"
OUT = ID / "reg05"; OUT.mkdir(exist_ok=True)
TINTA = (26, 23, 18); X0, TAM, PASSO = 226, 75, 70
LAMP = (slice(1480, 1830), slice(1540, 3040)); CARIMBO = (slice(660, 1080), slice(1760, 3010))

FICHAS = {
    "7": [(638, ["LOCAL: Quarto das filhas de Ashley,", "DeSoto County, Mississippi."]), (898, ["DATA: Dezembro de 2019."]),
          (1160, ["FONTE: Câmera Ring do quarto,", "via NBC News."])],
    "6": [(638, ["LOCAL: Casa da família Robinson,", "Wichita, Kansas (EUA)."]), (898, ["DATA: 8 de maio de 2020, 2h30."]),
          (1160, ["FONTE: Câmeras Ring da casa,", "via KTNV e KSHB."])],
    "5": [(638, ["LOCAL: Quarto de um casal, San", "Bernardino, Califórnia."]), (898, ["DATA: Fevereiro de 2022, madrugada."]),
          (1160, ["FONTE: Câmera do quarto, divulgada", "pela polícia de San Bernardino."])],
    "4": [(638, ["LOCAL: Bar Ugly Tuna Saloona,", "Columbus, Ohio (EUA)."]), (898, ["DATA: 1º de abril de 2006, 1h55."]),
          (1160, ["FONTE: Câmeras do prédio, divulgadas", "pela polícia de Columbus."])],
    "3": [(638, ["LOCAL: Aeroporto de Varna,", "Bulgária."]), (898, ["DATA: 8 de julho de 2014, manhã."]),
          (1160, ["FONTE: Câmeras do aeroporto", "de Varna."])],
    "2": [(638, ["LOCAL: Elevador do Hotel Cecil,", "Los Angeles, Califórnia."]), (898, ["DATA: Fim de janeiro de 2013."]),
          (1160, ["FONTE: Câmera do elevador, divulgada", "pela polícia de Los Angeles."])],
    "1": [(638, ["LOCAL: Casa da família Michel,", "Klingenberg, Alemanha."]), (898, ["DATA: Set. de 1975 a jul. de 1976."]),
          (1160, ["FONTE: Fitas das sessões, ouvidas", "no tribunal de Aschaffenburg."])],
}
EM_ABERTO = {"4", "3"}


def camada_texto(letra, blocos):
    orig = cv2.imread(str(ID / "01-A_Apenas_Texto.png"), cv2.IMREAD_UNCHANGED)
    a = orig[..., 3].copy(); a[560:1400] = 0
    hdr = a[230:360, :1900]; xs = np.where((hdr > 40).sum(0) > 0)[0]; ys = np.where((hdr > 40).sum(1) > 0)[0]
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min() + 230, ys.max() + 230
    a[200:400, :1900] = 0
    m = Image.new("L", (orig.shape[1], orig.shape[0]), 0); d = ImageDraw.Draw(m)
    tam = 40
    while ImageFont.truetype(FONTE, tam + 1).getbbox("REGISTRO 01-A")[3] - ImageFont.truetype(FONTE, tam + 1).getbbox("REGISTRO 01-A")[1] <= y1 - y0: tam += 1
    ft = ImageFont.truetype(FONTE, tam); bb = ft.getbbox(f"REGISTRO 05-{letra}")
    d.text((x0 - bb[0], y0 - bb[1]), f"REGISTRO 05-{letra}", font=ft, fill=255)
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
    aberto = cv2.imread(str(OUT / "carimbo_em_aberto.png"))
    for letra, blocos in FICHAS.items():
        txt = camada_texto(letra, blocos); cv2.imwrite(str(OUT / f"05-{letra}_Apenas_Texto.png"), txt)
        base = p4.copy(); base[LAMP] = ini_a[LAMP]; ini = sobre(base, txt)
        arq = ini.copy(); arq[LAMP] = acesas[LAMP]; arq[CARIMBO] = aberto if letra in EM_ABERTO else carimbo[CARIMBO]
        cv2.imwrite(str(OUT / f"05-{letra}_Inicio.png"), ini); cv2.imwrite(str(OUT / f"05-{letra}_Arquivado.png"), arq)
        print("ok", letra, flush=True)
