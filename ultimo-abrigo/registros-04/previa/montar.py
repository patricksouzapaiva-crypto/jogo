"""Registros do Abrigo 04 — montagem da PRÉVIA (versão baixa), sobre o montador do #2/#3 (mesma identidade, imagem
tratada e lupa nas repetições). Contagem regressiva 04-7 → 04-1. Marcações medidas em 20/12 em quadros com grade de
5 % (/tmp/claude-0/reg4/med). Uso: python3 montar.py [--so-audio] [--quadros t1 t2 ...]
saída em $ABRIGO_TMP/Registros04_previa.mp4"""
import os, sys
from pathlib import Path
AQUI = Path(__file__).parent
os.environ.setdefault("ABRIGO_TMP", "/tmp/claude-0/abrigo04")
os.environ.setdefault("ABRIGO_VID", "/tmp/claude-0/reg4/fontes_m")   # fontes realçadas (melhorar.py)
sys.path.insert(0, str(AQUI.parents[1] / "registros-01" / "previa")); sys.path.insert(0, str(AQUI))
import importlib.util
import cv2, numpy as np
import motor as M
import sons as S
sys.path.insert(1, str(AQUI.parents[1] / "registros-03" / "previa"))
import sons02 as S2
_sp2 = importlib.util.spec_from_file_location("montar02", AQUI.parents[1] / "registros-02" / "previa" / "montar.py")
R2 = importlib.util.module_from_spec(_sp2); sys.modules["montar02"] = R2; _sp2.loader.exec_module(R2)
R = sys.modules["montar01"]
from montar01 import (Beat, add, toca, congela, fita, preto, ficha, entra, mesa, etiqueta, dur_fala, falas_dur,
                      fecha_ficha)
from motor import W, H, suave
from montar02 import tela_de, tarja, chega, veredito, respiro, PASSADA
R.tela_de = tela_de

_orig_fd = R2._orig_fd


def ficha_dados(letra):
    if letra == "?": return _orig_fd("?")
    if letra in M._FICHAS: return M._FICHAS[letra]
    d0 = M.ID / "reg04"; base = M._ler(M.ID / "P4_Ficha_em_Branco.png")
    t = M._ler(d0 / f"04-{letra}_Apenas_Texto.png", True)
    d = dict(base=base, txt=t, ini=M._ler(d0 / f"04-{letra}_Inicio.png"), arq=M._ler(d0 / f"04-{letra}_Arquivado.png"),
             linhas=M._linhas_texto(t[..., 3]))
    M._FICHAS[letra] = d; return d


M.ficha_dados = ficha_dados


# Ambiente de rua (pedido de 20/12): grilos só como fundo — distantes, espaçados, timbre variado, nada de cricrilar
# contínuo. O tráfego e o ar passam a ser a base; o ambiente inteiro entra bem mais baixo que no #3.
def _grilos_fundo(d):
    x = np.zeros(int(d * S2.SR)); R_ = np.random.default_rng(int(d * 1000) % 99991)
    t = 0.0
    while t < d:
        t += R_.uniform(1.5, 6.0)                                      # pausas longas e irregulares
        f = R_.uniform(3900, 4700); n = int(R_.uniform(0.12, 0.35) * S2.SR); p = int(t * S2.SR)
        s = np.arange(n) / S2.SR; am = (np.sin(2 * np.pi * R_.uniform(18, 30) * s) > 0.3).astype(float)
        c = np.sin(2 * np.pi * f * s) * am * S2.env(n, 0.04, 0.1) * R_.uniform(0.15, 0.6)
        x[p:p + n] += c[:max(0, len(x) - p)]
    return S2.lp(x, 4500)


def _rua_fundo(d):
    t = S2.tt(d); trafego = S2.lp(S2.ruido(d), 160) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t))
    return (S2.norm(trafego) * 0.6 + S2.norm(S2.hp(S2.lp(S2.ruido(d), 1200), 200)) * 0.08
            + _grilos_fundo(d) * 0.25)


S2.AMB["rua"] = _rua_fundo
G_AMB = 0.45                                                           # teto geral dos ambientes


def passada(c, trechos, audio=0.8, amb="casa", pico=3.0, g_amb=0.8):
    chave = f"passada_{c['reg']}_{c['arq']}"
    S.TRILHAS[chave] = lambda d, amb=amb, pico=pico, g=g_amb: S2.passada_som(d, amb, pico, min(g, 1.0) * G_AMB)
    for k, (a, z) in enumerate(trechos):
        toca(c, a, z, audio=audio, trilha=chave if k == 0 else "mesma", extra=PASSADA, sfx=[(0, "corte")] if k else [])


def tf(c, t): return lambda tl, i: tela_de(c, t, "pausa", tl, seed=i)


# ---------------------------------------------------------------- fontes e marcações (% do quadro original: x, y, w, h)
SL = dict(arq="santaluzia.mp4", reg="04-7", cred="Imagens: câmera de Maria Salete, via Record TV Minas", recorte=(0, 0, 100, 86))
SL_VULTO = (53, 69, 12, 11)                       # 10,5 s: o borrão escuro no meio da rua (lupa curta: a tarja fica fora)
MX = dict(arq="mexico.mp4", reg="04-6", cred="Imagens: X @EarthquakeChil1", recorte=(0, 0, 100, 78))
MX_LUZ = (37, 39, 14, 10)                         # 1,0 s: o ponto de luz no terreno (antes do dedo cobrir)
MX_FIG = (42, 33, 17, 26)                         # 27 s: as duas cabeças
TN = dict(arq="tennessee.mp4", reg="04-5", cred="Imagens: TikTok @n.ggadatzsweetpea", recorte=(0, 0, 100, 75))
TN_MULHER = (34, 43, 13, 12)                      # 10,5–12 s (antes do zoom do celular)
TN_SOME = (32, 37, 22, 14)                        # 15–16,5 s, ela some
Q = dict(arq="quintal.mp4", reg="04-4", cred="Imagens: TikTok @mundodesconocido_2", recorte=(0, 0, 100, 69))
Q_FIG5, Q_FIG8 = (38, 12, 13, 14), (57, 11, 13, 16)
MP1 = dict(arq="mompox1.mp4", reg="04-3", cred="Imagens: câmeras da casa, X @andresjimenezdg", recorte=(0, 3, 93, 97))
MP2 = dict(arq="mompox2.mp4", reg="04-3", cred="Imagens: câmeras da casa, X @andresjimenezdg", recorte=(0, 3, 93, 97))
MP_PORTA = (33, 2, 20, 42)                        # 5,5–8 s, a porta (vídeo de fora)
MP_VIT = (42, 22, 14, 18)                         # 12 s, a vitrine de pé na entrada (vídeo de dentro)
MP_ZONA = (36, 18, 26, 26)
LP = dict(arq="laplata.mp4", reg="04-2", cred="Imagens: X @Labuenainfo1")
LP_FUNDO, LP_MACA, LP_PERTO = (48, 38, 18, 20), (51, 42, 13, 15), (38, 38, 16, 16)
AR = dict(arq="armenia.mp4", reg="04-1", cred="Imagens: câmera 8 do CAM, via Quindío Noticias")
AR_PE, AR_CHAO = (45, 4, 15, 44), (39, 21, 18, 16)    # 48,5 s de pé no meio · 62 s no chão, nítido
PF = dict(arq="prefeito.mp4", reg="04-1", cred="José Manuel Ríos, prefeito de Armênia (X @ricarospina)")


# ---------------------------------------------------------------- abertura
def selo4(dur, falas):
    fundo = np.zeros((H, W, 3), np.float32); fundo[:] = M.FUNDO_ESCURO

    def fn(tl, i):
        return M.bate_carimbo(fundo, "reg04/P5_REGISTRO_04_transparente.png", min(1.0, tl / 0.16), largura=1100)
    return add(Beat(max(dur, falas_dur(falas)), fn, falas, [(0, "carimbo"), (0, "impacto")], (), "coracao"))


def abertura():
    preto(0.6, trilha=None)
    toca(AR, 47.0, 52.5, vel=0.5, falas=[(0.4, "ab1")], trilha="drone", sfx=[(0, "sobe")])
    preto(0.3)
    toca(LP, 13.0, 22.0, vel=1.0, falas=[(0.3, "ab2")], z=1.25, alvo=LP_FUNDO, trilha="drone")
    preto(0.4)
    cortes = [(SL, 10.5, SL_VULTO), (MX, 27.0, MX_FIG), (TN, 12.0, TN_MULHER), (Q, 8.0, Q_FIG8), (MP2, 12.0, MP_VIT)]
    for k, (c, t, cx) in enumerate(cortes):
        mk = dict(caixa=cx, fator=1.3, t0=0.05, seed=20 + k)
        add(Beat(0.55, (lambda c, t, mk: lambda tl, i: tela_de(c, t, "pausa", tl, marca=mk, seed=i, volta=tl < 0.06,
                                                                   sem_osd=True))(c, t, mk),
                 sfx=[(0, "corte"), (0.05, "caneta")], trilha="coracao"))
    preto(0.4)
    selo4(2.4, [(0.4, "ab3")])
    b = ficha("04-?", falas=[(0.2, "ab4")], lamp=(5, 2.4, 0.8)); b.sfx.insert(0, (0.0, "clique"))
    mesa([(0.3, "ab5")], tela_fn=lambda tl, i: tela_de(AR, 30.0, "pausa", tl, seed=i, sem_osd=True) // 2,
         trilha="cordas", empurra=0.05, sfx=[(0.0, "liga")])


# ---------------------------------------------------------------- 7 · Santa Luzia
def caso7():
    c = SL; chega("04-7", "s1", "vento")
    entra(c, 0.0, [(0.3, "s2")], minimo=2.6)
    passada(c, [(0.0, 25.5)], audio=0.0, amb="rua", pico=10.5, g_amb=1.0)
    mesa([(0.3, "s3")], minimo=1.6, tela_fn=tf(c, 25.0), empurra=0.06, trilha="vento")
    fita(c, 25.0, 9.5, 0.7)
    toca(c, 9.5, 10.5, vel=0.4, falas=[(0.4, "s4")], marca=dict(caixa=SL_VULTO, fator=1.3, t0=2.2, seed=3, lupa=1.4),
         trilha="vidro")
    toca(c, 10.3, 11.6, vel=0.25, falas=[(0.3, "s5")], z=1.5, alvo=SL_VULTO, trilha="vidro")
    toca(c, 9.5, 12.0, vel=1.0, silencio=True, trilha=None, z=1.3, alvo=SL_VULTO)           # na velocidade real
    mesa([(0.3, "s6")], tela_fn=tf(c, 10.5), empurra=0.07, trilha="vento")
    mesa([(0.3, "s7")], tela_fn=tf(c, 18.0), empurra=0.06, trilha="vento")
    tarja(congela(c, 10.5, falas=[(0.5, "s8")], minimo=4, marca=dict(caixa=SL_VULTO, fator=1.3, t0=-1, pulsa=True, lupa=1.4),
                  z0=1.3, z1=1.3, alvo0=SL_VULTO, alvo1=SL_VULTO, pancada=False, trilha="vento"),
          "BICHO, SACOLA OU OUTRA COISA?")
    veredito("04-7", 2, "s9", trilha="cordas"); respiro()


# ---------------------------------------------------------------- 6 · México
def caso6():
    c = MX; chega("04-6", "m1", "caixinha")
    entra(c, 0.0, [(0.3, "m2")], minimo=2.6)
    passada(c, [(0.0, 46.0)], audio=0.0, amb="rua", pico=15.0, g_amb=0.7)
    mesa([(0.3, "m3")], minimo=1.6, tela_fn=tf(c, 45.5), empurra=0.06, trilha="drone")
    fita(c, 45.5, 1.0, 0.8)
    congela(c, 1.0, falas=[(0.4, "m4")], minimo=4, marca=dict(caixa=MX_LUZ, fator=1.3, t0=0.4), z1=1.4, zt0=0.5,
            alvo0=MX_LUZ, alvo1=MX_LUZ, trilha="drone")
    toca(c, 13.5, 20.0, vel=0.5, falas=[(0.4, "m5")], trilha="vidro")
    toca(c, 20.0, 27.0, vel=0.5, falas=[(0.4, "m6")], z=1.3, alvo=MX_FIG, trilha="vidro")
    congela(c, 27.0, minimo=3.0, marca=dict(caixa=MX_FIG, fator=1.15, t0=0.3), z0=1.3, z1=1.7, alvo0=MX_FIG, alvo1=MX_FIG,
            clarear=0.25, cl_t0=0.8, alvo_cl=MX_FIG, silencio=True, trilha=None)
    toca(c, 36.0, 40.5, vel=1.0, falas=[(0.3, "m7")], trilha="drone")
    mesa([(0.3, "m8")], tela_fn=tf(c, 25.0), empurra=0.07, trilha="caixinha")
    mesa([(0.3, "m9")], tela_fn=tf(c, 20.0), empurra=0.06, trilha="caixinha")
    tarja(congela(c, 27.0, falas=[(0.5, "m10")], minimo=4, marca=dict(caixa=MX_FIG, fator=1.15, t0=-1, pulsa=True),
                  z0=1.5, z1=1.5, alvo0=MX_FIG, alvo1=MX_FIG, pancada=False, trilha="caixinha"),
          "QUEM SÃO ESSAS CRIANÇAS?")
    veredito("04-6", 3, "m11", trilha="caixinha"); respiro()


# ---------------------------------------------------------------- 5 · Tennessee
def caso5():
    c = TN; chega("04-5", "t1", "piano")
    entra(c, 10.5, [(0.3, "t2")], minimo=2.6)
    passada(c, [(0.0, 29.5)], audio=0.6, amb="rua", pico=16.0, g_amb=0.6)
    mesa([(0.3, "t3")], minimo=1.6, tela_fn=tf(c, 29.0), empurra=0.06, trilha="piano")
    fita(c, 29.0, 10.5, 0.7)
    toca(c, 10.5, 12.0, vel=0.5, falas=[(0.4, "t4")], marca=dict(caixa=TN_MULHER, fator=1.15, t0=0.3, seed=4),
         trilha="vidro")
    toca(c, 12.0, 15.0, vel=0.5, falas=[(0.3, "t5")], trilha="vidro")
    toca(c, 15.0, 17.5, vel=0.25, falas=[(0.4, "t6")], z=1.5, alvo=TN_SOME, marca=dict(caixa=TN_SOME, fator=1.1, t0=0.5),
         clarear=0.2, alvo_cl=TN_SOME, trilha="vidro")
    toca(c, 15.0, 19.0, vel=1.0, z=1.3, alvo=TN_SOME, silencio=True, trilha=None)           # na velocidade real
    mesa([(0.3, "t7")], tela_fn=tf(c, 12.0), empurra=0.07, trilha="piano")
    mesa([(0.3, "t8")], tela_fn=tf(c, 22.0), empurra=0.06, trilha="piano")
    tarja(congela(c, 18.5, falas=[(0.5, "t9")], minimo=3.5, z0=1.3, z1=1.3, alvo0=TN_SOME, alvo1=TN_SOME,
                  pancada=False, trilha="piano"), "PRA ONDE ELA FOI?")
    veredito("04-5", 3, "t10", trilha="piano"); respiro()


# ---------------------------------------------------------------- 4 · O quintal
def caso4():
    c = Q; chega("04-4", "q1", "celesta")
    mesa([(0.3, "q2")], tela_fn=tf(c, 0.5), empurra=0.06, trilha="celesta")
    passada(c, [(0.0, 13.4)], audio=0.0, amb="casa", pico=5.0, g_amb=0.6)
    mesa([(0.3, "q3")], minimo=1.6, tela_fn=tf(c, 13.0), empurra=0.06, trilha="drone")
    fita(c, 13.0, 4.0, 0.7)
    toca(c, 4.0, 5.0, vel=0.5, trilha="vidro")
    congela(c, 5.0, falas=[(0.4, "q4")], minimo=4, marca=dict(caixa=Q_FIG5, fator=1.2, t0=0.3, seed=5), pancada=False,
            trilha="vidro")
    toca(c, 6.0, 9.0, vel=0.4, falas=[(0.3, "q5")], z=1.7, alvo=(48, 9, 24, 20), trilha="vidro")
    toca(c, 8.0, 11.0, vel=0.3, falas=[(0.3, "q6")], z=1.7, alvo=(60, 9, 28, 20), clarear=0.15, alvo_cl=(60, 9, 28, 20),
         trilha="vidro")
    toca(c, 10.0, 12.5, vel=0.5, falas=[(0.3, "q7")], trilha="drone")
    toca(c, 3.0, 12.5, vel=1.0, silencio=True, trilha=None)                                 # na velocidade real
    mesa([(0.3, "q8")], tela_fn=tf(c, 8.0), empurra=0.07, trilha="celesta")
    mesa([(0.3, "q9")], tela_fn=tf(c, 5.0), empurra=0.06, trilha="celesta")
    tarja(congela(c, 8.0, falas=[(0.5, "q10")], minimo=3.5, marca=dict(caixa=Q_FIG8, fator=1.2, t0=-1, pulsa=True),
                  z0=1.3, z1=1.3, alvo0=Q_FIG8, alvo1=Q_FIG8, pancada=False, trilha="celesta"),
          "VOCÊ SAIRIA NESSE QUINTAL?")
    veredito("04-4", 4, "q11", trilha="celesta"); respiro()


# ---------------------------------------------------------------- 3 · Mompox
def caso3():
    c = MP1; chega("04-3", "p1", "drone")
    entra(c, 1.0, [(0.3, "p2")], minimo=2.6)
    passada(c, [(0.0, 9.7)], audio=0.0, amb="rua", pico=6.5, g_amb=0.9)
    mesa([(0.3, "p3")], minimo=1.6, tela_fn=tf(c, 9.5), empurra=0.06, trilha="drone")
    fita(c, 9.5, 2.0, 0.6)
    toca(c, 2.0, 5.5, vel=1.0, falas=[(0.3, "p4")], trilha="drone")
    toca(c, 5.5, 8.0, vel=0.4, falas=[(0.3, "p5")], marca=dict(caixa=MP_PORTA, fator=1.1, t0=0.3, seed=6), trilha="vidro")
    c2 = MP2
    entra(c2, 10.0, [(0.3, "p6")], minimo=2.6)
    passada(c2, [(0.0, 19.2)], audio=0.0, amb="casa", pico=12.9, g_amb=0.9)
    fita(c2, 19.0, 11.0, 0.6)
    toca(c2, 11.0, 12.8, vel=1.0, falas=[(0.3, "p7")], marca=dict(caixa=MP_VIT, fator=1.1, t0=0.3, seed=7), trilha="drone")
    toca(c2, 12.6, 13.7, vel=0.25, falas=[(0.3, "p8")], z=1.6, alvo=MP_ZONA, trilha="vidro", sfx=[(2.0, "impacto")])
    toca(c2, 12.4, 14.0, vel=1.0, z=1.6, alvo=MP_ZONA, silencio=True, trilha=None)           # na velocidade real
    toca(c2, 14.0, 16.5, vel=1.0, falas=[(0.3, "p9")], trilha="drone")
    mesa([(0.3, "p10")], tela_fn=tf(MP1, 7.0), empurra=0.07, trilha="drone")
    mesa([(0.3, "p11")], tela_fn=tf(c2, 12.0), empurra=0.06, trilha="drone")
    tarja(congela(c2, 12.0, falas=[(0.5, "p12")], minimo=4, marca=dict(caixa=MP_VIT, fator=1.1, t0=-1, pulsa=True),
                  z0=1.4, z1=1.4, alvo0=MP_VIT, alvo1=MP_VIT, pancada=False, trilha="drone"),
          "VENTO, PISO TORTO OU ALGUÉM QUE NINGUÉM VÊ?")
    veredito("04-3", 4, "p13", trilha="drone"); respiro()


# ---------------------------------------------------------------- 2 · La Plata
def caso2():
    c = LP; chega("04-2", "h1", "bip")
    entra(c, 0.0, [(0.3, "h2")], minimo=2.6)
    passada(c, [(0.0, 64.0)], audio=0.8, amb="porao", pico=18.0, g_amb=0.7)
    mesa([(0.3, "h3")], minimo=1.6, tela_fn=tf(c, 63.5), empurra=0.06, trilha="bip")
    fita(c, 63.5, 0.0, 0.8)
    toca(c, 0.0, 10.0, vel=1.0, falas=[(0.4, "h4")], z=1.3, alvo=LP_FUNDO, trilha="bip")
    toca(c, 13.0, 18.0, vel=0.5, falas=[(0.4, "h5")], z=1.3, alvo=LP_FUNDO,
         marca=dict(caixa=LP_MACA, fator=1.15, t0=1.0, seed=8), trilha="vidro")
    toca(c, 18.0, 26.0, vel=0.5, falas=[(0.3, "h6")], trilha="vidro")
    toca(c, 12.0, 26.0, vel=1.0, silencio=True, trilha=None)                                 # na velocidade real
    toca(c, 26.0, 34.0, vel=1.0, falas=[(0.3, "h7")], trilha="bip")
    mesa([(0.3, "h8")], tela_fn=tf(c, 8.0), empurra=0.07, trilha="bip")
    mesa([(0.3, "h9")], tela_fn=tf(c, 40.0), empurra=0.06, trilha="bip")
    tarja(congela(c, 22.0, falas=[(0.5, "h10")], minimo=4, marca=dict(caixa=LP_PERTO, fator=1.15, t0=-1, pulsa=True),
                  z0=1.2, z1=1.2, alvo0=LP_PERTO, alvo1=LP_PERTO, pancada=False, trilha="bip"),
          "VOCÊ ANDARIA NESSE CORREDOR?")
    veredito("04-2", 5, "h11", trilha="bip"); respiro()


# ---------------------------------------------------------------- 1 · Armênia
LEG = [(6.0, 13.0, ["Um dos vigias da prefeitura de Armênia é atacado,", "supostamente, por um ente paranormal."]),
       (30.0, 36.4, ["Cada um vai tirar as suas próprias conclusões."])]


def prefeito():
    """o prefeito, com o som original e legenda em português (dois trechos, corte seco entre eles)"""
    for t0, t1, linhas in LEG:
        def fn(tl, i, t0=t0, linhas=linhas):
            img = tela_de(PF, t0 + tl, "normal", tl, seed=i).copy()
            for k, s in enumerate(linhas):
                y = H - 150 + 62 * k - 62 * (len(linhas) - 1)
                M.texto(img, s, (W // 2, y), 50, ancora="mm", cor=(245, 245, 245))
            return img
        add(Beat(t1 - t0, fn, (), [(0, "corte")], [(0.0, PF["arq"], t0, t1, 1.0, 1.4, False)], "mesma", True))


def caso1():
    c = AR; chega("04-1", "a1", "drone_cordas")
    mesa([(0.3, "a2")], tela_fn=tf(c, 4.0), empurra=0.06, trilha="drone_cordas")
    entra(c, 4.0, [(0.3, "a3")], minimo=2.6)
    passada(c, [(0.0, 126.0)], audio=0.8, amb="casa", pico=49.0, g_amb=0.6)
    mesa([(0.3, "a4")], minimo=1.6, tela_fn=tf(c, 120.0), empurra=0.06, trilha="drone")
    fita(c, 120.0, 4.0, 0.9)
    toca(c, 4.0, 16.0, vel=1.0, falas=[(0.4, "a5")], trilha="drone")
    toca(c, 44.0, 48.5, vel=0.5, falas=[(0.3, "a6")], trilha="drone")
    congela(c, 48.5, minimo=2.2, marca=dict(caixa=AR_PE, fator=1.1, t0=0.2, seed=9), pancada=False, silencio=True,
            trilha=None)
    toca(c, 48.5, 52.5, vel=0.25, falas=[(0.4, "a7")], trilha="vidro", sfx=[(4.2, "impacto")])
    toca(c, 47.0, 54.0, vel=1.0, silencio=True, trilha=None)                                 # na velocidade real
    toca(c, 56.0, 62.0, vel=1.0, falas=[(0.4, "a8")], trilha="drone")
    congela(c, 62.0, minimo=3.0, marca=dict(caixa=AR_CHAO, fator=1.15, t0=0.3), z1=1.3, zt0=0.5, alvo0=AR_CHAO,
            alvo1=AR_CHAO, silencio=True, trilha=None)
    toca(c, 99.0, 107.0, vel=1.0, falas=[(0.3, "a9")], trilha="drone", audio=0.6)
    mesa([(0.3, "a10")], tela_fn=lambda tl, i: tela_de(PF, 2.0, "pausa", tl, seed=i), empurra=0.06, trilha="drone_cordas")
    prefeito()
    mesa([(0.3, "a11")], tela_fn=lambda tl, i: tela_de(PF, 50.0, "pausa", tl, seed=i), empurra=0.06,
         trilha="drone_cordas")
    mesa([(0.3, "a12")], tela_fn=tf(c, 60.0), empurra=0.06, trilha="drone_cordas")
    tarja(congela(c, 62.0, falas=[(0.5, "a13")], minimo=4, marca=dict(caixa=AR_CHAO, fator=1.15, t0=-1, pulsa=True),
                  z0=1.3, z1=1.3, alvo0=AR_CHAO, alvo1=AR_CHAO, pancada=False, trilha="drone_cordas"),
          "O QUE DERRUBOU ESSE HOMEM?")
    veredito("04-1", 5, "a14", trilha="drone_cordas")


# ---------------------------------------------------------------- fecho
def fecho():
    tfn = lambda tl, i: tela_de(AR, 52.0, "pausa", tl, seed=i, sem_osd=True)
    mesa([(0.5, "f1"), (1.2 + dur_fala("f1"), "f2")], tela_fn=tfn, fichas=5, trilha="drone_cordas", empurra=0.05)
    add(Beat(1.5, lambda tl, i: M.cena("P10", tfn(tl, i)), (), [(0.0, "clique")], (), None, True))
    preto(0.8)
    d3, d4 = dur_fala("f3"), dur_fala("f4"); t1 = 0.6 + d3 + 0.5

    def aviso(tl, i):
        n = 0 if tl < t1 else 1; t0 = 0 if n == 0 else t1
        return (M.tela_aviso(n) * suave((tl - t0) / 0.6)).astype(np.uint8)
    add(Beat(t1 + d4 + 2.5, aviso, [(0.6, "f3"), (t1 + 0.2, "f4")], [], (), "drone_cordas"))
    preto(1.6, falas=[(0.2, "f5")], trilha="drone_cordas", silencio=False)


def montar_tl():
    R.TL.clear(); abertura(); caso7(); caso6(); caso5(); caso4(); caso3(); caso2(); caso1(); fecho()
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
    np_ = int(os.environ.get("PARTES", "4")); cortes = np.linspace(0, nq, np_ + 1).astype(int)
    partes = [(k, cortes[k], cortes[k + 1], str(R.TMP / f"parte{k}.mp4")) for k in range(np_)]
    with Pool(np_) as pool: arqs = pool.map(R.render_parte, partes)
    lst = R.TMP / "lista.txt"; lst.write_text("".join(f"file '{a}'\n" for a in arqs))
    saida = R.TMP / "Registros04_previa.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(aud),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(saida)], check=True)
    for a in arqs: os.remove(a)
    print("ok", saida, flush=True)
