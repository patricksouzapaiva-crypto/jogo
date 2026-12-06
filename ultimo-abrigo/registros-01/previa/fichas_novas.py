"""Fichas dos três casos novos da v2 (C = Cork, D = Kentucky, F = Manchester), feitas sobre a P4 em branco do pacote
de identidade, com a mesma fonte de máquina de escrever das fichas originais (Special Elite) e as mesmas posições:
cabeçalho e "ESCALA DO ABRIGO" vêm da camada de texto original; as lamparinas apagadas/acesas e o carimbo vêm das
fichas originais (a área das lamparinas é idêntica em todas). Saída: $ABRIGO_ID/novas/01-X_{Inicio,Arquivado}.png
e 01-X_Apenas_Texto.png."""
import os
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

ID = Path(os.environ.get("ABRIGO_ID", "/tmp/claude-0/abrigo/identidade"))
FONTE = os.environ.get("ABRIGO_FONTES", "/tmp/claude-0/abrigo/fontes") + "/SpecialElite-Regular.ttf"
OUT = ID / "novas"; OUT.mkdir(exist_ok=True)
TINTA = (26, 23, 18)                      # RGB medido na camada de texto original
X0, TAM, PASSO = 226, 75, 70              # margem, corpo e entrelinha medidos nas fichas originais
LAMP = (slice(1480, 1830), slice(1540, 3040))
CARIMBO = (slice(660, 1080), slice(1760, 3010))

NOVAS = {
    "C": dict(lamp=3, blocos=[(638, ["LOCAL: Escola Deerpark CBS,", "Cork, Irlanda."]),
                              (898, ["DATA: 1º de outubro de 2017."]),
                              (1160, ["FONTE: Câmera de segurança,", "postada pela própria escola."])]),
    "D": dict(lamp=4, blocos=[(638, ["LOCAL: Morehead, Kentucky,", "Estados Unidos."]),
                              (898, ["DATA: Julho de 2022."]),
                              (1160, ["FONTE: Câmera de segurança,", "postada no Facebook por um homem da região."])]),
    "F": dict(lamp=4, blocos=[(638, ["LOCAL: Castlefield House,", "Liverpool Road, Manchester."]),
                              (898, ["DATA: 1º de novembro de 2012."]),
                              (1160, ["FONTE: Câmeras de segurança", "do escritório (vídeo de 2012)."])]),
}
ACESAS = {3: "01-C_Arquivado_3_Lamparinas.jpg", 4: "01-A_Arquivado_4_Lamparinas.jpg",
          5: "01-B_Arquivado_5_Lamparinas.jpg", 2: "01-D_Arquivado_2_Lamparinas.jpg"}
ORIG = {"C": "01-C_Arquivado_3_Lamparinas.jpg", "D": "01-D_Arquivado_2_Lamparinas.jpg",
        "F": "01-F_Arquivado_4_Lamparinas.jpg"}


def camada_texto(letra, blocos):
    orig = cv2.imread(str(ID / f"01-{letra}_Apenas_Texto.png"), cv2.IMREAD_UNCHANGED)
    a = orig[..., 3].copy(); a[560:1400] = 0                 # fica só o cabeçalho e "ESCALA DO ABRIGO"
    m = Image.new("L", (orig.shape[1], orig.shape[0]), 0); d = ImageDraw.Draw(m)
    ft = ImageFont.truetype(FONTE, TAM)
    for topo, linhas in blocos:
        for k, s in enumerate(linhas):
            y = topo + k * PASSO - ft.getbbox("D")[1]           # o topo das maiúsculas cai onde caía no original
            d.text((X0, y), s, font=ft, fill=255)
            lim = 1740 if y < 1100 else 2900                     # na altura do carimbo não pode invadir a área dele
            assert X0 + ft.getlength(s) < lim, s
    a = np.maximum(a, np.asarray(m))
    out = np.zeros_like(orig); out[..., :3] = TINTA[::-1]; out[..., 3] = a
    return out


def sobre(base, cam):
    al = cam[..., 3:4].astype(np.float32) / 255
    return (base * (1 - al) + cam[..., :3] * al).astype(np.uint8)


def main():
    p4 = cv2.imread(str(ID / "P4_Ficha_em_Branco.png"), cv2.IMREAD_UNCHANGED)
    inicio_a = cv2.imread(str(ID / "01-A_Inicio.jpg"))
    for letra, cfg in NOVAS.items():
        txt = camada_texto(letra, cfg["blocos"]); cv2.imwrite(str(OUT / f"01-{letra}_Apenas_Texto.png"), txt)
        base = p4[..., :3].copy() if p4.ndim == 3 else cv2.cvtColor(p4, cv2.COLOR_GRAY2BGR); base[LAMP] = inicio_a[LAMP]   # lamparinas apagadas
        ini = sobre(base, txt)
        arq = ini.copy()
        arq[LAMP] = cv2.imread(str(ID / ACESAS[cfg["lamp"]]))[LAMP]
        arq[CARIMBO] = cv2.imread(str(ID / ORIG[letra]))[CARIMBO]
        for nome, img in (("Inicio", ini), ("Arquivado", arq)):
            cv2.imwrite(str(OUT / f"01-{letra}_{nome}.png"), img)
        print("ok", letra, flush=True)


if __name__ == "__main__":
    main()
