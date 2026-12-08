"""Contos do Abrigo #2 — as 38 cenas do episódio na câmera multiplano (08/12, aprovada: "Agora sim ficou lindo").
Cada ilustração: movimento, foco, efeitos, luzes (lanternas/velas que tremulam) e os objetos RÍGIDOS (caixas em %
x0,y0,x1,y1): P = pessoa (nunca deforma, profundidade constante), Q = plano rígido (edifício, móvel, árvore),
QV = um objeto em várias caixas. As caixas de K01, K07, K22, K23, K29 e K30 são as do teste aprovado.
K37/K38 não entram: o fecho aprovado (06/12) é a sala das cem velas (fecho/), não as duas gravuras."""
from multiplano import K, P, Q, QV, CENAS_TESTE

_T = {c["png"].split("/")[-1][:-4]: c for c in CENAS_TESTE}
NEV_FRIA, NEV_QUENTE, NEV_NOITE = (215, 210, 205), (200, 185, 165), (205, 195, 185)


INTERIOR = {"K00b", "K02", "K04", "K05", "K06", "K09", "K11", "K13", "K14", "K16", "K19", "K20", "K21", "K24", "K25", "K26", "K27", "K28"}


def C(k, mov, foco, efeitos, luzes=(), rig=(), **kw):
    rig = [dict(r, caixa=(max(0, r["caixa"][0] - 1), max(0, r["caixa"][1] - 5), min(100, r["caixa"][2] + 1), r["caixa"][3]))
           if r["tipo"] == "pessoa" and "caixa" in r else r for r in rig]       # pessoa: folga em cima (coque, cabelo)
    if k in INTERIOR: kw.setdefault("fundo", "plano")                            # janelas/paredes retas não ondulam
    return dict(png=K + k + ".png", mov=mov, foco=foco, efeitos=tuple(efeitos), luzes=list(luzes), rigidos=list(rig), **kw)


CENAS = {
    # ABERTURA
    "K00a": C("K00a", "revela", (40, 45), ("chuva", "nevoa"), [(33.5, 33)], [Q(0, 0, 47, 85, n="varanda"), Q(30, 22, 37, 40, n="lanterna")],
              cor_nevoa=NEV_FRIA),
    "K00b": C("K00b", "atravessa", (40, 65), ("poeira", "nevoa"), [(37, 63), (49, 56), (57, 54), (64, 52), (69, 50)],
              [QV((11, 66, 34, 100), (18, 60, 23, 70), n="vela1"), Q(30, 55, 46, 80, n="vela2"), Q(43, 50, 58, 70, n="vela3"),
               Q(88, 40, 100, 62, n="chaleira")], cor_nevoa=NEV_QUENTE),
    # 1. O ROSTO NA XÍCARA
    "K01": _T["K01"],
    "K02": C("K02", "orbita", (55, 45), ("poeira", "nevoa"), [], [P(35, 15, 72, 100), Q(8, 55, 23, 78, n="chaleira")],
             cor_nevoa=NEV_QUENTE, forca=0.8),
    "K03": C("K03", "revela", (50, 45), ("nevoa",), [], [QV((12, 3, 86, 93), (14, 60, 86, 99), n="tigela")], forca=0.6),
    "K04": C("K04", "atravessa", (62, 55), ("poeira", "nevoa"), [(47, 65)], [P(8, 30, 43, 97), Q(43, 52, 52, 81, n="lanterna")],
             cor_nevoa=NEV_NOITE),
    "K05": C("K05", "orbita", (60, 45), ("poeira",), [(49, 60)],
             [P(17, 26, 43, 96), P(59, 0, 83, 96), Q(44, 42, 55, 80, n="lanterna"), Q(85, 17, 100, 75, n="armadura"),
              Q(0, 0, 38, 47, n="janela")], forca=0.8),
    "K06": C("K06", "atravessa", (60, 50), ("poeira", "nevoa"), [(59, 76)], [P(70, 19, 88, 95), Q(55, 65, 63, 87, n="lanterna")],
             cor_nevoa=NEV_NOITE),
    "K07": _T["K07"],
    # 2. A PROMESSA CUMPRIDA
    "K08": C("K08", "atravessa", (55, 55), ("nevoa",), [], [Q(0, 0, 22, 85, n="pinheiro"), Q(5, 45, 50, 88, n="barcos")], cor_nevoa=NEV_FRIA),
    "K09": C("K09", "orbita_inv", (60, 50), ("poeira",), [(96, 50)],
             [P(15, 50, 57, 100), P(53, 11, 90, 93), Q(91, 33, 100, 68, n="lanterna"), Q(2, 77, 13, 100, n="espada")],
             cor_nevoa=NEV_QUENTE, forca=0.8),
    "K10": C("K10", "atravessa", (55, 50), ("folhas", "nevoa"), [], [P(20, 16, 40, 100), P(69, 20, 86, 100), Q(0, 0, 20, 80, n="tronco")]),
    "K11": C("K11", "orbita_inv", (75, 50), ("poeira",), [],
             [P(67, 22, 95, 93), Q(0, 10, 34, 75, n="crisântemos"), Q(32, 75, 62, 100, n="mesa")], cor_nevoa=NEV_QUENTE, forca=0.8),
    "K12": C("K12", "grua", (40, 60), ("vagalumes", "nevoa"), [], [P(15, 63, 24, 100), Q(0, 44, 24, 100, n="portão")], cor_nevoa=NEV_NOITE),
    "K13": C("K13", "orbita", (50, 50), ("poeira",), [(47, 51)],
             [P(2, 22, 34, 95), P(61, 19, 96, 96), Q(34, 44, 60, 92, n="mesa"), Q(24, 8, 42, 57, n="vaso")], forca=0.8),
    "K14": C("K14", "revela", (60, 55), ("poeira", "nevoa"), [(58.5, 48)],
             [Q(52, 59, 76, 79, n="bandeja"), Q(56, 44, 61, 70, n="lamparina"), Q(28, 3, 40, 52, n="vaso")], cor_nevoa=NEV_QUENTE),
    # 3. A RECONCILIAÇÃO
    "K15": C("K15", "atravessa", (68, 50), ("folhas", "nevoa"), [], [Q(0, 0, 25, 100, n="pinheiro"), Q(66, 18, 79, 62, n="pagode")],
             cor_nevoa=NEV_QUENTE),
    "K16": C("K16", "orbita_inv", (45, 50), ("poeira",), [(11, 62)], [P(10, 27, 56, 100), P(64, 6, 81, 87), Q(7, 50, 14, 73, n="lamparina")],
             forca=0.8),
    "K17": C("K17", "atravessa", (40, 55), ("folhas", "nevoa"), [],
             [P(20, 27, 53, 96, n="cavaleiro"), Q(0, 24, 70, 75, n="muro"), Q(73, 52, 95, 70, n="ponte")], cor_nevoa=NEV_NOITE),
    "K18": C("K18", "grua", (56, 55), ("folhas", "nevoa"), [(56, 57)],
             [Q(36, 27, 90, 72, n="casa"), Q(8, 24, 40, 100, n="portão"), Q(77, 44, 83, 94, n="pilar")], cor_nevoa=NEV_NOITE),
    "K19": C("K19", "revela", (30, 40), ("poeira",), [(10, 74)], [P(5, 23, 55, 98), Q(6, 70, 13, 85, n="lamparina")], forca=0.7),
    "K20": C("K20", "orbita", (40, 45), ("poeira",), [(10, 77)], [P(14, 16, 65, 94, n="casal"), Q(6, 72, 13, 85, n="lamparina")], forca=0.6),
    "K21": C("K21", "revela", (40, 50), ("poeira", "nevoa"), [], [P(16, 19, 54, 95), Q(50, 67, 70, 92, n="trouxa")], cor_nevoa=NEV_FRIA,
             forca=0.6),
    "K22": _T["K22"],
    # 4. UM SEGREDO MORTO
    "K23": _T["K23"],
    "K24": C("K24", "atravessa", (40, 55), ("poeira",), [(36, 58)],
             [P(9, 48, 17, 89, n="menino"), Q(61, 5, 100, 93, n="gaveteiro"), Q(33, 46, 42, 88, n="lanterna"), Q(7, 5, 32, 95, n="batente")]),
    "K25": C("K25", "revela", (68, 45), ("nevoa", "poeira"), [(36, 58)],
             [Q(61, 5, 100, 93, n="gaveteiro"), P(62, 27, 75, 78, n="fantasma"), Q(33, 46, 42, 88, n="lanterna")], cor_nevoa=NEV_FRIA,
             forca=0.7),
    "K26": C("K26", "orbita", (40, 60), ("chuva", "poeira"), [(38.5, 61)],
             [P(14, 48, 41, 97, n="monge"), Q(61, 5, 100, 93, n="gaveteiro"), Q(36, 56, 41, 86, n="vela")], forca=0.7),
    "K27": C("K27", "revela", (55, 55), ("poeira",), [(29, 8)], [Q(16, 34, 94, 95, n="gaveta"), Q(37, 0, 100, 40, n="gaveteiro"),
                                                                 P(0, 27, 30, 100, n="mão")], forca=0.6),
    "K28": C("K28", "revela", (68, 50), ("nevoa", "poeira"), [(36, 58)],
             [Q(61, 5, 100, 93, n="gaveteiro"), P(58, 28, 79, 95, n="fantasma"), Q(33, 46, 42, 88, n="lanterna")], cor_nevoa=NEV_FRIA,
             forca=0.7),
    "K29": _T["K29"],
    # 5. O SONHO DE AKINOSUKE
    "K30": _T["K30"],
    "K31": C("K31", "atravessa", (40, 45), ("folhas",), [], [P(66, 52, 87, 96), Q(2, 3, 52, 66, n="cortejo"), Q(84, 0, 100, 90, n="árvore")]),
    "K32": C("K32", "orbita", (50, 55), ("poeira",), [],
             [P(20, 36, 50, 88), P(48, 39, 95, 94, n="noiva"), P(5, 15, 27, 46, n="rei"), Q(43, 19, 92, 40, n="palácio")], forca=0.7),
    "K33": C("K33", "atravessa", (60, 45), ("nevoa",), [], [P(3, 49, 50, 97, n="casal"), Q(0, 6, 25, 75, n="pinheiro"),
                                                         Q(25, 25, 95, 62, n="ilha")], cor_nevoa=NEV_FRIA, forca=0.7),
    "K34": C("K34", "atravessa", (40, 55), ("nevoa",), [], [P(11, 23, 30, 91), Q(42, 51, 57, 80, n="túmulo"), Q(0, 0, 38, 72, n="pinheiro")],
             cor_nevoa=NEV_QUENTE, forca=0.7),
    "K35": C("K35", "orbita", (54, 50), ("poeira",), [],
             [P(15, 51, 37, 100), P(34, 43, 67, 96), P(65, 53, 87, 100), Q(0, 0, 60, 80, n="cedro")], forca=0.7),
    "K36": C("K36", "grua", (55, 60), ("poeira",), [], [Q(0, 0, 60, 45, n="raiz")], forca=0.7),
}
