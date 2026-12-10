# Plano de montagem do piloto Voynich — cada tomada começa numa palavra da narração ("cena:palavra").
# Regra do canal: nada parado mais de ~2,5 s; corte nas palavras de impacto; transições variadas.
D1 = "upload_dossie/01_capa_dossie_ilegivel.png"
D2 = "upload_dossie/02_wilfrid_voynich_mapa_roma.png"
D3 = "upload_dossie/03_rodolfo_ii_600_ducados.png"
D4 = "upload_dossie/04_conteudo_plantas_zodiaco_banheiras.png"
D5 = "upload_dossie/05_datacao_carbono_linha_do_tempo.png"
D6 = "upload_dossie/06_william_friedman_cifra.png"
D7 = "upload_dossie/07_teorias_edward_kelley.png"
D8 = "upload_dossie/08_biblioteca_beinecke_yale_ms408.png"
P = lambda f: f"img/voynich_paginas/{f}.jpg"

TOMADAS = [
    # ---------------- cena 1: gancho
    dict(em="1:", tipo="mesa", itens=[dict(img=P("004_2r"), x=.5, y=.52, w=.36, giro=-3)], zoom=(1.0, 1.6), foco=(.5, .32)),
    dict(em="1:600", tipo="cam", trans="flash", img=D1, chaves=[(None, .83, .27, .30, 4), ("1:anos", .83, .27, .22, 4)]),
    dict(em="1:nenhum", tipo="cam", trans="chicote", img=P("192_108r"),
         chaves=[(None, .35, .25, .45, -2), ("1:consegue", .62, .32, .30, -2, 0.6)]),
    dict(em="1:ler", tipo="cam", trans="zoom", img=D1, chaves=[(None, .49, .47, .55, -1)], deriva=0.08),
    dict(em="1:nem", tipo="cam", trans="chicote", img="img/biblioteca_antiga/openverse_04.jpg",
         chaves=[(None, .35, .5, .7), ("1:linguistas+0.4", .6, .5, .6, 0, 0.9)]),
    dict(em="1:nem#2", tipo="cam", trans="chicote", img="img/maquina_cifra/openverse_02.jpg",
         chaves=[(None, .5, .55, .9), ("1:segunda", .45, .6, .55, 2, 0.5)]),
    dict(em="1:nem#3", tipo="cam", trans="chicote", glitch=True, img=P("002_1r"),
         chaves=[(None, .5, .3, .6), ("1:artificial", .5, .35, .4, 0, 0.6)]),
    # ---------------- cena 2: o que é
    dict(em="2:", tipo="folhear", trans="flash", paginas=["img/voynich_paginas/0[0-6][0-9]_*.jpg"], pula=2, passo=0.1),
    dict(em="2:desenhos", tipo="mesa", trans="chicote", zoom=(1.0, 1.12), itens=[
        dict(img=P("024_13r"), x=.3, y=.5, w=.30, giro=-6, de="esq"),
        dict(img=P("030_16r"), x=.7, y=.5, w=.30, giro=5, em="2:plantas", de="dir"),
    ]),
    dict(em="2:um", tipo="cam", trans="zoom", img=P("192_108r"),
         chaves=[(None, .30, .40, .42), ("2:aparece", .62, .55, .40, 1, 0.3), ("2:nenhum", .5, .5, 1.0, 0, 0.7)]),
    # ---------------- cena 3: título
    dict(em="3:", tipo="cam", trans="flash", img=D1,
         chaves=[(None, .5, .74, .30), ("3:manuscrito", .5, .5, 1.0, 0, 1.0)], deriva=0.02),
    dict(em="3:história", tipo="cam", trans="chicote", img=P("134_75r"),
         chaves=[(None, .5, .5, .9), ("3:estranha", .42, .32, .35, -2, 0.25)]),
    dict(em="3:escrito", tipo="cam", trans="chicote", img=P("192_108r"), chaves=[(None, .5, .6, .4)], deriva=0.1),
    # ---------------- cena 4: 1912
    dict(em="4:", tipo="cam", trans="flash", img=D2,
         chaves=[(None, .22, .14, .32, -2), ("4:vendedor", .18, .62, .32, 0, 0.35)]),
    dict(em="4:chamado", tipo="cam", trans="zoom", img=D2,
         chaves=[(None, .40, .48, .34), ("4:Wilfried", .36, .80, .30, 0, 0.35)]),
    dict(em="4:comprou", tipo="mesa", trans="chicote", zoom=(1.0, 1.15), itens=[
        dict(img=P("000_Front_cover"), x=.32, y=.5, w=.26, giro=-8, em="4:comprou"),
        dict(img=P("008_4r"), x=.52, y=.52, w=.26, giro=4, em="4:manuscritos", de="dir"),
        dict(img=P("065_33v"), x=.70, y=.48, w=.26, giro=9, em="4:antigos", de="baixo"),
    ]),
    dict(em="4:numa", tipo="cam", trans="chicote", img=D2,
         chaves=[(None, .80, .33, .26, 2), ("4:Roma", .53, .62, .30, 0, 0.35)]),
    dict(em="5:", tipo="cam", img=D1, chaves=[(None, .5, .5, 1.0)]),
]

SOBREPOSICOES = [
    dict(em="1:ler+0.05", tipo="carimbo", texto="ILEGÍVEL", x=.5, y=.5, tam=170, giro=-10, ate="1:nem"),
    dict(em="1:linguistas", tipo="fita", texto="LINGUISTAS", x=.5, y=.2, tam=60),
    dict(em="1:nem#2-0.3", tipo="carimbo", texto="FALHARAM", x=.72, y=.62, tam=110, giro=8),
    dict(em="1:espiões", tipo="fita", texto="ESPIÕES DA 2ª GUERRA", x=.5, y=.2, tam=60),
    dict(em="1:nem#3-0.3", tipo="carimbo", texto="FALHARAM", x=.28, y=.62, tam=110, giro=-7),
    dict(em="1:inteligência", tipo="fita", texto="INTELIGÊNCIA ARTIFICIAL", x=.5, y=.2, tam=60),
    dict(em="1:artificial+0.45", tipo="carimbo", texto="FALHOU", x=.5, y=.55, tam=150, giro=-6),
    dict(em="2:200", tipo="fita", texto="+200 PÁGINAS", x=.5, y=.16, tam=70, ate="2:desenhos"),
    dict(em="2:existem", tipo="nota", texto="???", x=.30, y=.30, tam=110, de="pop"),
    dict(em="2:existem+0.15", tipo="nota", texto="???", x=.72, y=.32, tam=110, de="pop"),
    dict(em="2:nenhum+0.5", tipo="circulo", x=.42, y=.36, rx=.05, ry=.035),
    dict(em="2:outro", tipo="circulo", x=.57, y=.53, rx=.05, ry=.035),
    dict(em="2:lugar", tipo="circulo", x=.46, y=.70, rx=.05, ry=.035),
    dict(em="3:manuscrito+0.8", tipo="fita", texto="MANUSCRITO VOYNICH", x=.5, y=.5, tam=96, de="pop", giro=-2),
    dict(em="3:estranha", tipo="nota", texto="O quê?!", x=.72, y=.25, tam=100, de="pop"),
    dict(em="4:Voynich", tipo="seta", x=.80, y=.40, x2=.62, y2=.50),
    dict(em="4:padres", tipo="fita", texto="PADRES JESUÍTAS", x=.5, y=.18, tam=62),
    dict(em="4:Roma+0.1", tipo="nota", texto="Roma!", x=.70, y=.30, tam=110, de="pop"),
]
