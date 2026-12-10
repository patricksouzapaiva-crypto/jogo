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
         chaves=[(None, .40, .48, .34), ("4:Wilfrid", .36, .80, .30, 0, 0.35)]),
    dict(em="4:comprou", tipo="mesa", trans="chicote", zoom=(1.0, 1.15), itens=[
        dict(img=P("000_Front_cover"), x=.32, y=.5, w=.26, giro=-8, em="4:comprou"),
        dict(img=P("008_4r"), x=.52, y=.52, w=.26, giro=4, em="4:manuscritos", de="dir"),
        dict(img=P("065_33v"), x=.70, y=.48, w=.26, giro=9, em="4:antigos", de="baixo"),
    ]),
    dict(em="4:numa", tipo="cam", trans="chicote", img=D2,
         chaves=[(None, .80, .33, .26, 2), ("4:Roma", .53, .62, .30, 0, 0.35)]),
    # ---------------- cena 5: sem título, sem autor
    dict(em="5:", tipo="mesa", trans="chicote", zoom=(1.0, 1.2), itens=[
        dict(img=P("110_56r"), x=.25, y=.45, w=.24, giro=-12, de="esq"),
        dict(img=P("174_99r"), x=.75, y=.5, w=.24, giro=10, em="5:meio", de="dir"),
        dict(img=P("086_44r"), x=.62, y=.42, w=.24, giro=-4, em="5:deles", de="cima"),
        dict(img=P("000_Front_cover"), x=.48, y=.54, w=.30, giro=3, em="5:livro"),
    ]),
    dict(em="5:sem", tipo="cam", trans="zoom", img=P("001_Inside_front_cover"), chaves=[(None, .5, .4, .75)], deriva=0.06),
    dict(em="5:sem#2", tipo="cam", trans="chicote", img=P("002_1r"), chaves=[(None, .5, .22, .6, 2)], deriva=0.06),
    dict(em="5:sem#3", tipo="cam", trans="zoom", img=D1, chaves=[(None, .63, .87, .26, -3), ("5:veio", .63, .87, .20, -3, 0.5)]),
    # ---------------- cena 6: a carta de 1665
    dict(em="6:", tipo="cam", trans="flash", img=D3, chaves=[(None, .5, .5, 1.0), ("6:dentro", .48, .28, .32, -2, 0.5)]),
    dict(em="6:1665", tipo="cam", trans="zoom", img=D3, chaves=[(None, .87, .84, .20, 4)], deriva=0.05),
    # ---------------- cena 7: Rodolfo II e os 600 ducados
    dict(em="7:", tipo="cam", trans="chicote", img="img/praga/met_00.jpg",
         chaves=[(None, .3, .5, .7), ("7:dizia", .65, .55, .6, 0, 2.0)]),
    dict(em="7:imperador", tipo="cam", trans="flash", img=D3, chaves=[(None, .22, .45, .30), ("7:Rodolfo+0.5", .26, .72, .30, 0, 0.4)]),
    dict(em="7:teria", tipo="cam", trans="chicote", img=D3, chaves=[(None, .70, .33, .34, -2), ("7:ducados", .87, .30, .26, 3, 0.4)]),
    dict(em="7:ouro", tipo="mesa", trans="zoom", zoom=(1.05, 1.25), itens=[
        dict(img="img/ducado/commons_00.jpg", x=.32, y=.45, w=.22, giro=-10),
        dict(img="img/ducado/commons_01.jpg", x=.62, y=.40, w=.22, giro=12, em="7:por"),
        dict(img="img/ducado/commons_02.jpg", x=.47, y=.62, w=.22, giro=-4, em="7:ele"),
        dict(img="img/ducado/openverse_06.jpg", x=.75, y=.66, w=.20, giro=6, em="7:uma"),
    ]),
    # ---------------- cena 8: obcecado por alquimia
    dict(em="8:", tipo="cam", trans="chicote", img="img/rodolfo_ii/met_00.jpg",
         chaves=[(None, .5, .45, .75), ("8:obcecado", .5, .38, .45, 0, 0.35)]),
    dict(em="8:alquimia", tipo="cam", trans="chicote", img="img/alquimia/met_00.jpg",
         chaves=[(None, .3, .5, .5), ("8:alquimia+0.6", .55, .5, .45, 0, 0.6)]),
    dict(em="8:astrologia", tipo="cam", trans="chicote", img="img/zodiaco/openverse_03.jpg",
         chaves=[(None, .5, .3, .9), ("8:e", .5, .65, .9, 0, 0.7)]),
    dict(em="8:tudo", tipo="cam", trans="zoom", img="img/alquimia/openverse_03.jpg",
         chaves=[(None, .5, .5, .95), ("8:misterioso", .5, .45, .55, 0, 0.6)]),
    dict(em="8:ou", tipo="cam", trans="flash", img=D3, chaves=[(None, .5, .5, 1.0)], deriva=0.04),
    # ---------------- cena 9: o que tem dentro?
    dict(em="9:", tipo="folhear", trans="chicote", paginas=["img/voynich_paginas/1[2-5][0-9]_*.jpg"], pula=2, passo=0.08),
    # ---------------- cena 10: ervas
    dict(em="10:", tipo="cam", trans="flash", img=D4, chaves=[(None, .24, .5, .34), ("10:ervas", .24, .62, .26, 0, 0.5)]),
    dict(em="10:centenas", tipo="folhear", trans="chicote", paginas=["img/voynich_paginas/0[2-6][0-9]_*.jpg"], pula=3, passo=0.09),
    dict(em="10:o", tipo="mesa", trans="zoom", zoom=(1.0, 1.15), itens=[
        dict(img=P("158_87r"), x=.3, y=.5, w=.30, giro=-5),
        dict(img=P("159_87v"), x=.7, y=.5, w=.30, giro=5, em="10:nenhuma"),
    ]),
    # ---------------- cena 11: astronomia
    dict(em="11:", tipo="cam", trans="chicote", img=P("128_71r"),
         chaves=[(None, .5, .5, .95), ("11:astronomia", .5, .5, .6, 20, 1.5)]),
    dict(em="11:signos", tipo="cam", trans="zoom", img=D4,
         chaves=[(None, .61, .41, .32), ("11:Zodíaco", .61, .41, .26, -15, 1.0)]),
    dict(em="11:estrelas", tipo="cam", trans="flash", img=P("124_69r"), chaves=[(None, .5, .45, .85)], deriva=0.08),
    # ---------------- cena 12: banheiras
    dict(em="12:", tipo="cam", trans="chicote", img=D4, chaves=[(None, .5, .5, 1.0), ("12:estranho", .55, .70, .30, -3, 0.2)]),
    dict(em="12:dezenas", tipo="cam", trans="chicote", img=P("140_78r"), chaves=[(None, .5, .62, .65), ("12:banho", .5, .62, .38, 0, 0.4)]),
    dict(em="12:piscinas", tipo="cam", trans="chicote", img=P("134_75r"),
         chaves=[(None, .45, .35, .5), ("12:tubos", .6, .78, .45, 0, 0.8)]),
    dict(em="12:cheias", tipo="cam", trans="zoom", img=P("143_79v"), chaves=[(None, .5, .86, .5)], deriva=0.06),
    # ---------------- cena 13: a página que dobra
    dict(em="13:", tipo="mesa", trans="chicote", zoom=(1.0, 1.1), itens=[
        dict(img=P("154_85r_(part)_(part_of_85-86_foldout)"), x=.3, y=.5, w=.26, giro=-4, em="13:página", de="esq"),
        dict(img=P("156_86v_(part)_(part_of_85-86_foldout)"), x=.7, y=.5, w=.26, giro=4, em="13:dobra", de="dir"),
        dict(img=P("155_85r_(part)_86v_(part)_(part_of_85-86_foldout)"), x=.5, y=.48, w=.40, giro=-1, em="13:abre", de="baixo"),
    ]),
    dict(em="13:partes", tipo="cam", trans="flash", img=P("157_85v_and_86r_(foldout)"),
         chaves=[(None, .5, .5, 1.0), ("13:mapa", .32, .3, .45, 0, 0.5), ("13:ninguém", .68, .65, .45, 0, 0.5)]),
    # ---------------- cena 14: farsa?
    dict(em="14:", tipo="cam", trans="chicote", img=D2, chaves=[(None, .40, .48, .36), ("14:farsa", .40, .44, .28, 0, 0.25)]),
    dict(em="14:ganhar", tipo="cam", trans="zoom", img="img/ducado/openverse_06.jpg", chaves=[(None, .5, .5, .7)], deriva=0.1),
    # ---------------- cena 15: datação por carbono
    dict(em="15:", tipo="cam", trans="flash", img=D5, chaves=[(None, .25, .33, .45), ("15:cientistas", .55, .28, .32, 0, 0.4)]),
    dict(em="15:carbono", tipo="cam", trans="zoom", img=P("000_Front_cover"), chaves=[(None, .5, .5, .45)], deriva=0.08),
    # ---------------- cena 16: 1404–1438
    dict(em="16:", tipo="cam", trans="chicote", img=D5, chaves=[(None, .5, .3, .9), ("16:entre", .76, .27, .32, 2, 0.3)], deriva=0.05),
    dict(em="16:o", tipo="cam", trans="chicote", img=D5, chaves=[(None, .14, .33, .26, -3), ("16:mais", .3, .84, .5, 0, 0.4),
                                                                    ("16:descobrimento", .68, .80, .45, 0, 0.8)]),
    # ---------------- cena 17-18: Friedman
    dict(em="17:", tipo="video", trans="flash", arq="videos/codigos_guerra/archive_01.mp4", de=20),
    dict(em="18:", tipo="cam", trans="chicote", img=D6, chaves=[(None, .24, .49, .36), ("18:homem", .45, .35, .24, 0, 0.4)]),
    dict(em="18:japonês", tipo="cam", trans="chicote", img="img/william_friedman/commons_01.jpg", chaves=[(None, .5, .5, .8)], deriva=0.08),
    dict(em="18:passou", tipo="cam", trans="zoom", img=D6, chaves=[(None, .81, .78, .28), ("18:tentando", .83, .29, .26, 0, 0.4)]),
    dict(em="18:não", tipo="cam", trans="zoom", img=D6, chaves=[(None, .70, .52, .34, -2)], deriva=0.06),
    # ---------------- cena 19: estatística de língua real
    dict(em="19:", tipo="cam", trans="chicote", img=P("205_116v"), chaves=[(None, .5, .4, .7), ("19:esquisito", .42, .2, .35, 0, 0.25)]),
    dict(em="19:o", tipo="cam", trans="flash", img=P("192_108r"), chaves=[(None, .5, .5, .9)], deriva=0.03),
    # ---------------- cena 20: palavras repetidas
    dict(em="20:", tipo="cam", trans="chicote", img=P("192_108r"), chaves=[(None, .35, .3, .40), ("20:prefixo", .6, .45, .40, 0, 0.5)]),
    dict(em="20:só", tipo="cam", trans="chicote", img=P("186_105r"), chaves=[(None, .5, .45, .75), ("20:mesma", .4, .35, .38, -2, 0.3)], deriva=0.04),
    dict(em="20:quase", tipo="cam", trans="zoom", img="img/lupa_detetive/openverse_04.jpg", chaves=[(None, .5, .5, .8)], deriva=0.1),
    # ---------------- cena 21-24: teorias
    dict(em="21:", tipo="cam", trans="flash", img=D7, chaves=[(None, .5, .5, 1.0)], deriva=0.05),
    dict(em="22:", tipo="cam", trans="chicote", img=D7, chaves=[(None, .21, .44, .32, -2), ("22:escrita", .48, .68, .32, 0, 0.5)]),
    dict(em="23:", tipo="cam", trans="chicote", img=D7, chaves=[(None, .50, .20, .32, 2), ("23:chave", .55, .25, .2, 0, 0.35)]),
    dict(em="24:", tipo="cam", trans="chicote", img=D7, chaves=[(None, .76, .52, .32, -2)], deriva=0.05),
    dict(em="24:enganar", tipo="cam", trans="chicote", img="img/rodolfo_ii/met_02.jpg", chaves=[(None, .5, .4, .7)], deriva=0.08),
    dict(em="24:alguns", tipo="cam", trans="zoom", img=D7, chaves=[(None, .23, .78, .28, 3)], deriva=0.06),
    dict(em="24:Edward", tipo="cam", trans="flash", img="img/edward_kelley/met_00.jpg", chaves=[(None, .5, .4, .8)], deriva=0.08),
    dict(em="24:alquimista", tipo="cam", trans="chicote", img="img/edward_kelley/met_02.jpg",
         chaves=[(None, .35, .5, .6), ("24:vivia", .6, .45, .5, 0, 0.8)]),
    dict(em="24:corte", tipo="cam", trans="zoom", img=D7, chaves=[(None, .84, .18, .26)], deriva=0.06),
    # ---------------- cena 25: "decifrei!"
    dict(em="25:", tipo="cam", trans="chicote", img="img/jornal_antigo/met_01.jpg", chaves=[(None, .5, .2, .8), ("25:alguém", .5, .5, .7, 0, 0.8)]),
    dict(em="25:Decifrei", tipo="cam", trans="zoom", img="img/jornal_antigo/met_04.jpg", chaves=[(None, .5, .3, .9)], deriva=0.08),
    dict(em="25:2019", tipo="cam", trans="flash", img="img/jornal_antigo/met_01.jpg", chaves=[(None, .3, .7, .5)], deriva=0.06),
    dict(em="25:inteligência", tipo="cam", trans="chicote", glitch=True, img=P("192_108r"), chaves=[(None, .5, .4, .6)], deriva=0.06),
    dict(em="25:todas", tipo="cam", trans="flash", img="img/jornal_antigo/met_04.jpg", chaves=[(None, .5, .6, .8)], deriva=0.05),
    # ---------------- cena 26: Yale
    dict(em="26:", tipo="cam", trans="chicote", img="img/beinecke/commons_00.jpg", chaves=[(None, .5, .5, .95), ("26:guardado", .5, .45, .6, 0, 1.2)]),
    dict(em="26:Universidade", tipo="cam", trans="chicote", img="img/beinecke/openverse_08.jpg", chaves=[(None, .5, .5, .9)], deriva=0.06),
    dict(em="26:com", tipo="cam", trans="zoom", img=D8, chaves=[(None, .32, .13, .36), ("26:MS408+0.9", .29, .5, .36, 0, 0.5)]),
    dict(em="26:qualquer", tipo="cam", trans="chicote", img=D8, chaves=[(None, .65, .42, .36), ("26:internet", .77, .21, .2, 0, 0.35)]),
    # ---------------- cena 27: aberto pra todos e ninguém lê
    dict(em="27:", tipo="cam", trans="chicote", img=D8, chaves=[(None, .75, .60, .26, 2)], deriva=0.05),
    dict(em="27:aberto", tipo="folhear", trans="chicote", paginas=["img/voynich_paginas/*_*.jpg"], pula=6, passo=0.06),
    dict(em="27:ninguém", tipo="cam", trans="zoom", img=D1, chaves=[(None, .49, .47, .55, -1), ("27:ler", .5, .5, 1.0, 0, 0.6)]),
    # ---------------- cena 28: pergunta final
    dict(em="28:", tipo="cam", trans="flash", img=D7, chaves=[(None, .5, .5, 1.0), ("28:língua", .21, .44, .3, 0, 0.3),
                                                               ("28:código", .50, .2, .3, 0, 0.3), ("28:maior", .76, .52, .3, 0, 0.3),
                                                               ("28:Escreve", .5, .5, 1.0, 0, 0.6)]),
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
    dict(em="5:sem", tipo="fita", texto="TÍTULO: ???", x=.5, y=.2, tam=64),
    dict(em="5:sem#2", tipo="fita", texto="AUTOR: ???", x=.5, y=.2, tam=64),
    dict(em="6:quase+0.2", tipo="nota", texto="ou quase...", x=.68, y=.25, tam=90, de="pop", ate="6:dentro"),
    dict(em="6:carta", tipo="circulo", x=.5, y=.45, rx=.22, ry=.16, giro=-5),
    dict(em="7:praga", tipo="fita", texto="PRAGA", x=.5, y=.18, tam=64),
    dict(em="7:Rodolfo", tipo="fita", texto="IMPERADOR RODOLFO II", x=.5, y=.18, tam=60),
    dict(em="7:fortuna", tipo="carimbo", texto="UMA FORTUNA", x=.5, y=.45, tam=140, giro=-8),
    dict(em="8:alquimia", tipo="fita", texto="ALQUIMIA", x=.5, y=.18, tam=62),
    dict(em="8:astrologia", tipo="fita", texto="ASTROLOGIA", x=.5, y=.18, tam=62),
    dict(em="8:misterioso", tipo="fita", texto="MISTÉRIOS", x=.5, y=.18, tam=62),
    dict(em="8:cliente", tipo="fita", texto="O CLIENTE PERFEITO", x=.5, y=.2, tam=66),
    dict(em="8:desses", tipo="carimbo", texto="VENDIDO", x=.68, y=.55, tam=150, giro=-12),
    dict(em="9:", tipo="nota", texto="o que tem dentro?", x=.5, y=.2, tam=90, de="pop"),
    dict(em="10:primeira", tipo="fita", texto="PARTE 1: ERVAS", x=.5, y=.17, tam=64, ate="10:centenas"),
    dict(em="10:identificada", tipo="nota", texto="???", x=.3, y=.25, tam=120, de="pop"),
    dict(em="10:identificada+0.2", tipo="nota", texto="???", x=.7, y=.25, tam=120, de="pop"),
    dict(em="10:certeza", tipo="carimbo", texto="NÃO IDENTIFICADAS", x=.5, y=.55, tam=100, giro=-6),
    dict(em="11:diagramas", tipo="fita", texto="PARTE 2: ASTRONOMIA", x=.5, y=.17, tam=64, ate="11:signos"),
    dict(em="12:dezenas", tipo="fita", texto="PARTE 3: BANHOS?!", x=.5, y=.17, tam=64),
    dict(em="12:verde", tipo="nota", texto="verde e azul?!", x=.70, y=.3, tam=90, de="pop"),
    dict(em="13:mapa", tipo="fita", texto="MAPA DE UM MUNDO DESCONHECIDO", x=.5, y=.17, tam=58),
    dict(em="14:farsa+0.1", tipo="carimbo", texto="FRAUDE?", x=.68, y=.55, tam=170, giro=-10),
    dict(em="14:ganhar", tipo="nota", texto="$$$", x=.72, y=.3, tam=140, de="pop"),
    dict(em="15:Arizona", tipo="fita", texto="UNIVERSIDADE DO ARIZONA", x=.5, y=.17, tam=60),
    dict(em="15:carbono", tipo="fita", texto="DATAÇÃO POR CARBONO-14", x=.5, y=.2, tam=62),
    dict(em="16:1438+0.2", tipo="carimbo", texto="1404 – 1438", x=.5, y=.62, tam=130, giro=-5, ate="16:o"),
    dict(em="16:verdade", tipo="carimbo", texto="VERDADEIRO", x=.62, y=.55, tam=140, giro=-8),
    dict(em="17:campo", tipo="carimbo", texto="TOP SECRET", x=.5, y=.5, tam=160, giro=-10),
    dict(em="18:Friedman", tipo="fita", texto="WILLIAM FRIEDMAN", x=.5, y=.17, tam=62),
    dict(em="18:japonês", tipo="fita", texto="QUEBROU O CÓDIGO JAPONÊS", x=.5, y=.17, tam=58),
    dict(em="18:conseguiu", tipo="carimbo", texto="FRACASSO", x=.35, y=.62, tam=120, giro=8),
    dict(em="19:regras", tipo="barras", x=.5, y=.48, w=.40, h=.42),
    dict(em="19:língua", tipo="fita", texto="IGUAL A UMA LÍNGUA REAL", x=.5, y=.17, tam=60),
    dict(em="20:repetem", tipo="circulo", x=.35, y=.40, rx=.07, ry=.04),
    dict(em="20:prefixo+0.4", tipo="circulo", x=.55, y=.55, rx=.07, ry=.04),
    dict(em="20:sufixos", tipo="circulo", x=.70, y=.35, rx=.07, ry=.04),
    dict(em="20:três", tipo="fita", texto="daiin", x=.25, y=.35, tam=80, de="pop", giro=-6),
    dict(em="20:vezes", tipo="fita", texto="daiin", x=.5, y=.45, tam=80, de="pop", giro=3),
    dict(em="20:seguidas", tipo="fita", texto="daiin", x=.75, y=.35, tam=80, de="pop", giro=-2),
    dict(em="20:língua", tipo="carimbo", texto="RARÍSSIMO", x=.5, y=.5, tam=140, giro=-7),
    dict(em="21:teorias", tipo="nota", texto="3 teorias", x=.5, y=.5, tam=140, de="pop"),
    dict(em="24:suspeito", tipo="carimbo", texto="SUSPEITO", x=.6, y=.4, tam=130, giro=-10, ate="24:Edward"),
    dict(em="24:Kelley", tipo="fita", texto="EDWARD KELLEY", x=.5, y=.17, tam=62),
    dict(em="25:Decifrei", tipo="fita", texto="“DECIFREI!”", x=.5, y=.45, tam=110, de="pop", giro=-4),
    dict(em="25:2017", tipo="fita", texto="2017", x=.25, y=.25, tam=80, de="pop", giro=-6),
    dict(em="25:2019", tipo="fita", texto="2019", x=.75, y=.25, tam=80, de="pop", giro=5),
    dict(em="25:inteligência", tipo="fita", texto="INTELIGÊNCIA ARTIFICIAL", x=.5, y=.2, tam=60),
    dict(em="25:desmentiram", tipo="carimbo", texto="DESMENTIDO", x=.5, y=.5, tam=160, giro=-9),
    dict(em="26:Yale", tipo="fita", texto="UNIVERSIDADE YALE — EUA", x=.5, y=.17, tam=60),
    dict(em="26:internet", tipo="nota", texto="grátis!", x=.3, y=.3, tam=110, de="pop"),
    dict(em="27:ler", tipo="carimbo", texto="ILEGÍVEL", x=.5, y=.45, tam=190, giro=-10),
    dict(em="28:língua", tipo="nota", texto="1?", x=.80, y=.30, tam=140, de="pop", ate="28:código"),
    dict(em="28:código", tipo="nota", texto="2?", x=.80, y=.30, tam=140, de="pop", ate="28:maior"),
    dict(em="28:maior", tipo="nota", texto="3?", x=.20, y=.30, tam=140, de="pop", ate="28:Escreve"),
    dict(em="28:Escreve", tipo="fita", texto="COMENTA AÍ!", x=.5, y=.5, tam=110, de="pop", giro=-3),
]

CORRIGE = {"Descifrei": "Decifrei!", "Kelly,": "Kelley,", "Wilfried": "Wilfrid", "Jesuitas,": "jesuítas,", "Padres": "padres",
           "praga": "Praga", "prefixo,": "prefixos,", "MS408.": "MS 408.", "Resultado,": "Resultado:", "Teoria": "Teoria"}
