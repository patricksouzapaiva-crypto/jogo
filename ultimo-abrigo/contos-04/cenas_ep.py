"""Contos do Abrigo #4 — as cenas do episódio na câmera MULTIPLANO (a mesma do #2, aprovada: "Agora sim ficou lindo").
Imagens do usuário: K00a, K01–K38 (+ capas KC1–KC3), a chegar. Até lá, a K00a é a do #3 (só para a prévia da abertura). Caixas em % (x0, y0, x1, y1), medidas numa grade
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
INTERIOR = {"K00a"}   # completar quando as imagens chegarem


def C(k, mov, foco, efeitos, luzes=(), rig=(), **kw):
    rig = [dict(r, caixa=(max(0, r["caixa"][0] - 1), max(0, r["caixa"][1] - 5), min(100, r["caixa"][2] + 1), r["caixa"][3]))
           if r["tipo"] == "pessoa" and "caixa" in r else r for r in rig]       # pessoa: folga em cima (coque, cabelo)
    if k in INTERIOR: kw.setdefault("fundo", "plano")
    kw.setdefault("cor_nevoa", QUENTE if k in INTERIOR else FRIA)
    kw["forca"] = kw.get("forca", 1.0) * NATURAL
    return dict(png=K + k + ".png", mov=mov, foco=foco, efeitos=tuple(efeitos), luzes=list(luzes), rigidos=list(rig), **kw)


CENAS = {
    # ABERTURA (provisória: a gravura do #3; as caixas valem para ela)
    "K00a": C("K00a", "revela", (45, 50), ("poeira", "nevoa"), [(17, 70), (29, 92)],
              [Q(13, 61, 21, 88, n="andon"), Q(23, 74, 37, 100, n="chaleira"), Q(82, 0, 100, 100, n="shoji")]),
}
