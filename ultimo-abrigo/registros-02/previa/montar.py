"""Registros do Abrigo 02 — montagem da PRÉVIA, sobre o motor e o montador do #1 (mesma identidade: mesa P1/P1b,
fichas sobre o mata-borrão, tubo, OSD VT323, marcação à mão, carimbos P5, aviso final).
Formato do #2: cada registro CHEGA (ficha 02-X datilografada), o Vigia dá o contexto, o vídeo RODA INTEIRO com o som
original e sem narração ("1ª PASSADA · SEM CORTES"), depois a fita volta, as partes sinistras repetem devagar com
UMA marcação por vez, vem a pergunta (tarja na tela) e o veredito de lamparinas, e bate ARQUIVADO.
Uso: python3 montar.py [--so-audio] [--quadros t1 t2 ...]   saída em $ABRIGO_TMP/Registros02_previa.mp4"""
import os, sys
from pathlib import Path
AQUI = Path(__file__).parent
os.environ.setdefault("ABRIGO_TMP", "/tmp/claude-0/abrigo02")
os.environ.setdefault("ABRIGO_VID", str(AQUI.parents[2] / "previas" / "registros02" / "fontes"))
sys.path.insert(0, str(AQUI.parents[1] / "registros-01" / "previa")); sys.path.insert(0, str(AQUI))
import cv2, numpy as np
import motor as M
import sons as S
import sons02 as S2
import importlib.util
_sp = importlib.util.spec_from_file_location("montar01", AQUI.parents[1] / "registros-01" / "previa" / "montar.py")
R = importlib.util.module_from_spec(_sp); sys.modules["montar01"] = R; _sp.loader.exec_module(R)
from montar01 import (Beat, add, toca, congela, fita, preto, ficha, entra, mesa, etiqueta, dur_fala, falas_dur,
                    fecha_ficha, tela_de)
from motor import W, H, suave
from falas import BLOCOS

# ---------------------------------------------------------------- fichas 02-X (o "?" da Escala é o do #1)
_orig_fd = M.ficha_dados


def ficha_dados(letra):
    if letra == "?": return _orig_fd("?")
    if letra in M._FICHAS: return M._FICHAS[letra]
    d0 = M.ID / "reg02"; base = M._ler(M.ID / "P4_Ficha_em_Branco.png")
    t = M._ler(d0 / f"02-{letra}_Apenas_Texto.png", True)
    d = dict(base=base, txt=t, ini=M._ler(d0 / f"02-{letra}_Inicio.png"), arq=M._ler(d0 / f"02-{letra}_Arquivado.png"),
             linhas=M._linhas_texto(t[..., 3]))
    M._FICHAS[letra] = d; return d


M.ficha_dados = ficha_dados
PASSADA = "1ª PASSADA · SEM CORTES"

# ---------------------------------------------------------------- fontes (marcações em % do quadro original)
A = dict(arq="icoaraci.mp4", reg="02-A", cred="Imagens: via O Liberal (Twitter)")
IC = [(5.0, 37, 47, 6, 8), (5.5, 54, 46, 7, 11), (6.0, 51, 45, 10, 15), (6.5, 65, 41, 18, 25), (7.0, 19, 51, 28, 32),
      (7.5, 29, 51, 16, 23), (8.0, 45, 47, 10, 15)]
A_FIG, A_LONGE = (19, 51, 28, 32), (37, 47, 6, 8)
B = dict(arq="fim_da_festa.mp4", reg="02-B", cred="Imagens: canal betouchoa (YouTube)")
B_ROSTO, B_TIO = (38.5, 34, 7, 15), (40, 38, 18, 40)
C = dict(arq="fresno.mp4", reg="02-C", cred="Imagens: família Gomez, via Inside Edition")
C_FIG = (29, 8, 13, 68)
D = dict(arq="escada_tiktok.mp4", reg="02-D", cred="Imagens: @chlohartx (TikTok)")
D_VIDRO = (27, 24, 13, 15)
E = dict(arq="gallinger.mp4", reg="02-E", cred="Imagens: Kathy Gallinger", recorte=(0, 21.2, 100, 78.8))
E_BONECAS, E_GATO = (3, 49, 33, 26), (60, 54, 36, 14)
F = dict(arq="porao_snapchat.mp4", reg="02-F", cred="Imagens: Snapchat, autor desconhecido", recorte=(33.6, 0, 66.4, 100))
F_ROSTO = (48.3, 30, 4, 10)
G = dict(arq="nevada.mp4", reg="02-G", cred="Imagens: Tori McKenzie, via Kennedy News / Sky News", recorte=(0, 10, 100, 78))
G_FIG_A, G_FIG_B = (43, 4, 20, 48), (6, 8, 18, 58)


def tarja(b, s, t0=0.4):
    base = b.fn; b.fn = lambda tl, i: etiqueta(base(tl, i), s, suave((tl - t0) / 0.3)); return b


def passada(c, trechos, audio=0.8, amb="casa", pico=3.0, g_amb=0.8):
    """o vídeo inteiro, com o som original, sem narração; cortes secos entre trechos de câmera. Por baixo, o ambiente
    da cena e o leito que sobe até o momento em que a coisa aparece (pico, em s desde o início da passada)."""
    chave = f"passada_{c['reg']}"
    S.TRILHAS[chave] = lambda d, amb=amb, pico=pico, g=g_amb: S2.passada_som(d, amb, pico, g)
    for k, (a, z) in enumerate(trechos):
        toca(c, a, z, audio=audio, trilha=chave if k == 0 else "mesma", extra=PASSADA,
             sfx=[(0, "corte")] if k else [])


def chega(reg, fid, trilha):
    """o registro chega: a ficha é datilografada enquanto o Vigia apresenta"""
    ficha(reg, falas=[(0.8, fid)], trilha=trilha)


def veredito(reg, n, fid, trilha="mesma"):
    fecha_ficha(reg, [], n, 0.6, fid, trilha=trilha, t_fala=0.4)


def respiro():
    preto(0.5, sfx=[(0.05, "fita")])


# ---------------------------------------------------------------- abertura
def selo2(dur, falas):
    fundo = np.zeros((H, W, 3), np.float32); fundo[:] = M.FUNDO_ESCURO

    def fn(tl, i):
        return M.bate_carimbo(fundo, "reg02/P5_REGISTRO_02_transparente.png", min(1.0, tl / 0.16), largura=1100)
    return add(Beat(max(dur, falas_dur(falas)), fn, falas, [(0, "carimbo"), (0, "impacto")], (), "coracao"))


def abertura():
    preto(0.6, trilha=None)
    toca(F, 16.9, 17.98, vel=0.5, z=1.6, alvo=F_ROSTO, silencio=True, trilha=None, sfx=[(0, "sobe")])
    congela(F, 17.9, falas=[(0.5, "ab1")], minimo=4.0, marca=dict(caixa=F_ROSTO, fator=1.9, t0=0.3), z0=1.6, z1=3.2,
            zt0=0.4, zd=3.0, alvo0=F_ROSTO, alvo1=F_ROSTO, clarear=0.6, cl_t0=1.0, alvo_cl=F_ROSTO, trilha="drone")
    preto(0.5)
    cortes = [(A, 7.0, A_FIG), (B, 16.0, B_ROSTO), (C, 39.0, C_FIG), (D, 12.25, D_VIDRO), (E, 10.0, E_BONECAS),
              (G, 16.0, G_FIG_A)]
    for k, (c, t, cx) in enumerate(cortes):
        add(Beat(0.55, (lambda c, t, cx, k: lambda tl, i: tela_de(c, t, "pausa", tl, marca=dict(caixa=cx, fator=1.4,
                 t0=0.05, seed=20 + k), seed=i, volta=tl < 0.06, sem_osd=True))(c, t, cx, k),
                 sfx=[(0, "corte"), (0.05, "caneta")], trilha="coracao"))
    preto(0.4)
    selo2(2.4, [(0.5, "ab2")])
    mesa([(0.3, "ab3")], trilha="coracao", empurra=0.07)
    b = ficha("02-?", falas=[(0.2, "ab4")], lamp=(5, 2.4, 0.8)); b.sfx.insert(0, (0.0, "clique"))
    mesa([(0.3, "ab5")], tela_fn=lambda tl, i: tela_de(A, 2.0, "pausa", tl, seed=i, sem_osd=True) // 2,
         trilha="cordas", empurra=0.05, sfx=[(0.0, "liga")])


# ---------------------------------------------------------------- os sete registros
def caso1():
    c = A; chega("02-A", "a1", "vento")
    entra(c, 0.4, [(0.3, "a2")], minimo=2.4)
    passada(c, [(0.4, 9.1)], audio=0.0, amb="moto", pico=4.6, g_amb=1.0)
    mesa([(0.3, "a3")], tela_fn=lambda tl, i: tela_de(c, 9.0, "pausa", tl, seed=i), empurra=0.06, trilha="vento")
    fita(c, 9.0, 4.6, 0.7)
    congela(c, 5.0, falas=[(0.5, "a4")], minimo=4, marca=dict(caixa=A_LONGE, fator=2.2, t0=0.35), z1=2.0, zt0=0.8,
            alvo0=A_LONGE, alvo1=A_LONGE, clarear=0.7, cl_t0=1.2, alvo_cl=A_LONGE, trilha="vento")
    toca(c, 5.0, 7.0, vel=0.25, falas=[(0.4, "a5")], segue=dict(chaves=IC, fator=1.5), trilha="vidro")
    congela(c, 7.0, falas=[(1.0, "a6")], minimo=6, marca=dict(caixa=A_FIG, fator=1.3, t0=0.35), z1=1.5, zt0=0.6,
            alvo0=A_FIG, alvo1=A_FIG, clarear=0.8, cl_t0=1.4, alvo_cl=A_FIG, silencio=True, trilha=None)
    toca(c, 4.5, 8.6, vel=0.5, segue=dict(chaves=IC, fator=1.5), trilha="vidro")             # de novo, sem fala
    mesa([(0.3, "a7")], tela_fn=lambda tl, i: tela_de(c, 7.0, "pausa", tl, seed=i), empurra=0.07, trilha="vento")
    congela(c, 7.0, falas=[(0.3, "a8")], minimo=3, z1=1.3, alvo0=A_FIG, alvo1=A_FIG, pancada=False, trilha="vento")
    tarja(congela(c, 7.0, falas=[(0.6, "a9")], minimo=4, marca=dict(caixa=A_FIG, fator=1.3, t0=-1, pulsa=True),
                  z0=1.5, z1=1.5, alvo0=A_FIG, alvo1=A_FIG, clarear=0.8, alvo_cl=A_FIG, pancada=False, trilha="vento"),
          "VISAGEM OU PEGADINHA?")
    veredito("02-A", 3, "a10", trilha="cordas"); respiro()


def caso2():
    c = B; chega("02-B", "b1", "caixinha")
    entra(c, 0.0, [(0.3, "b2")], minimo=2.4)
    passada(c, [(0.0, 34.4)], amb="casa", pico=15.4, g_amb=0.4)
    mesa([(0.3, "b3")], tela_fn=lambda tl, i: tela_de(c, 34.0, "pausa", tl, seed=i), empurra=0.06, trilha="drone")
    fita(c, 34.0, 12.5, 0.8)
    toca(c, 12.5, 15.4, vel=0.5, falas=[(0.4, "b4")], marca=dict(caixa=B_TIO, fator=1.2, t0=0.6, seed=7), trilha="drone")
    toca(c, 15.4, 16.0, vel=0.25, falas=[(0.3, "b5")], z=1.4, alvo=B_ROSTO, silencio=True, trilha=None, sfx=[(0, "sobe")])
    congela(c, 16.0, falas=[(1.2, "b6")], minimo=5, marca=dict(caixa=B_ROSTO, fator=1.7, t0=0.35), z0=1.4, z1=2.6,
            zt0=0.6, zd=2.5, alvo0=B_ROSTO, alvo1=B_ROSTO, clarear=0.8, cl_t0=1.4, alvo_cl=B_ROSTO, silencio=True,
            trilha=None)
    toca(c, 15.0, 17.0, vel=0.35, z=1.6, alvo=B_ROSTO, silencio=True, trilha=None)               # repete, sem fala
    toca(c, 20.5, 34.4, falas=[(0.3, "b7")], audio=0.5, trilha="drone")
    congela(c, 33.0, falas=[(0.3, "b8")], minimo=2.4, pancada=True, silencio=True, trilha=None)
    tarja(congela(c, 16.0, falas=[(0.5, "b9")], minimo=4, marca=dict(caixa=B_ROSTO, fator=1.7, t0=-1, pulsa=True),
                  z0=2.6, z1=2.6, alvo0=B_ROSTO, alvo1=B_ROSTO, clarear=0.8, alvo_cl=B_ROSTO, pancada=False,
                  trilha="caixinha"), "QUANTAS PESSOAS TINHA NA CASA?")
    veredito("02-B", 4, "b10", trilha="caixinha"); respiro()


def caso3():
    c = C; chega("02-C", "c1", "piano")
    entra(c, 22.0, [(0.3, "c2")], minimo=2.2)
    passada(c, [(22.0, 30.3), (36.5, 41.3)], audio=0.0, amb="rua", pico=3.0, g_amb=1.0)
    fita(c, 41.3, 37.5, 0.6)
    toca(c, 37.5, 41.3, vel=0.4, falas=[(0.4, "c3")], trilha="vidro")
    congela(c, 39.0, falas=[(0.4, "c4")], minimo=4, marca=dict(caixa=C_FIG, fator=1.25, t0=0.35), z1=1.5, zt0=0.6,
            alvo0=C_FIG, alvo1=C_FIG, trilha="vidro")
    toca(c, 24.5, 30.3, vel=0.5, z=1.5, alvo=(30, 40, 10, 25), silencio=True, trilha=None)        # a passada de longe, devagar
    mesa([(0.3, "c5")], tela_fn=lambda tl, i: tela_de(c, 39.0, "pausa", tl, seed=i), empurra=0.07, trilha="piano")
    tarja(congela(c, 39.0, falas=[(0.5, "c6")], minimo=4, marca=dict(caixa=C_FIG, fator=1.25, t0=-1, pulsa=True),
                  z0=1.5, z1=1.5, alvo0=C_FIG, alvo1=C_FIG, pancada=False, trilha="piano"), "BONECO NO FIO?")
    veredito("02-C", 3, "c7", trilha="piano"); respiro()


def caso4():
    c = D; chega("02-D", "d1", "celesta")
    entra(c, 0.0, [(0.3, "d2")], minimo=2.4)
    passada(c, [(0.0, 15.0)], audio=0.6, amb="casa", pico=12.0, g_amb=0.3)
    fita(c, 15.0, 11.0, 0.6)
    congela(c, 11.0, falas=[(0.3, "d3")], minimo=3.5, z1=2.2, zt0=0.3, alvo0=D_VIDRO, alvo1=D_VIDRO, trilha="vidro")
    toca(c, 11.0, 12.7, vel=0.4, falas=[(0.4, "d4")], z=2.2, alvo=D_VIDRO, marca=dict(caixa=D_VIDRO, fator=1.3, t0=1.5),
         trilha="vidro")
    toca(c, 11.0, 12.7, vel=0.4, z=2.2, alvo=D_VIDRO, clarear=0.8, alvo_cl=D_VIDRO, silencio=True, trilha=None,
         marca=dict(caixa=D_VIDRO, fator=1.3, t0=-1))
    mesa([(0.3, "d5")], tela_fn=lambda tl, i: tela_de(c, 12.25, "pausa", tl, seed=i), empurra=0.06, trilha="celesta")
    tarja(congela(c, 12.25, falas=[(0.5, "d6")], minimo=3.5, z1=2.2, alvo0=D_VIDRO, alvo1=D_VIDRO,
                  marca=dict(caixa=D_VIDRO, fator=1.3, t0=-1, pulsa=True), pancada=False, trilha="celesta"),
          "CACHORRO, LUZ OU NÃO ESTAVA SOZINHA?")
    veredito("02-D", 2, "d7", trilha="celesta")
    mesa([(0.3, "d8")], trilha="celesta", empurra=0.05); respiro()


def caso5():
    c = E; chega("02-E", "e1", "caixinha")
    entra(c, 0.5, [(0.3, "e2")], minimo=2.6)
    passada(c, [(0.5, 5.2), (6.9, 15.1)], amb="porao", pico=9.3, g_amb=0.6)
    fita(c, 15.0, 7.0, 0.6)
    toca(c, 7.0, 10.0, vel=0.5, falas=[(0.3, "e3")], marca=dict(caixa=E_GATO, fator=1.25, t0=0.5, seed=5), trilha="vento")
    congela(c, 10.0, falas=[(0.3, "e4")], minimo=3.5, marca=dict(caixa=E_BONECAS, fator=1.2, t0=0.4), z1=1.4, zt0=0.6,
            alvo0=E_BONECAS, alvo1=E_BONECAS, clarear=0.6, cl_t0=1.0, alvo_cl=E_BONECAS, trilha="vento")
    toca(c, 10.5, 12.8, vel=0.4, falas=[(0.4, "e5")], silencio=True, trilha=None, sfx=[(1.6, "impacto")])
    toca(c, 10.5, 12.8, vel=1.0, silencio=True, trilha=None)                                     # de novo, na velocidade real
    mesa([(0.3, "e6")], tela_fn=lambda tl, i: tela_de(c, 10.0, "pausa", tl, seed=i), empurra=0.06, trilha="caixinha")
    tarja(congela(c, 10.0, falas=[(0.5, "e7")], minimo=3.5, z1=1.4, alvo0=E_BONECAS, alvo1=E_BONECAS,
                  marca=dict(caixa=E_BONECAS, fator=1.2, t0=-1, pulsa=True), pancada=False, trilha="caixinha"),
          "VOCÊ FICARIA COM ELAS?")
    veredito("02-E", 3, "e8", trilha="caixinha"); respiro()


def caso6():
    c = F; chega("02-F", "f1", "drone")
    entra(c, 0.0, [(0.3, "f2")], minimo=2.4)
    passada(c, [(0.0, 17.98)], amb="porao", pico=17.6, g_amb=0.8)
    fita(c, 17.98, 16.6, 0.6)
    toca(c, 16.6, 17.9, vel=0.35, falas=[(0.3, "f3")], trilha="drone")
    congela(c, 17.9, falas=[(1.0, "f4")], minimo=5, marca=dict(caixa=F_ROSTO, fator=1.9, t0=0.35), z1=2.4, zt0=0.6,
            alvo0=F_ROSTO, alvo1=F_ROSTO, clarear=0.7, cl_t0=1.4, alvo_cl=F_ROSTO, silencio=True, trilha=None)
    toca(c, 17.0, 17.98, vel=0.3, z=1.3, alvo=F_ROSTO, falas=[(0.3, "f5")], trilha="drone")
    mesa([(0.3, "f6")], tela_fn=lambda tl, i: tela_de(c, 17.9, "pausa", tl, seed=i), empurra=0.07, trilha="drone")
    tarja(congela(c, 17.9, falas=[(0.5, "f7")], minimo=4, marca=dict(caixa=F_ROSTO, fator=1.9, t0=-1, pulsa=True),
                  z0=3.2, z1=3.2, alvo0=F_ROSTO, alvo1=F_ROSTO, clarear=0.7, alvo_cl=F_ROSTO, pancada=False,
                  trilha="drone"), "REFLEXO, MONTAGEM OU ALGUÉM?")
    veredito("02-F", 4, "f8", trilha="drone"); respiro()


def caso7():
    c = G; chega("02-G", "g1", "bip")
    entra(c, 14.5, [(0.3, "g2")], minimo=3.0)
    passada(c, [(14.5, 17.5), (25.0, 28.0), (56.5, 59.5)], audio=0.0, amb="quarto", pico=1.5, g_amb=1.0)
    congela(c, 16.0, falas=[(0.6, "g3")], minimo=4.5, marca=dict(caixa=G_FIG_A, fator=1.02, t0=0.35), z1=1.6, zt0=0.6,
            alvo0=G_FIG_A, alvo1=G_FIG_A, clarear=0.6, cl_t0=1.2, alvo_cl=G_FIG_A, silencio=True, trilha=None)
    congela(c, 16.0, falas=[(0.3, "g4")], minimo=3, z0=1.6, z1=2.3, zt0=0.0, zd=5.0, alvo0=G_FIG_A,
            alvo1=(48, 6, 10, 18), pancada=False, trilha="bip")
    congela(c, 26.0, falas=[(0.3, "g5")], minimo=3, marca=dict(caixa=G_FIG_B, fator=1.2, t0=0.5, seed=9), z1=1.2,
            zt0=0.3, alvo0=G_FIG_B, alvo1=G_FIG_B, pancada=False, trilha="bip")
    congela(c, 16.0, falas=[(0.3, "g6")], minimo=3, z0=1.6, z1=1.9, zt0=0.0, zd=6, alvo0=G_FIG_A, alvo1=G_FIG_A,
            clarear=0.6, alvo_cl=G_FIG_A, pancada=True, silencio=True, trilha=None)
    tarja(congela(c, 16.0, falas=[(0.5, "g7")], minimo=4.5, marca=dict(caixa=G_FIG_A, fator=1.02, t0=-1, pulsa=True),
                  z0=1.6, z1=1.6, alvo0=G_FIG_A, alvo1=G_FIG_A, clarear=0.6, alvo_cl=G_FIG_A, pancada=False,
                  trilha="bip"), "VOCÊ IA QUERER SABER QUEM ERA?")
    veredito("02-G", 5, "g8", trilha="bip")


# ---------------------------------------------------------------- fecho (P9 + ARQUIVADO, P10, carimbo vazio, aviso)
def fecho():
    tf = lambda tl, i: tela_de(F, 17.9, "pausa", tl, seed=i, sem_osd=True)
    mesa([(0.5, "z1"), (1.3 + dur_fala("z1"), "z2"), (2.0 + dur_fala("z1") + dur_fala("z2"), "z3")], tela_fn=tf,
         fichas=6, trilha="drone_cordas", empurra=0.05)
    d4 = falas_dur([(0.3, "z4")], 4.0)

    def p9(tl, i):
        img = M.cena("P9", tf(tl, i))
        return M.bate_carimbo(img.astype(np.float32), "P5_ARQUIVADO_transparente.png",
                              suave((tl - d4 + 1.4) / 0.14) if tl > d4 - 1.4 else 0, largura=430, cx=952, cy=835, ang=4)
    add(Beat(d4, p9, [(0.3, "z4")], [(d4 - 1.4, "carimbo")], (), "drone_cordas"))
    add(Beat(1.5, lambda tl, i: M.cena("P10", tf(tl, i)), (), [(0.0, "clique")], (), None, True))
    preto(1.0)
    fundo = np.zeros((H, W, 3), np.float32); fundo[:] = M.FUNDO_ESCURO
    final = M.png("Fecho_Carimbo_Vazio.png")[..., :3]

    def vazio(tl, i):
        k = (tl - 0.2) / 0.16
        if k >= 1.4: return final.copy()
        img = M.bate_carimbo(fundo, "P5_Vazio_transparente.png", min(1.0, k), largura=760)
        return cv2.addWeighted(final, (k - 1) / 0.4, img, 1 - (k - 1) / 0.4, 0) if k > 1 else img
    add(Beat(2.6, vazio, (), [(0.2, "carimbo")], (), None, True))
    d5 = dur_fala("z5"); txt = [x for k, x in BLOCOS["fecho"] if k == "z5"][0]
    t1 = 0.6 + d5 * txt.index("Se você") / len(txt)

    def aviso(tl, i):
        n = 0 if tl < t1 else 1; t0 = 0 if n == 0 else t1
        return (M.tela_aviso(n) * suave((tl - t0) / 0.6)).astype(np.uint8)
    add(Beat(max(0.6 + d5 + 2.5, t1 + 6.0), aviso, [(0.6, "z5")], (), (), None, True))


def montar_tl():
    R.TL.clear(); abertura(); caso1(); caso2(); caso3(); caso4(); caso5(); caso6(); caso7(); fecho()
    t = 0.0
    for b in R.TL: b.ini = t; t += b.dur
    return t


R.montar_tl = montar_tl

if __name__ == "__main__":
    import subprocess
    from multiprocessing import Pool
    total = montar_tl(); nq = int(total * M.FPS)
    print(f"duração {total / 60:.1f} min, {len(R.TL)} trechos, {nq} quadros", flush=True)
    if "--quadros" in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1:]]:
            cv2.imwrite(str(R.TMP / f"q_{t:07.2f}.jpg"), R.quadro(int(t * M.FPS)), [cv2.IMWRITE_JPEG_QUALITY, 80])
        sys.exit()
    aud = R.montar_audio(total); print("áudio ok", flush=True)
    if "--so-audio" in sys.argv: sys.exit()
    np_ = 4; cortes = np.linspace(0, nq, np_ + 1).astype(int)
    partes = [(k, cortes[k], cortes[k + 1], str(R.TMP / f"parte{k}.mp4")) for k in range(np_)]
    with Pool(np_) as pool: arqs = pool.map(R.render_parte, partes)
    lst = R.TMP / "lista.txt"; lst.write_text("".join(f"file '{a}'\n" for a in arqs))
    saida = R.TMP / "Registros02_previa.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(aud),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(saida)], check=True)
    for a in arqs: os.remove(a)
    print("ok", saida, flush=True)
