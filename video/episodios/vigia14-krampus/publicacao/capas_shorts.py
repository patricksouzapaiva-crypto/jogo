"""Capas (1080×1920) dos Shorts do Krampus (30/11). Mesmo desenho das capas dos Shorts de 30/11 (painel/ferramentas/
capas_shorts_30nov.py): gancho no topo, um quadro do episódio embaixo, selo. Uso: python3 capas_shorts.py SAIDA_DIR"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "painel" / "ferramentas"))
from capas_shorts_30nov import quadro, fundo, capa, VERM

V = "/tmp/claude-0/kr/Krampus_rascunho1.mp4"; F = (0.0, 1.0, 0.0, 1.0)
CAPAS = [("kr1_caixa", 24.0, 0.50, ["23 CARTÕES.", "UM É DE HOJE."]),
         ("kr2_panfleto", 110.0, 0.74, ["HOMEM NÃO", "TEM CASCO."]),
         ("kr3_corrida", 378.0, 0.45, ["ELE ME", "RECONHECEU."]),
         ("kr4_tres_vezes", 484.0, 0.45, ["UMA BOTA.", "UM CASCO."]),
         ("kr5_verao", 600.0, 0.68, ["ESTE ANO", "ELE VEM AQUI."])]

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for nome, t, cx, linhas in CAPAS:
    img = quadro(V, t, str(out / f"_{nome}_quadro.jpg"))
    capa(fundo(img, F, cx), linhas, VERM, "KRAMPUS", str(out / f"capa_{nome}.jpg"))
