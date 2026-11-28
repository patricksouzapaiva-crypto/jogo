"""Capas do O QUE É A CRIATURA? #2 — Obsessão (28/11), no estilo aprovado do #1 (capas v4): quadro REAL do filme
(publicacao/quadros, fora do git), cor forte, o sujeito recortado com brilho, Montserrat Black com degradê, contorno
grosso, sombra 3D e o nome numa tarja vermelha. Uma capa para cada título do teste A/B (ver TITULOS.md).
Uso: python3 gerar_capas.py"""
from capas_base import *  # noqa: F401,F403

# A — a Nikki ensanguentada, sorrindo (o fim do filme): "O QUE ENTROU NELA?" ↔ "O Que É a Criatura?"
im = base("q_6200.5.png", 0.30, 0.40, 1.35, limpar=4, luz=1.9)
im = grade(im, sat=1.3, contraste=1.22, brilho=1.18, tinta=(1.06, 0.97, 0.92), gama=0.85)
mk = recorte(im, "f_sorriso")
im = brilho_em_volta(im, mk, (255, 30, 20), 14, 0.6)
im = vinheta(lado_escuro(im, "esq", 0.55, 0.9), 0.4, 0.7)
c = letreiro(im, [("O QUE", MONT, 118, BRANCO), ("ENTROU", MONT, 128, OURO), ("NELA?", MONT, 128, OURO)], 40, 170, entre=1.0)
tarja(c, "OBSESSÃO", 40, 60, 50)
salvar(c, "capa_A_sorriso.jpg")

# B — a Nikki parada no meio da sala, o dia inteiro: "A MALDIÇÃO REAL" ↔ "a maldição real de 1.700 anos"
im = base("q_3897.png", 0.5, 0.45, 1.35, limpar=4, luz=1.7)
im = grade(im, sat=1.25, contraste=1.25, brilho=1.15, tinta=(1.04, 0.98, 0.94), gama=0.85)
mk = recorte(im, "f_sala")
im = brilho_em_volta(im, mk, (255, 40, 20), 12, 0.55)
im = vinheta(lado_escuro(im, "dir", 0.5, 0.88), 0.35, 0.4)
c = letreiro(im, [("A MALDIÇÃO", MONT, 92, BRANCO), ("REAL", MONT, 170, SANGUE)], W - 40, 200, alinhar="dir", entre=1.0,
             brilho=(230, 20, 40))
tarja(c, "OBSESSÃO", W - 340, 60, 50, giro=3)
tarja(c, "HÁ 1.700 ANOS", W - 420, 560, 40, giro=-2)
salvar(c, "capa_B_maldicao.jpg")

# C — a caixinha "One Wish Willow": "MAGIA REAL" ↔ "O que é o galho de Obsessão? A magia real"
im = base("q_598.png", 0.5, 0.36, 1.3, limpar=3, luz=1.5)
im = grade(im, sat=1.4, contraste=1.25, brilho=1.15, tinta=(1.05, 0.98, 0.92), gama=0.85)
im = vinheta(im, 0.5, 0.5, 0.45)
c = letreiro(im, [("O GALHO", MONT, 110, BRANCO), ("EXISTE", MONT, 140, OURO)], W / 2, 40, alinhar="centro", entre=1.0)
tarja(c, "OBSESSÃO", 40, 600, 50)
salvar(c, "capa_C_galho.jpg")
