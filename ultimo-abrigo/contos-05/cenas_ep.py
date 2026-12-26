"""Contos do Abrigo #5 — as cenas do episódio na câmera PLANA do #4 (aprovada; sem recorte 2.5D, sem sombra fantasma).
Imagens do usuário (Drive, 26/12): K00a, K00b, K01–K39 + capas KC1–KC3, 1672×941, ampliadas 2× (ampliar.py).
No modo plano só valem movimento, foco e efeitos; chuva nas cenas de fora, poeira na luz dentro de casa.
Histórico do #4: Caixas medidas numa grade de 10% sobre cada imagem (23/12). Caixas em % (x0, y0, x1, y1), medidas numa grade
sobre cada imagem: P = pessoa (nunca deforma), Q = plano rígido, QV = um objeto em várias caixas.
Neve caindo só nas cenas de fora (dentro de casa: poeira na luz). Interiores: fundo "plano" (shōji não ondula)."""
import os, sys
from pathlib import Path

C3 = Path("/tmp/claude-0/contos5")
os.environ.setdefault("CONTOS_PROF", str(C3 / "prof25d")); os.environ.setdefault("CONTOS_MULTI", str(C3 / "multi"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "contos-02"))
from multiplano import P, Q, QV  # noqa: E402,F401

K = str(C3 / "k") + "/"
NATURAL = 0.65   # usuário (16/12): "faça de forma bem natural" — câmera lenta e contida, como quem olha a gravura
FRIA, QUENTE, NOITE = (215, 210, 205), (200, 185, 165), (205, 195, 185)
PLANA = True                       # a gravura inteira como um plano (sem recorte de pessoas → sem sombra fantasma)
PLANA_FORCA = {"atravessa": 0.45, "revela": 0.8, "grua": 0.8, "orbita": 0.8, "orbita_inv": 0.8}
INTERIOR = {"K10", "K15", "K17", "K18", "K19", "K20", "K29", "K30", "K31", "K32", "K34", "K36", "K37", "K39"}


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
    # ABERTURA — o depósito e a varanda na chuva
    "K00a": C("K00a", "revela", (50, 55), ('chuva', 'nevoa')),
    "K00b": C("K00b", "revela", (60, 50), ('chuva', 'nevoa')),
    # 1. OS TSUKUMOGAMI
    "K01": C("K01", "atravessa", (55, 55), ('chuva', 'nevoa')),
    "K02": C("K02", "revela", (45, 60), ('chuva', 'nevoa')),
    "K03": C("K03", "orbita", (50, 60), ('chuva', 'nevoa')),
    "K04": C("K04", "revela", (55, 60), ('chuva', 'nevoa')),
    "K05": C("K05", "atravessa", (50, 60), ('chuva', 'nevoa')),
    "K06": C("K06", "revela", (40, 55), ('nevoa',)),
    "K07": C("K07", "grua", (50, 55), ('nevoa',)),
    # 2. O ESPELHO E O SINO
    "K08": C("K08", "grua", (55, 50), ('chuva', 'nevoa')),
    "K09": C("K09", "revela", (60, 60), ('chuva', 'nevoa')),
    "K10": C("K10", "orbita", (45, 55), ('poeira',)),
    "K11": C("K11", "revela", (40, 60), ('chuva', 'nevoa')),
    "K12": C("K12", "atravessa", (40, 55), ('nevoa',)),
    "K13": C("K13", "revela", (65, 50), ('chuva', 'nevoa')),
    "K14": C("K14", "grua", (45, 55), ('nevoa',)),
    "K15": C("K15", "revela", (65, 55), ('poeira',)),
    # 3. O QUIMONO DAS MANGAS LONGAS
    "K16": C("K16", "atravessa", (55, 55), ('chuva', 'nevoa')),
    "K17": C("K17", "revela", (35, 55), ('poeira',)),
    "K18": C("K18", "orbita", (45, 60), ('poeira',)),
    "K19": C("K19", "revela", (55, 55), ('poeira',)),
    "K20": C("K20", "revela", (40, 50), ('poeira',)),
    "K21": C("K21", "revela", (50, 60), ('chuva', 'nevoa')),
    "K22": C("K22", "grua", (55, 40), ('chuva', 'nevoa')),
    "K23": C("K23", "atravessa", (55, 45), ('nevoa',)),
    "K24": C("K24", "grua", (50, 55), ('chuva', 'nevoa')),
    # 4. A PINTURA DE KWASHIN KOJI
    "K25": C("K25", "revela", (65, 50), ('chuva', 'nevoa')),
    "K26": C("K26", "revela", (35, 40), ('chuva', 'nevoa')),
    "K27": C("K27", "revela", (45, 45), ('chuva', 'nevoa')),
    "K28": C("K28", "atravessa", (55, 55), ('nevoa',)),
    "K29": C("K29", "revela", (45, 60), ('poeira',)),
    "K30": C("K30", "orbita", (55, 55), ('poeira',)),
    "K31": C("K31", "revela", (50, 60), ('poeira',)),
    "K32": C("K32", "revela", (40, 45), ('poeira',)),
    # 5. AS SANDÁLIAS QUE CANTAVAM
    "K33": C("K33", "grua", (50, 55), ('chuva', 'nevoa')),
    "K34": C("K34", "revela", (70, 60), ('poeira',)),
    "K35": C("K35", "revela", (30, 55), ('chuva', 'nevoa')),
    "K36": C("K36", "orbita", (35, 55), ('poeira',)),
    "K37": C("K37", "revela", (50, 60), ('poeira',)),
    "K38": C("K38", "atravessa", (50, 60), ('nevoa',)),
    "K39": C("K39", "revela", (65, 50), ('poeira',)),
}
