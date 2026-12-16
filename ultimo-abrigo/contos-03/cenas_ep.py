"""Contos do Abrigo #3 — as cenas do episódio na câmera MULTIPLANO (a mesma do #2, aprovada: "Agora sim ficou lindo").
Imagens do usuário (Drive, 16/12): K00a, K01–K38 (+ capas KC1–KC3). Caixas em % (x0, y0, x1, y1), medidas numa grade
sobre cada imagem: P = pessoa (nunca deforma), Q = plano rígido, QV = um objeto em várias caixas.
Neve caindo só nas cenas de fora (dentro de casa: poeira na luz). Interiores: fundo "plano" (shōji não ondula)."""
import os, sys
from pathlib import Path

C3 = Path("/tmp/claude-0/contos3")
os.environ.setdefault("CONTOS_PROF", str(C3 / "prof25d")); os.environ.setdefault("CONTOS_MULTI", str(C3 / "multi"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "contos-02"))
from multiplano import P, Q, QV  # noqa: E402,F401

K = str(C3 / "k") + "/"
NATURAL = 0.65   # usuário (16/12): "faça de forma bem natural" — câmera lenta e contida, como quem olha a gravura
FRIA, QUENTE, NOITE = (215, 210, 205), (200, 185, 165), (205, 195, 185)
INTERIOR = {"K00a", "K02", "K03", "K04", "K05", "K08", "K10", "K11", "K12", "K13", "K14", "K17", "K22", "K23", "K24", "K28", "K33", "K35"}


def C(k, mov, foco, efeitos, luzes=(), rig=(), **kw):
    rig = [dict(r, caixa=(max(0, r["caixa"][0] - 1), max(0, r["caixa"][1] - 5), min(100, r["caixa"][2] + 1), r["caixa"][3]))
           if r["tipo"] == "pessoa" and "caixa" in r else r for r in rig]       # pessoa: folga em cima (coque, cabelo)
    if k in INTERIOR: kw.setdefault("fundo", "plano")
    kw.setdefault("cor_nevoa", QUENTE if k in INTERIOR else FRIA)
    kw["forca"] = kw.get("forca", 1.0) * NATURAL
    return dict(png=K + k + ".png", mov=mov, foco=foco, efeitos=tuple(efeitos), luzes=list(luzes), rigidos=list(rig), **kw)


CENAS = {
    # ABERTURA — a varanda na neve
    "K00a": C("K00a", "revela", (45, 50), ("poeira", "nevoa"), [(17, 70), (29, 92)],
              [Q(13, 61, 21, 88, n="andon"), Q(23, 74, 37, 100, n="chaleira"), Q(82, 0, 100, 100, n="shoji")]),
    # 1. O FUTON DE TOTTORI
    "K01": C("K01", "atravessa", (60, 60), ("neve", "nevoa"), [(34, 55)],
             [Q(0, 10, 58, 88, n="estalagem"), Q(16, 68, 20, 92, n="poste"), Q(85, 0, 100, 85, n="casa_dir")]),
    "K02": C("K02", "revela", (58, 65), ("poeira",), [(49, 62)],
             [P(36, 56, 100, 100, n="mercador"), Q(35, 79, 46, 100, n="trouxa"), Q(46, 52, 53, 73, n="andon")], forca=0.6),
    "K03": C("K03", "grua", (50, 70), ("poeira",), [(45, 47)],
             [Q(7, 55, 93, 100, n="futon"), Q(41, 36, 50, 58, n="andon")], forca=0.6),
    "K04": C("K04", "orbita", (55, 50), ("poeira",), [(10, 26), (44, 31)],
             [P(27, 40, 42, 86, n="velho"), P(51, 20, 70, 92, n="mercador"), Q(23, 64, 52, 97, n="balcão"),
              Q(0, 68, 21, 100, n="futons"), Q(90, 22, 100, 95, n="estante")], forca=0.7),
    "K05": C("K05", "revela", (40, 50), ("poeira",), [(63, 87)],
             [P(13, 22, 58, 90, n="irmãos"), Q(65, 56, 75, 75, n="balde"), Q(73, 68, 81, 82, n="tigela")], forca=0.6),
    "K06": C("K06", "atravessa", (50, 65), ("neve", "nevoa"), [],
             [P(16, 30, 30, 79, n="senhorio"), P(39, 50, 61, 97, n="irmãos"), Q(0, 0, 13, 95, n="batente")]),
    "K07": C("K07", "revela", (38, 75), ("neve", "nevoa"), [],
             [P(17, 62, 57, 90, n="irmãos"), Q(5, 15, 12, 95, n="pilar"), Q(54, 20, 60, 85, n="pilar2")], forca=0.7),
    "K08": C("K08", "orbita", (60, 55), ("poeira",), [(78, 40), (68, 60)],
             [P(42, 32, 65, 92, n="monge"), P(76, 45, 94, 94, n="senhorio"), Q(70, 17, 87, 58, n="kannon"),
              Q(61, 60, 76, 84, n="mesa")], forca=0.7),
    # 2. A MULHER DO PINGENTE DE GELO
    "K09": C("K09", "grua", (40, 60), ("neve", "nevoa"), [(37, 72)],
             [Q(13, 32, 58, 85, n="casa"), Q(5, 28, 16, 80, n="pinheiro"), Q(70, 37, 80, 73, n="pinheiro2")]),
    "K10": C("K10", "revela", (35, 50), ("nevoa",), [(90, 93)],
             [P(27, 11, 42, 94, n="moça"), P(60, 15, 92, 100, n="yosaku"), Q(93, 0, 100, 100, n="pilar")], cor_nevoa=FRIA, forca=0.7),
    "K11": C("K11", "orbita", (50, 55), ("poeira",), [(45, 93)],
             [P(17, 25, 36, 87, n="yosaku"), P(70, 26, 89, 88, n="moça"), Q(38, 0, 50, 84, n="chaleira")], forca=0.7),
    "K12": C("K12", "orbita_inv", (60, 55), ("poeira",), [(46, 86)],
             [P(19, 23, 31, 81, n="yosaku"), P(57, 32, 88, 93, n="moça"), Q(41, 58, 50, 82, n="chaleira")], forca=0.7),
    "K13": C("K13", "revela", (60, 45), ("poeira", "nevoa"), [(59, 91)],
             [Q(10, 68, 50, 100, n="ofurô"), P(50, 19, 63, 79, n="yosaku"), P(63, 18, 82, 100, n="moça"),
              Q(56, 83, 63, 100, n="andon")], forca=0.6),
    "K14": C("K14", "revela", (40, 60), ("poeira", "nevoa"), [],
             [Q(14, 40, 59, 92, n="ofurô"), Q(59, 77, 70, 96, n="balde")], cor_nevoa=FRIA, forca=0.6),
    "K15": C("K15", "revela", (30, 55), ("nevoa",), [],
             [P(20, 40, 32, 92, n="yosaku"), Q(37, 25, 42, 100, n="pilar"), Q(0, 0, 18, 100, n="parede")], forca=0.7),
    # 3. A CASCATA DO FANTASMA
    "K16": C("K16", "grua", (60, 65), ("neve", "nevoa"), [(64, 74)],
             [Q(2, 40, 22, 95, n="pinheiro")]),
    "K17": C("K17", "orbita", (50, 65), ("poeira",), [(49, 82)],
             [P(5, 42, 96, 94, n="mulheres"), Q(46, 35, 53, 70, n="chaleira")], forca=0.5),
    "K18": C("K18", "atravessa", (45, 55), ("neve", "nevoa"), [(74, 81)],
             [P(36, 28, 55, 98, n="okatsu"), P(56, 40, 88, 86, n="mulheres"), Q(29, 10, 33, 98, n="pilar")], forca=0.8),
    "K19": C("K19", "atravessa", (40, 75), ("neve", "nevoa"), [],
             [P(35, 60, 44, 98, n="okatsu"), Q(13, 0, 22, 90, n="cedro"), Q(82, 0, 91, 90, n="cedro2")]),
    "K20": C("K20", "revela", (50, 50), ("neve", "nevoa"), [],
             [P(23, 40, 33, 93, n="okatsu"), Q(67, 32, 90, 68, n="santuário")]),
    "K21": C("K21", "atravessa", (40, 55), ("neve", "nevoa"), [],
             [P(30, 28, 49, 100, n="okatsu"), Q(10, 0, 20, 70, n="tronco"), Q(83, 0, 93, 80, n="tronco2")]),
    "K22": C("K22", "orbita", (50, 60), ("poeira",), [(60, 78)],
             [P(0, 34, 32, 100, n="mulheres_esq"), P(33, 39, 49, 93, n="okatsu"), P(65, 43, 100, 100, n="mulheres_dir"),
              Q(56, 37, 63, 58, n="chaleira")], forca=0.5),
    "K23": C("K23", "revela", (40, 70), ("poeira",), [(88, 40)],
             [Q(9, 40, 74, 100, n="casaco")], forca=0.6),
    # 4. OS SEIS JIZŌ DE CHAPÉU DE PALHA
    "K24": C("K24", "orbita", (50, 50), ("poeira",), [(51, 89)],
             [P(22, 22, 48, 82, n="velho"), P(53, 22, 72, 82, n="velha"), Q(74, 56, 92, 84, n="chapéus"),
              Q(46, 70, 55, 86, n="chaleira")], forca=0.7),
    "K25": C("K25", "atravessa", (40, 60), ("neve",), [],
             [P(31, 33, 44, 95, n="velho"), P(49, 46, 95, 92, n="multidão"), Q(0, 10, 28, 95, n="barraca")], forca=0.7),
    "K26": C("K26", "revela", (60, 60), ("neve", "nevoa"), [],
             [P(19, 24, 37, 97, n="velho"), Q(44, 47, 91, 95, n="jizos")]),
    "K27": C("K27", "orbita_inv", (55, 55), ("neve",), [],
             [Q(7, 40, 55, 96, n="jizos"), P(56, 13, 84, 98, n="velho")], forca=0.6),
    "K28": C("K28", "orbita", (50, 55), ("poeira",), [(51, 92)],
             [P(20, 21, 45, 86, n="velho"), P(54, 21, 75, 87, n="velha"), Q(45, 72, 55, 88, n="chaleira")], forca=0.7),
    "K29": C("K29", "atravessa", (40, 75), ("neve", "nevoa"), [(68, 62)],
             [P(17, 70, 50, 94, n="jizos"), Q(56, 30, 93, 68, n="casa")]),
    "K30": C("K30", "revela", (45, 65), ("nevoa",), [],
             [P(29, 34, 41, 90, n="velha"), Q(45, 55, 79, 96, n="presentes"), Q(20, 20, 24, 92, n="pilar")], forca=0.7),
    "K31": C("K31", "revela", (70, 70), ("neve", "nevoa"), [],
             [Q(51, 49, 98, 98, n="jizos"), Q(0, 0, 25, 85, n="pinheiro")], forca=0.8),
    # 5. A MÃE QUE COMPRAVA DOCES
    "K32": C("K32", "atravessa", (45, 60), ("neve", "nevoa"), [(37, 62)],
             [Q(0, 0, 57, 92, n="casas"), Q(85, 10, 100, 95, n="pinheiro")]),
    "K33": C("K33", "orbita", (55, 45), ("neve",), [(23, 17), (62, 47)],
             [P(23, 20, 44, 90, n="vendedor"), P(53, 20, 73, 96, n="mãe"), Q(20, 5, 27, 29, n="lanterna"),
              Q(0, 0, 17, 100, n="parede")], forca=0.6),
    "K34": C("K34", "atravessa", (55, 60), ("neve", "nevoa"), [(20, 32)],
             [P(19, 39, 27, 88, n="vendedor"), P(60, 45, 70, 98, n="mãe"), Q(0, 0, 18, 95, n="casas"),
              Q(75, 25, 100, 90, n="casas_dir")]),
    "K35": C("K35", "orbita", (55, 45), ("neve",), [(42, 22)],
             [P(33, 21, 56, 98, n="vendedor"), P(56, 26, 72, 98, n="mãe"), Q(0, 0, 15, 100, n="parede")], forca=0.6),
    "K36": C("K36", "revela", (60, 55), ("neve", "nevoa"), [(21, 68)],
             [P(11, 24, 20, 86, n="vendedor"), Q(21, 30, 33, 92, n="lanterna_pedra"), P(60, 40, 69, 90, n="mãe"),
              Q(74, 40, 90, 92, n="túmulo")]),
    "K37": C("K37", "orbita", (50, 55), ("neve", "nevoa"), [(38, 54), (73, 53)],
             [Q(4, 30, 23, 97, n="lanterna_pedra"), P(30, 30, 42, 75, n="monge"), P(43, 31, 61, 84, n="abade"),
              P(61, 48, 75, 92, n="vendedor"), P(76, 32, 84, 80, n="monge2"), Q(85, 57, 98, 98, n="túmulo")], forca=0.5),
    "K38": C("K38", "grua", (60, 60), ("nevoa",), [],
             [P(50, 32, 72, 98, n="menino_monge"), Q(5, 49, 15, 92, n="lanterna")], forca=0.6),
}
