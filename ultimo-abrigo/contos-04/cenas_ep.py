"""Contos do Abrigo #4 — as cenas do episódio na câmera MULTIPLANO (a mesma do #2, aprovada: "Agora sim ficou lindo").
Imagens do usuário (Drive, 23/12): K01–K38 + capas KC1–KC3, 1344×756, ampliadas 2× (ampliar.py). A K00a é a varanda do #3
(abertura aprovada, 22/12). Caixas medidas numa grade de 10% sobre cada imagem (23/12). Caixas em % (x0, y0, x1, y1), medidas numa grade
sobre cada imagem: P = pessoa (nunca deforma), Q = plano rígido, QV = um objeto em várias caixas.
Neve caindo só nas cenas de fora (dentro de casa: poeira na luz). Interiores: fundo "plano" (shōji não ondula)."""
import os, sys
from pathlib import Path

C3 = Path("/tmp/claude-0/contos4")
os.environ.setdefault("CONTOS_PROF", str(C3 / "prof25d")); os.environ.setdefault("CONTOS_MULTI", str(C3 / "multi"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "contos-02"))
from multiplano import P, Q, QV  # noqa: E402,F401

K = str(C3 / "k") + "/"
NATURAL = 0.65   # usuário (16/12): "faça de forma bem natural" — câmera lenta e contida, como quem olha a gravura
FRIA, QUENTE, NOITE = (215, 210, 205), (200, 185, 165), (205, 195, 185)
PLANA = True                       # a gravura inteira como um plano (sem recorte de pessoas → sem sombra fantasma)
PLANA_FORCA = {"atravessa": 0.45, "revela": 0.8, "grua": 0.8, "orbita": 0.8, "orbita_inv": 0.8}
INTERIOR = {"K00a", "K04", "K09", "K17", "K18", "K19", "K22", "K23", "K24", "K25", "K27", "K28", "K29", "K30", "K34", "K35", "K36"}


def C(k, mov, foco, efeitos, luzes=(), rig=(), **kw):
    rig = [dict(r, caixa=(max(0, r["caixa"][0] - 1), max(0, r["caixa"][1] - 5), min(100, r["caixa"][2] + 1), r["caixa"][3]))
           if r["tipo"] == "pessoa" and "caixa" in r else r for r in rig]       # pessoa: folga em cima (coque, cabelo)
    if k in INTERIOR: kw.setdefault("fundo", "plano")
    kw.setdefault("cor_nevoa", QUENTE if k in INTERIOR else FRIA)
    kw["forca"] = kw.get("forca", 1.0) * NATURAL
    if PLANA:                                                   # usuário (23/12): "sombras e erros" nos recortes 2.5D
        kw["plana"] = True; kw["forca"] = NATURAL * PLANA_FORCA.get(mov, 1.0); rig = []
    return dict(png=K + k + ".png", mov=mov, foco=foco, efeitos=tuple(efeitos), luzes=list(luzes), rigidos=list(rig), **kw)


CENAS = {
    # ABERTURA — a varanda na neve (a gravura do #3)
    "K00a": C("K00a", "revela", (45, 50), ("poeira", "nevoa"), [(17, 70), (29, 92)],
              [Q(13, 61, 21, 88, n="andon"), Q(23, 74, 37, 100, n="chaleira"), Q(82, 0, 100, 100, n="shoji")]),
    # 1. OS NAMAHAGE E OS 999 DEGRAUS
    "K01": C("K01", "atravessa", (55, 55), ("neve", "nevoa"), [],
             [Q(9, 46, 40, 62, n="aldeia"), Q(18, 74, 38, 93, n="casa_baixa")]),
    "K02": C("K02", "revela", (60, 55), ("neve", "nevoa"), [],
             [P(33, 44, 100, 93, n="oni"), Q(58, 6, 94, 48, n="barco"), Q(14, 16, 52, 52, n="onda")], forca=0.6),
    "K03": C("K03", "revela", (50, 60), ("neve", "nevoa"), [(22, 62), (83, 64)],
             [P(36, 37, 66, 99, n="oni"), Q(0, 10, 36, 86, n="casa_esq"), Q(64, 8, 100, 88, n="casa_dir")], forca=0.7),
    "K04": C("K04", "orbita", (55, 55), ("poeira",), [(46, 85)],
             [P(8, 40, 30, 98, n="velho"), P(55, 28, 100, 100, n="oni"), Q(36, 62, 70, 93, n="irori")], forca=0.6),
    "K05": C("K05", "atravessa", (55, 50), ("neve", "nevoa"), [],
             [P(42, 15, 84, 95, n="oni"), Q(5, 0, 19, 80, n="cedro")], forca=0.7),
    "K06": C("K06", "revela", (45, 60), ("neve", "nevoa"), [],
             [P(18, 48, 38, 92, n="homem"), Q(38, 42, 52, 84, n="rocha"), P(66, 28, 78, 52, n="oni")], forca=0.7),
    "K07": C("K07", "revela", (35, 55), ("neve", "nevoa"), [],
             [P(12, 30, 46, 95, n="oni")], forca=0.7),
    "K08": C("K08", "grua", (55, 50), ("neve", "nevoa"), [],
             [Q(56, 26, 73, 48, n="santuario"), Q(80, 0, 95, 100, n="cedro")]),
    "K09": C("K09", "orbita", (50, 55), ("poeira",), [(30, 78), (20, 30)],
             [P(8, 46, 52, 92, n="familia"), P(46, 18, 90, 82, n="namahage"), Q(0, 46, 12, 75, n="mesa")], forca=0.6),
    # 2. AS RAPOSAS DE ŌJI
    "K10": C("K10", "revela", (50, 50), ("neve", "nevoa"), [],
             [Q(30, 20, 72, 78, n="enoki")]),
    "K11": C("K11", "revela", (45, 55), ("neve", "nevoa"), [(37, 60), (66, 60), (72, 46)],
             [Q(42, 22, 72, 82, n="torii"), Q(20, 52, 33, 94, n="raposa_esq"), Q(72, 54, 84, 94, n="raposa_dir"),
              Q(23, 8, 52, 40, n="santuario")]),
    "K12": C("K12", "atravessa", (50, 55), ("neve", "nevoa"), [],
             [P(10, 55, 32, 98, n="pai_filho"), Q(0, 13, 22, 92, n="palheiro"), P(35, 45, 95, 95, n="raposas")], forca=0.6),
    "K13": C("K13", "orbita", (45, 60), ("neve", "nevoa"), [],
             [Q(15, 0, 50, 58, n="enoki"), P(5, 58, 85, 95, n="raposas")], forca=0.5),
    "K14": C("K14", "grua", (60, 50), ("neve", "nevoa"), [(73, 30)],
             [Q(68, 24, 78, 34, n="santuario"), Q(12, 60, 25, 100, n="pinheiro")]),
    "K15": C("K15", "revela", (35, 55), ("neve", "nevoa"), [(38, 66)],
             [P(22, 30, 40, 97, n="velho"), Q(48, 18, 80, 62, n="enoki")], forca=0.7),
    # 3. O FOGO DA ÚLTIMA NOITE
    "K16": C("K16", "grua", (55, 60), ("neve", "nevoa"), [(54, 67)],
             [Q(8, 22, 70, 90, n="casa"), Q(5, 12, 22, 95, n="pinheiro")]),
    "K17": C("K17", "orbita", (50, 60), ("poeira",), [(48, 78)],
             [P(20, 35, 48, 85, n="sogra"), P(57, 18, 80, 82, n="noiva"), Q(44, 38, 53, 62, n="chaleira"),
              Q(29, 70, 66, 100, n="irori")], forca=0.6),
    "K18": C("K18", "revela", (50, 55), ("poeira",), [(43, 82)],
             [P(53, 20, 84, 82, n="noiva"), Q(37, 48, 50, 70, n="chaleira"), Q(24, 72, 68, 100, n="irori")], forca=0.6),
    "K19": C("K19", "revela", (50, 60), ("poeira",), [],
             [P(56, 30, 72, 82, n="noiva"), Q(15, 62, 75, 100, n="irori")], forca=0.6),
    "K20": C("K20", "atravessa", (55, 55), ("neve", "nevoa"), [(58, 27)],
             [P(18, 26, 40, 100, n="noiva"), P(54, 24, 68, 80, n="homem")], forca=0.7),
    "K21": C("K21", "revela", (50, 55), ("neve", "nevoa"), [(48, 36)],
             [P(22, 28, 46, 95, n="noiva"), P(52, 4, 82, 95, n="homem")], forca=0.6),
    "K22": C("K22", "orbita", (50, 55), ("poeira",), [(46, 28)],
             [P(48, 22, 70, 90, n="noiva"), Q(19, 54, 52, 94, n="caixao"), Q(7, 0, 13, 100, n="pilar")], forca=0.6),
    "K23": C("K23", "revela", (40, 60), ("poeira",), [(30, 63)],
             [P(17, 26, 52, 55, n="velho"), P(50, 30, 77, 96, n="mulheres"), Q(15, 48, 56, 98, n="caixao")], forca=0.6),
    "K24": C("K24", "orbita", (50, 55), ("poeira",), [(48, 92)],
             [P(14, 15, 46, 96, n="sogra"), P(54, 20, 88, 92, n="noiva"), Q(41, 56, 53, 80, n="chaleira"),
              P(78, 26, 98, 58, n="familia")], forca=0.6),
    # 4. O HÓSPEDE DA ÚLTIMA NOITE
    "K25": C("K25", "orbita", (50, 55), ("poeira",), [(50, 85), (35, 74)],
             [P(15, 15, 48, 78, n="velho"), P(56, 14, 80, 78, n="velha"), Q(45, 40, 58, 62, n="panela"),
              Q(28, 72, 64, 98, n="irori")], forca=0.6),
    "K26": C("K26", "revela", (55, 55), ("neve", "nevoa"), [(78, 48)],
             [P(14, 20, 32, 78, n="casal"), P(38, 23, 60, 96, n="viajante"), Q(0, 0, 14, 85, n="janela"),
              Q(68, 24, 90, 58, n="casa_rica")], forca=0.6),
    "K27": C("K27", "orbita", (45, 55), ("poeira",), [(50, 84), (61, 22)],
             [P(15, 22, 46, 100, n="viajante"), P(45, 20, 63, 82, n="velha"), P(65, 24, 96, 95, n="velho"),
              Q(36, 80, 66, 100, n="irori")], forca=0.5),
    "K28": C("K28", "revela", (50, 60), ("poeira",), [(52, 87)],
             [P(20, 40, 52, 82, n="casal"), P(60, 55, 96, 82, n="viajante"), Q(38, 75, 70, 98, n="irori")], forca=0.6),
    "K29": C("K29", "revela", (45, 60), ("poeira",), [(45, 59)],
             [P(17, 20, 44, 70, n="casal"), P(30, 58, 80, 95, n="dourado"), Q(40, 38, 52, 62, n="chaleira")], forca=0.6),
    "K30": C("K30", "revela", (45, 60), ("poeira",), [],
             [P(19, 24, 48, 75, n="casal"), P(27, 58, 85, 98, n="dourado")], forca=0.6),
    "K31": C("K31", "grua", (40, 60), ("neve", "nevoa"), [],
             [Q(5, 6, 65, 88, n="casa"), Q(57, 56, 69, 84, n="altar")]),
    # 5. OS TOSHIDON
    "K32": C("K32", "atravessa", (50, 55), ("nevoa",), [],
             [Q(8, 48, 37, 70, n="aldeia"), Q(25, 10, 62, 60, n="penhasco")]),
    "K33": C("K33", "revela", (45, 45), ("nevoa",), [],
             [P(25, 4, 76, 82, n="toshidon")], forca=0.6),
    "K34": C("K34", "revela", (55, 55), ("poeira",), [(25, 52)],
             [P(34, 38, 72, 82, n="criancas"), P(65, 24, 90, 80, n="mae"), Q(22, 40, 29, 70, n="andon")], forca=0.6),
    "K35": C("K35", "orbita", (55, 55), ("poeira",), [(36, 40)],
             [P(13, 52, 43, 95, n="mae_criancas"), P(38, 10, 95, 98, n="toshidon")], forca=0.5),
    "K36": C("K36", "revela", (50, 55), ("poeira",), [(37, 45)],
             [P(10, 5, 46, 95, n="toshidon"), P(33, 55, 58, 95, n="menino"), Q(33, 48, 52, 70, n="mochi"),
              P(52, 30, 90, 93, n="familia")], forca=0.5),
    "K37": C("K37", "atravessa", (50, 55), ("neve", "nevoa"), [(76, 58)],
             [P(21, 36, 54, 90, n="pai_filho"), P(60, 26, 77, 82, n="toshidon"), Q(0, 0, 24, 90, n="casa")], forca=0.7),
    "K38": C("K38", "grua", (55, 55), ("nevoa",), [],
             [P(13, 58, 65, 95, n="pessoas"), Q(66, 30, 95, 72, n="barcos"), Q(40, 42, 52, 60, n="santuario")], forca=0.6),
}
