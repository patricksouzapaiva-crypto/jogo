# Prévia ilustrada de 40 s: Voynich, cenas 1 a 4. Motor: scripts/ilustrada.py
# cam = (cx, cy, zoom, paralaxe_x, paralaxe_y, dolly)

PASTA = "/tmp/claude-0/outros/canal-curiosidades/previa_ilustrada"
FIM = 40.0
VOL_TRILHA = 0.28
CORRIGE = {"Wilfried": "Wilfrid", "Jesuitas,": "jesuítas,", "Padres": "padres"}

AMBAR = (60, 150, 255)      # BGR
TEAL = (200, 190, 60)
OURO = (80, 190, 255)

PLANOS = [
    # cena 1
    dict(em="1:", img="01_livro_no_escuro.png",
         cam0=(.46, .44, 1.06, 0, 0, 0), cam1=(.44, .42, 1.30, .02, 0, .45),
         efeitos=[dict(tipo="poeira", area=(.15, 0, .6, .75), n=70),
                  dict(tipo="brilho", x=.43, y=.33, r=260, cor=AMBAR, forca=.22, flicker=.25, vel=2)]),
    dict(em="1:600", img="04_espioes_segunda_guerra.png", trans="zoom",   # livro aberto, vela e ampulheta
         cam0=(.50, .50, 1.10, -.02, 0, .1), cam1=(.48, .47, 1.22, .03, 0, .3),
         efeitos=[dict(tipo="brilho", x=.067, y=.07, r=150, cor=AMBAR, forca=.45, flicker=.35, vel=13),
                  dict(tipo="poeira", area=(.1, 0, .9, .6), n=40)]),
    dict(em="1:nenhum", img="04_espioes_segunda_guerra.png",               # mesmo livro, close no texto
         cam0=(.42, .38, 2.1, 0, 0, 0), cam1=(.50, .36, 2.3, .02, 0, .2),
         efeitos=[dict(tipo="brilho", x=.067, y=.07, r=150, cor=AMBAR, forca=.45, flicker=.35, vel=13)]),
    dict(em="1:linguistas", img="03_linguistas_anos_1920.png", trans="chicote",
         cam0=(.50, .48, 1.10, -.035, 0, .1), cam1=(.50, .46, 1.18, .035, 0, .25),
         efeitos=[dict(tipo="brilho", x=.63, y=.36, r=170, cor=AMBAR, forca=.35, flicker=.15, vel=3)]),
    dict(em="1:espiões", img="02_600_anos_livro_aberto.png", trans="chicote",   # sala de criptografia
         cam0=(.52, .45, 1.12, 0, 0, 0), cam1=(.54, .40, 1.40, .02, .01, .4),
         efeitos=[dict(tipo="fumaca", x=.545, y=.21, alt=330),
                  dict(tipo="brilho", x=.73, y=.36, r=190, cor=(120, 230, 160), forca=.25, flicker=.2, vel=4),
                  dict(tipo="poeira", area=(.3, .1, .9, .7), n=30, cor=(220, 200, 170))]),
    dict(em="1:inteligência", img="05_inteligencia_artificial_monitor.png", trans="zoom",
         cam0=(.45, .45, 1.08, 0, 0, 0), cam1=(.55, .36, 1.45, -.02, 0, .35),
         efeitos=[dict(tipo="brilho", x=.58, y=.30, r=300, cor=TEAL, forca=.25, flicker=.25, vel=17),
                  dict(tipo="glitch", forca=.5)]),
    # cena 2
    dict(em="2:", img="07_plantas_que_nao_existem.png", trans="flash",     # páginas voando
         cam0=(.50, .55, 1.30, 0, 0, 0), cam1=(.50, .50, 1.08, .03, .01, .3),
         efeitos=[dict(tipo="faiscas", area=(.2, .1, .8, .7), n=45),
                  dict(tipo="brilho", x=.55, y=.35, r=320, cor=OURO, forca=.2, flicker=.2, vel=2)]),
    dict(em="2:desenhos", img="10_banheiras_zodiaco_plantas.png", trans="chicote",   # plantas impossíveis
         cam0=(.42, .42, 1.12, -.03, 0, .1), cam1=(.40, .38, 1.30, .03, 0, .45),
         efeitos=[dict(tipo="brilho", x=.35, y=.18, r=160, cor=(255, 200, 150), forca=.18, flicker=.3, vel=3),
                  dict(tipo="faiscas", area=(.15, .05, .85, .6), n=40, cor=(255, 210, 150))]),
    dict(em="2:um", img="09_revelacao_titulo_pedestal.png", trans="fundir",  # pena escrevendo
         cam0=(.40, .45, 1.25, 0, 0, 0), cam1=(.56, .47, 1.45, .02, 0, .3),
         efeitos=[dict(tipo="brilho", x=.62, y=.47, r=90, cor=(120, 200, 255), forca=.25, flicker=.1, vel=5),
                  dict(tipo="poeira", area=(0, 0, 1, 1), n=30)]),
    # cena 3
    dict(em="3:", img="06_200_paginas_folheando.png", trans="flash",       # livro flutuando: título
         cam0=(.50, .62, 1.30, 0, 0, .2), cam1=(.50, .45, 1.12, 0, -.02, .4),
         efeitos=[dict(tipo="brilho", x=.49, y=.30, r=330, cor=OURO, forca=.28, flicker=.15, vel=1.5),
                  dict(tipo="neblina", faixa=(.65, 1.0), forca=.35, vel=40, cor=(190, 200, 170)),
                  dict(tipo="poeira", area=(.1, 0, .9, .8), n=60)]),
    dict(em="3:e#3", img="08_alfabeto_pena_pergaminho.png", trans="fundir",  # sonho saindo do livro (close)
         cam0=(.36, .68, 1.9, 0, 0, 0), cam1=(.37, .55, 2.0, .02, -.02, .3),
         efeitos=[dict(tipo="faiscas", area=(.2, .2, .6, .9), n=40),
                  dict(tipo="estrelas", area=(0, 0, 1, .7), n=70)]),
    dict(em="3:quanto", img="08_alfabeto_pena_pergaminho.png",              # abre para o céu
         cam0=(.38, .50, 1.35, 0, 0, .1), cam1=(.40, .46, 1.10, .03, -.01, .4),
         efeitos=[dict(tipo="faiscas", area=(.2, .1, .65, .9), n=50),
                  dict(tipo="estrelas", area=(0, 0, 1, .7), n=90),
                  dict(tipo="brilho", x=.377, y=.41, r=140, cor=OURO, forca=.45, flicker=.3, vel=2)]),
    # cena 4
    dict(em="4:", img="13_villa_mondragone_roma.png", trans="chicote",      # rua chuvosa
         cam0=(.42, .50, 1.12, -.035, 0, .1), cam1=(.50, .50, 1.20, .035, 0, .25),
         efeitos=[dict(tipo="brilho", x=.85, y=.48, r=200, cor=AMBAR, forca=.3, flicker=.1, vel=2),
                  dict(tipo="brilho", x=.08, y=.22, r=60, cor=AMBAR, forca=.5, flicker=.15, vel=7),
                  dict(tipo="chuva", n=300, forca=.3)]),
    dict(em="4:vendedor", img="11_rua_europeia_1912.png", trans="fundir",   # Voynich com a lupa
         cam0=(.55, .42, 1.15, 0, 0, .1), cam1=(.60, .32, 1.45, .025, 0, .4),
         efeitos=[dict(tipo="brilho", x=.35, y=.27, r=200, cor=AMBAR, forca=.35, flicker=.12, vel=3),
                  dict(tipo="poeira", area=(.3, 0, 1, .8), n=50)]),
    dict(em="4:comprou", img="12_voynich_livraria_lupa.png", trans="chicote",   # o baú
         cam0=(.45, .55, 1.12, 0, 0, .1), cam1=(.50, .50, 1.30, .03, 0, .4),
         efeitos=[dict(tipo="brilho", x=.40, y=.65, r=260, cor=OURO, forca=.4, flicker=.3, vel=4),
                  dict(tipo="faiscas", area=(.25, .4, .55, .75), n=30),
                  dict(tipo="poeira", area=(.1, 0, 1, .8), n=40)]),
    dict(em="4:padres", img="14_caixa_manuscritos_bau.png", trans="fundir",    # Villa Mondragone
         cam0=(.50, .45, 1.25, .03, 0, .2), cam1=(.50, .50, 1.08, -.03, 0, .1),
         efeitos=[dict(tipo="poeira", area=(0, 0, 1, 1), n=60, cor=(150, 210, 255), sobe=-0.3),
                  dict(tipo="neblina", faixa=(.35, .8), forca=.15, vel=20, cor=(170, 210, 240))]),
]

TEXTOS = [
    dict(tipo="titulo", texto="+600 ANOS", em="1:600", ate="1:nenhum", y=.30, tam=130),
    dict(tipo="titulo", texto="+200 PÁGINAS", em="2:200", ate="2:desenhos", y=.22, tam=110),
    dict(tipo="titulo", texto="MANUSCRITO VOYNICH", em="3:manuscrito", ate="3:e#3", y=.16, tam=120),
    dict(tipo="rotulo", texto="LONDRES, 1912", sub="", em="4:em", ate="4:vendedor", x=.05, y=.12),
    dict(tipo="rotulo", texto="WILFRID VOYNICH", sub="livreiro e caçador de livros raros",
         em="4:chamado", ate="4:comprou", x=.05, y=.14),
    dict(tipo="rotulo", texto="VILLA MONDRAGONE", sub="Frascati, perto de Roma", em="4:numa", dur=2.0, x=.05, y=.14),
]

# (âncora, arquivo em video/painel/sons, volume, duração)
SONS = [
    (0.0, "sub_drop.mp3", .55, 3.0),
    ("1:600", "ep08_vela.mp3", .35, 3.5),
    ("1:linguistas", "ep09_papel.mp3", .35, 1.0),
    ("1:espiões", "teclado_mecanico.mp3", .22, 2.0),
    ("1:inteligência", "teclado_pc.mp3", .25, 1.0),
    ("1:artificial", "ep08_tv_chiado.mp3", .18, 0.8),
    ("2:", "ep09_papel.mp3", .55, 1.6),
    ("2:um", "ep08_pincel.mp3", .45, 3.0),
    ("2:planeta-0.9", "ep09_sn_riser_cordas.mp3", .30, 1.6),
    ("3:manuscrito", "ep09_sn_gongo_cinema.mp3", .45, 4.0),
]
AMBIENTES = [
    ("4:", "chuva_externa.mp3", .35, 2.2),
    ("4:comprou", "ep06_porta_range.mp3", .35, 1.8),
    ("4:padres", "ep06_mata_dia.mp3", .30, 3.2),
]
