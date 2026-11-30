"""Capas (1080×1920) dos Shorts do Krampus (30/11). Mesmo desenho das capas dos Shorts de 30/11 (painel/ferramentas/
capas_shorts_30nov.py): gancho no topo, um quadro do episódio embaixo, selo. Uso: python3 capas_shorts.py SAIDA_DIR"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "painel" / "ferramentas"))
from capas_shorts_30nov import quadro, fundo, capa, VERM

V = "/tmp/claude-0/kr/Krampus_rascunho1.mp4"; F = (0.0, 1.0, 0.0, 1.0)
CAPAS = [("kr1_caixa", 24.0, 0.50, ["23 CARTÕES.", "UM É DE HOJE."]),            # cartão antigo do Krampus
         ("kr2_panfleto", 535.0, 0.50, ["HOMEM NÃO", "TEM CASCO."]),            # o cartão de perto: o casco e o pé (a máscara na fumaça foi recusada)
         ("kr3_corrida", 355.0, 0.50, ["ELE ME", "RECONHECEU."]),               # a corrida: os fantasiados na fumaça, a multidão atrás (a máscara de perto foi recusada)
         ("kr4_tres_vezes", 412.0, 0.66, ["BATERAM", "3 VEZES."]),              # ele na neve, no portão
         ("kr5_verao", 230.0, 0.50, ["ESTE ANO", "ELE VEM AQUI."])]             # cartão: ele levando as crianças
# 30/11, usuário: "pras capas, as ilustrações do Krampus, as pessoas fantasiadas e aquele dele na neve são as melhores"

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for nome, t, cx, linhas in CAPAS:
    img = quadro(V, t, str(out / f"_{nome}_quadro.jpg"))
    capa(fundo(img, F, cx), linhas, VERM, "KRAMPUS", str(out / f"capa_{nome}.jpg"))
