"""Registros do Abrigo 03 — montagem da PRÉVIA (versão baixa), sobre o montador do #2 (mesma identidade, imagem
tratada e lupa nas repetições). Contagem regressiva 03-7 → 03-1. Marcações medidas em 09/12 em quadros com grade de
10 % (/tmp/claude-0/reg3/med). Uso: python3 montar.py [--so-audio] [--quadros t1 t2 ...]
saída em $ABRIGO_TMP/Registros03_previa.mp4"""
import os, sys
from pathlib import Path
AQUI = Path(__file__).parent
os.environ.setdefault("ABRIGO_TMP", "/tmp/claude-0/abrigo03")
os.environ.setdefault("ABRIGO_VID", "/tmp/claude-0/reg3/fontes")
sys.path.insert(0, str(AQUI.parents[1] / "registros-01" / "previa")); sys.path.insert(0, str(AQUI))
import importlib.util
import cv2, numpy as np
import motor as M
import sons as S
import sons02 as S2
# o montador do #2 carrega o do #1 (montar01) e liga a imagem tratada e a lupa; usamos a MESMA instância dos dois
_sp2 = importlib.util.spec_from_file_location("montar02", AQUI.parents[1] / "registros-02" / "previa" / "montar.py")
R2 = importlib.util.module_from_spec(_sp2); sys.modules["montar02"] = R2; _sp2.loader.exec_module(R2)
R = sys.modules["montar01"]
from montar01 import (Beat, add, toca, congela, fita, preto, ficha, entra, mesa, etiqueta, dur_fala, falas_dur,
                      fecha_ficha)
from motor import W, H, suave
from montar02 import tela_de, tarja, chega, veredito, respiro, PASSADA
R.tela_de = tela_de

# ---------------------------------------------------------------- fichas 03-X
_orig_fd = R2._orig_fd


def ficha_dados(letra):
    if letra == "?": return _orig_fd("?")
    if letra in M._FICHAS: return M._FICHAS[letra]
    d0 = M.ID / "reg03"; base = M._ler(M.ID / "P4_Ficha_em_Branco.png")
    t = M._ler(d0 / f"03-{letra}_Apenas_Texto.png", True)
    d = dict(base=base, txt=t, ini=M._ler(d0 / f"03-{letra}_Inicio.png"), arq=M._ler(d0 / f"03-{letra}_Arquivado.png"),
             linhas=M._linhas_texto(t[..., 3]))
    M._FICHAS[letra] = d; return d


M.ficha_dados = ficha_dados


def passada(c, trechos, audio=0.8, amb="casa", pico=3.0, g_amb=0.8):
    chave = f"passada_{c['reg']}"
    S.TRILHAS[chave] = lambda d, amb=amb, pico=pico, g=g_amb: S2.passada_som(d, amb, pico, g)
    for k, (a, z) in enumerate(trechos):
        toca(c, a, z, audio=audio, trilha=chave if k == 0 else "mesma", extra=PASSADA, sfx=[(0, "corte")] if k else [])


# ---------------------------------------------------------------- fontes e marcações (% do quadro original)
G = dict(arq="gettysburg.mp4", reg="03-7", cred="Imagens: Greg Yuelling (2020)")
G_NEBL, G_FORMA = (40, 38, 38, 24), (68, 15, 16, 60)
P = dict(arq="pub.mp4", reg="03-5", cred="Imagens: Tyler's Kiln (SWNS), via Inside Edition", recorte=(0, 0, 100, 80))
P_CAD, P_SOL, P_PORTA = (32, 36, 19, 44), (60, 28, 38, 52), (74, 30, 16, 24)      # remedidas 09/12, lupa quadro a quadro
A = dict(arq="amarillo.mp4", reg="03-4", cred="Imagem: Prefeitura de Amarillo")
A_FIG = (73, 37, 9, 21)
T = dict(arq="tennessee.mp4", reg="03-4", cred="Imagens: Ashley Scott, via Kennedy News / Fox News", recorte=(0, 4, 100, 100))
T_BEBE = (57, 55, 15, 33)
IP = dict(arq="igreja_porta.mp4", reg="03-3", cred="Imagens: câmeras de Vila Maú, via DOL")
I1, I2 = (2, 22, 30, 55), (21, 45, 22, 50)
IJ = dict(arq="igreja.mp4", reg="03-3", cred="Imagens: câmeras de Vila Maú, via DOL")
I_JAN = (33, 37, 9, 24)                     # a mancha clara no vidro da esquerda (15 s)
N = dict(arq="nashville.mp4", reg="03-2", cred="Imagens: @joshdean0222 (TikTok)", recorte=(0, 34, 100, 65.5))
N2 = dict(arq="nashville2.mp4", reg="03-2", cred="Imagens: @joshdean0222 (TikTok)", recorte=(0, 34, 100, 65.5))
N_CAMA = (55, 40, 25, 22); N_MENINA = (60, 42, 11, 14)   # a menina indo pra baixo da cama (25,5 s)
E = dict(arq="enfield_fotos.mp4", reg="03-1", cred="Fotos: Graham Morris / Daily Mirror (1977)")
EJ = dict(arq="enfield_fotos.mp4", reg="03-1", cred="Janet Hodgson, adulta (entrevista)")
EG = dict(arq="enfield_fotos.mp4", reg="03-1", cred="Cemitério de Enfield")


def foto(k): return 4.0 * k + 2.0
# fotos: 0 crianças, 1 crianças 2, 2 casa, 3 Daily Mirror, 4 "toy bricks", 5 "terror for family", 6 quarto, 7 Janet no ar,
# 8 Janet arremessada, 9 Janet na cama, 10 Grosse e a cômoda, 11 o quarto, 12 Grosse e Janet, 13 Grosse, 14 Janet adulta,
# 15 lápide da Peggy


def fotos(c, ks, falas, trilha="mesma", z=1.06):
    """sequência de fotos reais com empurrão lento, uma fatia por foto, cortes secos"""
    dur = falas_dur(falas, 2.2 * len(ks)); fatia = dur / len(ks)

    def fn(tl, i):
        k = min(len(ks) - 1, int(tl / fatia)); tk = tl - k * fatia
        zz = 1 + (z - 1) * tk / fatia
        return tela_de(c, foto(ks[k]), "pausa", tl, zz, None, None, 0, None, None, i)
    return add(Beat(dur, fn, falas, [(k * fatia, "corte") for k in range(1, len(ks))], (), trilha))


# ---------------------------------------------------------------- abertura
def selo3(dur, falas):
    fundo = np.zeros((H, W, 3), np.float32); fundo[:] = M.FUNDO_ESCURO

    def fn(tl, i):
        return M.bate_carimbo(fundo, "reg03/P5_REGISTRO_03_transparente.png", min(1.0, tl / 0.16), largura=1100)
    return add(Beat(max(dur, falas_dur(falas)), fn, falas, [(0, "carimbo"), (0, "impacto")], (), "coracao"))


def abertura():
    preto(0.6, trilha=None)
    toca(N, 20.0, 26.0, vel=0.5, falas=[(0.4, "ab1")], z=1.4, alvo=N_CAMA, trilha="drone", sfx=[(0, "sobe")])
    preto(0.3)
    congela(IP, 20.0, falas=[(0.3, "ab2")], minimo=4, marca=dict(caixa=I2, fator=1.3, t0=0.5), z1=1.3, zt0=0.5,
            alvo0=I2, alvo1=I2, trilha="drone")
    preto(0.4)
    cortes = [(G, 33.0, G_FORMA), (P, 7.5, P_SOL), (A, 1.0, A_FIG), (T, 4.5, T_BEBE), (E, foto(7), None)]
    for k, (c, t, cx) in enumerate(cortes):
        mk = dict(caixa=cx, fator=1.4, t0=0.05, seed=20 + k) if cx else None
        add(Beat(0.55, (lambda c, t, mk: lambda tl, i: tela_de(c, t, "pausa", tl, marca=mk, seed=i, volta=tl < 0.06,
                                                                   sem_osd=True))(c, t, mk),
                 sfx=[(0, "corte")] + ([(0.05, "caneta")] if mk else []), trilha="coracao"))
    preto(0.4)
    selo3(2.4, [(0.4, "ab3")])
    b = ficha("03-?", falas=[(0.2, "ab4")], lamp=(5, 2.4, 0.8)); b.sfx.insert(0, (0.0, "clique"))
    mesa([(0.3, "ab5")], tela_fn=lambda tl, i: tela_de(IP, 30.0, "pausa", tl, seed=i, sem_osd=True) // 2,
         trilha="cordas", empurra=0.05, sfx=[(0.0, "liga")])


# ---------------------------------------------------------------- 7 · Gettysburg
def caso7():
    c = G; chega("03-7", "g1", "vento")
    entra(c, 0.0, [(0.3, "g2")], minimo=2.6)
    passada(c, [(0.0, 39.0)], audio=0.8, amb="moto", pico=33.0, g_amb=0.5)
    mesa([(0.3, "g3")], minimo=1.6, tela_fn=lambda tl, i: tela_de(c, 38.5, "pausa", tl, seed=i), empurra=0.06, trilha="vento")
    fita(c, 38.5, 18.0, 0.7)
    toca(c, 18.0, 24.0, vel=0.5, falas=[(0.4, "g4")], marca=dict(caixa=G_NEBL, fator=1.15, t0=0.8, seed=3), trilha="vento")
    fita(c, 24.0, 31.0, 0.5)
    toca(c, 31.0, 34.5, vel=0.4, falas=[(0.3, "g5")], z=1.3, alvo=G_FORMA, trilha="vidro")
    congela(c, 33.0, falas=[(0.3, "g6")], minimo=5, marca=dict(caixa=G_FORMA, fator=1.15, t0=0.35), z0=1.3, z1=1.6,
            zt0=0.5, alvo0=G_FORMA, alvo1=G_FORMA, clarear=0.7, cl_t0=1.0, alvo_cl=G_FORMA, trilha="vento")
    toca(c, 31.5, 37.5, vel=0.5, silencio=True, trilha=None, z=1.3, alvo=G_FORMA)          # de novo, sem fala
    mesa([(0.3, "g7")], tela_fn=lambda tl, i: tela_de(c, 33.0, "pausa", tl, seed=i), empurra=0.07, trilha="vento")
    tarja(congela(c, 33.0, falas=[(0.5, "g8")], minimo=4, marca=dict(caixa=G_FORMA, fator=1.15, t0=-1, pulsa=True),
                  z0=1.4, z1=1.4, alvo0=G_FORMA, alvo1=G_FORMA, clarear=0.7, alvo_cl=G_FORMA, pancada=False,
                  trilha="vento"), "GOTA NO VIDRO OU SOLDADO?")
    veredito("03-7", 2, "g9", trilha="cordas"); respiro()


# ---------------------------------------------------------------- 6 · Tyler's Kiln
def caso6():
    c = P; chega("03-5", "p1", "caixinha")
    passada(c, [(3.0, 25.5)], audio=0.0, amb="casa", pico=13.0, g_amb=0.9)
    mesa([(0.3, "p2")], minimo=1.4, tela_fn=lambda tl, i: tela_de(c, 25.0, "pausa", tl, seed=i), empurra=0.06, trilha="drone")
    fita(c, 25.0, 3.0, 0.7)
    toca(c, 3.0, 5.4, vel=0.4, falas=[(0.4, "p3")], marca=dict(caixa=P_CAD, fator=1.1, t0=0.5, seed=5), trilha="drone")
    toca(c, 5.4, 8.6, vel=0.4, falas=[(0.3, "p4")], marca=dict(caixa=P_SOL, fator=1.05, t0=0.4, seed=6), trilha="drone")
    toca(c, 12.4, 15.6, vel=0.4, falas=[(0.4, "p5")], z=1.6, alvo=P_PORTA, marca=dict(caixa=P_PORTA, fator=1.1, t0=0.8),
         trilha="vidro")
    toca(c, 12.4, 15.6, vel=1.0, z=1.6, alvo=P_PORTA, silencio=True, trilha=None)               # na velocidade real
    mesa([(0.3, "p6")], tela_fn=lambda tl, i: tela_de(c, 13.5, "pausa", tl, seed=i), empurra=0.07, trilha="caixinha")
    congela(c, 19.5, falas=[(0.3, "p7")], minimo=4, z1=1.15, zd=6, pancada=False, trilha="caixinha")
    mesa([(0.3, "p8")], tela_fn=lambda tl, i: tela_de(c, 7.5, "pausa", tl, seed=i), empurra=0.06, trilha="caixinha")
    tarja(congela(c, 7.5, falas=[(0.5, "p9")], minimo=3.5, pancada=False, trilha="caixinha"),
          "VENTO OU O ANTIGO DONO?")
    veredito("03-5", 2, "p10", trilha="caixinha"); respiro()


# ---------------------------------------------------------------- 5 · Amarillo
def caso5():
    c = A; chega("03-4", "z1", "piano")
    passada(c, [(0.0, 6.0)], audio=0.0, amb="rua", pico=2.0, g_amb=1.0)
    fita(c, 6.0, 1.0, 0.5)
    congela(c, 1.0, falas=[(0.3, "z2"), (1.4, "z3")], minimo=7, marca=dict(caixa=A_FIG, fator=1.3, t0=0.6),
            z1=2.6, zt0=1.2, zd=4.0, alvo0=A_FIG, alvo1=A_FIG, clarear=0.6, cl_t0=1.5, alvo_cl=A_FIG, trilha="vidro")
    mesa([(0.3, "z4")], tela_fn=lambda tl, i: tela_de(c, 1.0, "pausa", tl, seed=i), empurra=0.07, trilha="piano")
    congela(c, 1.0, falas=[(0.3, "z5")], minimo=4, z0=1.0, z1=1.8, zt0=0.0, zd=10, alvo0=A_FIG, alvo1=A_FIG,
            pancada=False, trilha="piano")
    tarja(congela(c, 1.0, falas=[(0.5, "z6")], minimo=4, marca=dict(caixa=A_FIG, fator=1.3, t0=-1, pulsa=True),
                  z0=2.6, z1=2.6, alvo0=A_FIG, alvo1=A_FIG, clarear=0.6, alvo_cl=A_FIG, pancada=False, trilha="piano"),
          "O QUE É ISSO?")
    veredito("03-4", 3, "z7", trilha="piano"); respiro()


# ---------------------------------------------------------------- 4 · Elizabethton
def caso4():
    c = T; chega("03-4", "t1", "celesta")
    passada(c, [(0.0, 9.4), (12.8, 39.0)], audio=0.0, amb="casa", pico=4.0, g_amb=0.6)
    fita(c, 39.0, 1.5, 0.7)
    toca(c, 1.5, 2.5, vel=0.5, falas=[(0.3, "t2")], marca=dict(caixa=T_BEBE, fator=1.1, t0=0.6, seed=4), trilha="vidro")
    toca(c, 2.5, 5.0, vel=0.3, falas=[(0.4, "t3")], z=1.3, alvo=T_BEBE, trilha="vidro", sfx=[(2.2, "impacto")])
    toca(c, 5.0, 7.5, vel=0.35, falas=[(0.3, "t4")], z=1.5, alvo=T_BEBE, marca=dict(caixa=T_BEBE, fator=1.1, t0=1.0),
         silencio=True, trilha=None)
    toca(c, 2.0, 7.5, vel=1.0, silencio=True, trilha=None)                                     # na velocidade real
    mesa([(0.3, "t5")], tela_fn=lambda tl, i: tela_de(c, 6.0, "pausa", tl, seed=i), empurra=0.07, trilha="celesta")
    congela(c, 15.0, falas=[(0.3, "t6")], minimo=4, z1=1.1, zd=8, pancada=False, trilha="celesta")
    congela(c, 4.0, falas=[(0.3, "t7")], minimo=3, z1=1.2, alvo0=T_BEBE, alvo1=T_BEBE, pancada=False, trilha="celesta")
    tarja(congela(c, 6.0, falas=[(0.5, "t8")], minimo=3.5, marca=dict(caixa=T_BEBE, fator=1.1, t0=-1, pulsa=True),
                  z0=1.3, z1=1.3, alvo0=T_BEBE, alvo1=T_BEBE, pancada=False, trilha="celesta"),
          "TROPEÇOU OU FOI EMPURRADO?")
    veredito("03-4", 3, "t9", trilha="celesta")
    mesa([(0.3, "t10")], trilha="celesta", empurra=0.05); respiro()


# ---------------------------------------------------------------- 3 · Vila Maú
def caso3():
    c = IP; chega("03-3", "i1", "drone")
    mesa([(0.3, "i2")], tela_fn=lambda tl, i: tela_de(c, 10.0, "pausa", tl, seed=i), empurra=0.06, trilha="drone")
    entra(c, 0.0, [(0.3, "i3")], minimo=2.4)
    passada(c, [(0.0, 36.2)], audio=0.0, amb="rua", pico=1.9, g_amb=1.0)
    fita(c, 36.2, 1.4, 0.7)
    toca(c, 1.4, 2.4, vel=0.15, z=1.2, alvo=I1, silencio=True, trilha=None, sfx=[(0, "sobe")])
    congela(c, 1.9, falas=[(0.6, "i4")], minimo=6, marca=dict(caixa=I1, fator=1.1, t0=0.35), z0=1.2, z1=1.5, zt0=0.6,
            alvo0=I1, alvo1=I1, clarear=0.6, cl_t0=1.2, alvo_cl=I1, trilha="drone")
    congela(c, 20.0, minimo=3.0, marca=dict(caixa=I2, fator=1.15, t0=0.3, seed=8), z1=1.4, zt0=0.4, alvo0=I2, alvo1=I2,
            pancada=True, silencio=True, trilha=None)
    c2 = IJ
    entra(c2, 0.5, [(0.3, "i5")], minimo=2.4)
    passada(c2, [(0.0, 5.0), (5.5, 22.0)], audio=0.0, amb="rua", pico=10.0, g_amb=0.9)
    congela(c2, 15.0, falas=[(0.4, "i6")], minimo=5, marca=dict(caixa=I_JAN, fator=1.3, t0=1.6), z1=2.6, zt0=0.4, zd=1.2,
            alvo0=I_JAN, alvo1=I_JAN, clarear=0.5, cl_t0=1.4, alvo_cl=I_JAN, trilha="vidro")
    mesa([(0.3, "i7")], tela_fn=lambda tl, i: tela_de(c, 1.9, "pausa", tl, seed=i), empurra=0.07, trilha="drone")
    congela(c, 1.9, falas=[(0.3, "i8")], minimo=4, z1=1.3, alvo0=I1, alvo1=I1, pancada=False, trilha="drone")
    tarja(congela(c, 1.9, falas=[(0.5, "i9")], minimo=4, marca=dict(caixa=I1, fator=1.1, t0=-1, pulsa=True),
                  z0=1.3, z1=1.3, alvo0=I1, alvo1=I1, clarear=0.6, alvo_cl=I1, pancada=False, trilha="drone"),
          "VOCÊ PASSARIA NA FRENTE DESSA IGREJA DE MADRUGADA?")
    veredito("03-3", 4, "i10", trilha="drone"); respiro()


# ---------------------------------------------------------------- 2 · Nashville
def caso2():
    c = N; chega("03-2", "n1", "bip")
    entra(c, 0.0, [(0.3, "n2")], minimo=2.6)
    passada(c, [(0.0, 43.0)], audio=0.0, amb="quarto", pico=24.0, g_amb=1.0)
    mesa([(0.3, "n3")], minimo=1.6, tela_fn=lambda tl, i: tela_de(c, 42.5, "pausa", tl, seed=i), empurra=0.06, trilha="bip")
    fita(c, 42.5, 4.0, 0.8)
    toca(c, 4.0, 16.0, vel=1.0, falas=[(0.4, "n4")], z=1.3, alvo=N_CAMA, trilha="bip")
    toca(c, 18.0, 31.0, vel=0.5, falas=[(0.5, "n5")], z=1.5, alvo=N_CAMA, silencio=True, trilha=None)
    congela(c, 25.5, falas=[(0.4, "n6")], minimo=4, marca=dict(caixa=N_MENINA, fator=1.2, t0=0.4), z0=1.5, z1=1.9,
            alvo0=N_MENINA, alvo1=N_MENINA, clarear=0.5, cl_t0=1.0, alvo_cl=N_MENINA, trilha="bip")
    mesa([(0.3, "n7")], tela_fn=lambda tl, i: tela_de(c, 26.0, "pausa", tl, seed=i), empurra=0.07, trilha="bip")
    entra(N2, 0.0, [(0.3, "n8")], minimo=6.0)
    toca(N2, 0.0, 6.0, silencio=True, trilha=None, extra=PASSADA)
    mesa([(0.3, "n9")], tela_fn=lambda tl, i: tela_de(c, 24.0, "pausa", tl, seed=i), empurra=0.06, trilha="bip")
    tarja(congela(c, 25.5, falas=[(0.5, "n10")], minimo=4, marca=dict(caixa=N_MENINA, fator=1.2, t0=-1, pulsa=True),
                  z0=1.7, z1=1.7, alvo0=N_MENINA, alvo1=N_MENINA, pancada=False, trilha="bip"),
          "ENGATINHOU OU FOI PUXADA?")
    veredito("03-2", 5, "n11", trilha="bip"); respiro()


# ---------------------------------------------------------------- 1 · Enfield (só fotos, recortes e áudio reais)
LEG = [(0.0, 3.5, "— E o sr. Grosse perguntou: de onde você vem?"), (4.6, 8.0, "— Eu vim do túmulo.")]


def fita1977():
    """o áudio real de 1977 (featurette, 396,6–404,4 s) sobre o preto, com a tarja e a legenda em português"""
    t0, t1 = 396.6, 404.4; dur = t1 - t0 + 1.2

    def fn(tl, i):
        img = np.zeros((H, W, 3), np.uint8); img[:] = (12, 12, 14)
        M.texto(img, "GRAVADO NA CASA · ENFIELD, 1977", (W // 2, 330), 64, ancora="mm", cor=(200, 200, 200))
        # onda simples, do próprio áudio
        x = np.arange(0, W - 400, 6); amp = 40 + 30 * np.sin(x * 0.05 + tl * 9) * np.sin(tl * 3.1 + x * 0.013)
        for xx, a in zip(x, amp): cv2.line(img, (200 + int(xx), 560 - int(a)), (200 + int(xx), 560 + int(a)), (60, 60, 200), 3)
        for a, b, s in LEG:
            if a <= tl - 0.3 <= b: M.texto(img, s, (W // 2, 880), 56, ancora="mm", cor=(240, 240, 240))
        return img
    add(Beat(dur, fn, (), [], [(0.3, "enfield.mp4", t0, t1, 1.0, 1.4, False)], None, True))


def caso1():
    c = E; chega("03-1", "e1", "drone_cordas")
    fotos(c, [0, 1, 2], [(0.3, "e2")], trilha="cordas")
    fotos(c, [5, 6], [(0.3, "e3")], trilha="cordas")
    fotos(c, [3, 4], [(0.3, "e4")], trilha="drone")
    congela(c, foto(6), falas=[(0.3, "e5")], minimo=3, z1=1.15, zd=6, pancada=False, trilha="drone")
    add(Beat(4 * 1.5, lambda tl, i: tela_de(c, foto([10, 11, 7, 8][min(3, int(tl / 1.5))]), "normal", tl,
                                                      extra=PASSADA, seed=i), (), [(1.5 * k, "corte") for k in range(1, 4)],
             (), None, True))
    congela(c, foto(7), falas=[(0.5, "e6")], minimo=5, z1=1.35, zt0=0.5, zd=5, clarear=0.3, trilha="drone")
    fotos(c, [12, 13, 9], [(0.3, "e7")], trilha="drone")
    preto(0.6, falas=[(0.1, "e8")], silencio=True)
    preto(1.2)
    fita1977()
    preto(0.4)
    congela(c, foto(13), falas=[(0.3, "e9")], minimo=4, z1=1.2, zd=8, pancada=False, trilha="drone")
    fotos(c, [2, 6], [(0.3, "e10")], trilha="drone")
    congela(EJ, foto(14), falas=[(0.3, "e11")], minimo=4, z1=1.12, zd=10, pancada=False, trilha="cordas")
    congela(EG, foto(15), falas=[(0.3, "e12")], minimo=4, z1=1.15, zd=8, pancada=False, trilha="cordas")
    tarja(congela(c, foto(7), falas=[(0.5, "e13")], minimo=3.5, z0=1.35, z1=1.35, pancada=False, trilha="drone_cordas"),
          "VOCÊ DORMIRIA NESSA CASA?")
    veredito("03-1", 5, "e14", trilha="drone_cordas")


# ---------------------------------------------------------------- fecho
def fecho():
    tf = lambda tl, i: tela_de(IP, 1.9, "pausa", tl, seed=i, sem_osd=True)
    mesa([(0.5, "f1"), (1.2 + dur_fala("f1"), "f2")], tela_fn=tf, fichas=5, trilha="drone_cordas", empurra=0.05)
    add(Beat(1.5, lambda tl, i: M.cena("P10", tf(tl, i)), (), [(0.0, "clique")], (), None, True))
    preto(0.8)
    d3, d4 = dur_fala("f3"), dur_fala("f4"); t1 = 0.6 + d3 + 0.5

    def aviso(tl, i):
        n = 0 if tl < t1 else 1; t0 = 0 if n == 0 else t1
        return (M.tela_aviso(n) * suave((tl - t0) / 0.6)).astype(np.uint8)
    add(Beat(t1 + d4 + 4.0, aviso, [(0.6, "f3"), (t1 + 0.2, "f4")], [], (), "drone_cordas"))


def montar_tl():
    R.TL.clear(); abertura(); caso6(); caso5(); caso3(); caso2(); caso1(); fecho()   # 03-7 e 03-4 cortados: não dá pra ver nada
    t = 0.0
    for b in R.TL: b.ini = t; t += b.dur
    return t


R.montar_tl = montar_tl

if __name__ == "__main__":
    import subprocess
    from multiprocessing import Pool
    total = montar_tl(); nq = int(total * M.FPS)
    print(f"duração {total / 60:.1f} min, {len(R.TL)} trechos, {nq} quadros", flush=True)
    t = 0
    for nome in ("abertura", "caso7", "caso6", "caso5", "caso4", "caso3", "caso2", "caso1"):
        pass
    if "--quadros" in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1:]]:
            cv2.imwrite(str(R.TMP / f"q_{t:07.2f}.jpg"), R.quadro(int(t * M.FPS)), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    aud = R.montar_audio(total); print("áudio ok", flush=True)
    if "--so-audio" in sys.argv: sys.exit()
    np_ = int(os.environ.get("PARTES", "4")); cortes = np.linspace(0, nq, np_ + 1).astype(int)
    partes = [(k, cortes[k], cortes[k + 1], str(R.TMP / f"parte{k}.mp4")) for k in range(np_)]
    with Pool(np_) as pool: arqs = pool.map(R.render_parte, partes)
    lst = R.TMP / "lista.txt"; lst.write_text("".join(f"file '{a}'\n" for a in arqs))
    saida = R.TMP / "Registros03_previa.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(aud),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(saida)], check=True)
    for a in arqs: os.remove(a)
    print("ok", saida, flush=True)
