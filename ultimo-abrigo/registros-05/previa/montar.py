"""Registros do Abrigo 05 — montagem da PRÉVIA (versão baixa), sobre o montador do #4. Gravações reais e documentadas,
contagem regressiva 05-7 → 05-1. Fontes limpas por fontes05.py; marcações medidas em 24/12 em quadros com grade de 10 %.
O nº 1 é só áudio (as fitas): na tela, a fita girando e a onda do som, nenhuma imagem dela.
Uso: python3 montar.py [--so-audio] [--quadros t1 t2 ...]   saída em $ABRIGO_TMP/Registros05_previa.mp4"""
import os, sys
from pathlib import Path
AQUI = Path(__file__).parent
os.environ.setdefault("ABRIGO_TMP", "/tmp/claude-0/abrigo05")
os.environ.setdefault("ABRIGO_VID", "/tmp/claude-0/reg5/fontes")   # fontes limpas (fontes05.py)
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
    d0 = M.ID / "reg05"; base = M._ler(M.ID / "P4_Ficha_em_Branco.png")
    t = M._ler(d0 / f"05-{letra}_Apenas_Texto.png", True)
    d = dict(base=base, txt=t, ini=M._ler(d0 / f"05-{letra}_Inicio.png"), arq=M._ler(d0 / f"05-{letra}_Arquivado.png"),
             linhas=M._linhas_texto(t[..., 3]))
    M._FICHAS[letra] = d; return d


M.ficha_dados = ficha_dados


# ---------------------------------------------------------------- marcador (05): cantos retos, sem traço à mão
# Pedido em 25/12: nada de círculo torto aparecendo do nada. Só se marca em quadro PARADO (congela/tarja), nunca em
# vídeo correndo (a pessoa sai do lugar e a marca fica no vazio). O marcador entra devagar (0,6 s), fecha de leve sobre
# o alvo e escurece um pouco o resto do quadro para guiar o olho; fica parado, sem piscar.
def _marca05(tela, f, jan, m, tl):
    if not m: return
    t0 = m.get("t0", 0); k = suave((tl - max(t0, 0.35)) / 0.6) if t0 >= 0 else suave((tl - 0.35) / 0.6)
    if k <= 0: return
    if "some" in m: k *= 1 - suave((tl - m["some"]) / 0.3)
    x, y, w, h = M.caixa_px(f, m["caixa"])
    x0, y0 = M.para_tela(f, jan, x, y); x1, y1 = M.para_tela(f, jan, x + w, y + h)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; fa = 1.0 + 0.06 + 0.10 * (1 - k)
    hw, hh = (x1 - x0) / 2 * fa, (y1 - y0) / 2 * fa
    a0, b0 = int(max(0, cx - hw)), int(max(0, cy - hh)); a1, b1 = int(min(W - 1, cx + hw)), int(min(H - 1, cy + hh))
    if a1 - a0 < 8 or b1 - b0 < 8: return
    esc = 1 - 0.28 * k                                             # o resto do quadro escurece um pouco
    dentro = tela[b0:b1, a0:a1].copy(); tela[:] = (tela * esc).astype(np.uint8); tela[b0:b1, a0:a1] = dentro
    L = int(min(a1 - a0, b1 - b0) * 0.22); cam = tela.copy()
    for (px, py, sx, sy) in ((a0, b0, 1, 1), (a1, b0, -1, 1), (a0, b1, 1, -1), (a1, b1, -1, -1)):
        pts = np.array([[px + sx * L, py], [px, py], [px, py + sy * L]], np.int32)
        cv2.polylines(cam, [pts], False, (10, 8, 40), 11, cv2.LINE_AA)
        cv2.polylines(cam, [pts], False, M.VERM, 6, cv2.LINE_AA)
    tela[:] = cv2.addWeighted(cam, k, tela, 1 - k, 0)


R._marca = _marca05
R2.lupa = lambda *a, **k: None                       # sem janelinha "AMPLIADO" com fio: só o marcador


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


# ---------------------------------------------------------------- fontes e marcações (% do quadro da fonte: x, y, w, h)
RG = dict(arq="ring.mp4", reg="05-7", cred="Imagens: câmera Ring do quarto, via NBC News")
RG_A, RG_B, RG_C, RG_D = (37, 43, 9, 30), (29, 24, 12, 50), (37, 21, 11, 37), (28, 64, 11, 33)
# ring.mp4: 0–4,5 "quem é?" · 4,5–10,5 "mamãe!/Papai Noel" · 10,5–15,8 "pode quebrar a TV" · 15,8–20 "não sei quem você é"
KS = dict(arq="kansas.mp4", reg="05-6", cred="Imagens: câmeras Ring da casa, via KTNV")
KS_SALA, KS_ESC, KS_CAMA = (54, 30, 20, 68), (35, 8, 26, 90), (74, 28, 20, 66)
# kansas.mp4: 0–15,2 a sala · 15,2–23,6 a escada · 23,6–30,1 o quarto
SB = dict(arq="sanb.mp4", reg="05-5", cred="Imagens: polícia de San Bernardino, via FOX")
SB_HOMEM, SB_CASAL, SB_ROSTO = (29, 26, 26, 72), (0, 66, 22, 34), (35, 48, 30, 52)
SH = dict(arq="shaffer.mp4", reg="05-4", cred="Imagens: câmera da escada, polícia de Columbus")
SH_ENTRADA = (28, 12, 50, 36)
MT = dict(arq="mittank.mp4", reg="05-3", cred="Imagens: câmeras do aeroporto de Varna")
MT_MALA, MT_CORRE, MT_LARGA, MT_FORA = (20, 0, 32, 48), (62, 2, 35, 62), (33, 36, 16, 36), (40, 33, 26, 56)
# mittank.mp4: 0–4,8 entra com a mala · 4,8–6,4 sai correndo · 6,4–9,2 o saguão · 9,2–11,8 o pátio · 11,8–13,4 perto ·
#              13,4–16,1 a tomada larga · 16,1–18,9 lá fora
EL = dict(arq="elisa.mp4", reg="05-2", cred="Imagens: câmera do elevador, polícia de Los Angeles", recorte=(0, 0, 100, 83))
EL_FORA, EL_CANTO, EL_MAOS = (46, 22, 18, 50), (49, 7, 24, 60), (2, 26, 24, 52)
AN_ARQ = "anneliese.wav"                          # tempo 0 = 4100 s do vídeo original das gravações
AN_CRED = "Áudio: gravações das sessões, 1975–1976"


# ---------------------------------------------------------------- a fita (nº 1): só som, nenhuma imagem dela
_ENV = None


def _env():
    global _ENV
    if _ENV is None:
        import subprocess
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(M.VID / AN_ARQ), "-ac", "1", "-ar", "8000", "-f", "f32le",
                              "-"], capture_output=True).stdout
        a = np.frombuffer(raw, np.float32); n = len(a) // 80
        e = np.sqrt((a[:n * 80].reshape(n, 80) ** 2).mean(1)); _ENV = e / (np.percentile(e, 99.5) + 1e-9)
    return _ENV


def fita_tela(ta, tl, modo="normal", extra=None):
    img = np.zeros((H, W, 3), np.uint8); img[:] = M.FUNDO_ESCURO
    ang = ta * 2.4 if modo != "pausa" else 0.0
    for cx, sent in ((W // 2 - 330, 1), (W // 2 + 330, 1)):
        cy = 430
        cv2.circle(img, (cx, cy), 200, (52, 54, 56), 5, cv2.LINE_AA); cv2.circle(img, (cx, cy), 150, (30, 31, 32), -1, cv2.LINE_AA)
        cv2.circle(img, (cx, cy), 48, (70, 72, 74), 4, cv2.LINE_AA)
        for k in range(6):
            a = ang * sent + k * np.pi / 3
            p0 = (int(cx + 52 * np.cos(a)), int(cy + 52 * np.sin(a))); p1 = (int(cx + 140 * np.cos(a)), int(cy + 140 * np.sin(a)))
            cv2.line(img, p0, p1, (64, 66, 68), 6, cv2.LINE_AA)
    cv2.line(img, (W // 2 - 330, 630), (W // 2 + 330, 630), (40, 36, 30), 6, cv2.LINE_AA)
    M.texto(img, "FITA DAS SESSÕES · KLINGENBERG · 1975–1976", (W // 2, 205), 48, ancora="mm", cor=(200, 200, 200))
    e = _env(); x0, x1, yb = 160, W - 160, 830; jan = 4.0; ph = x0 + (x1 - x0) * 0.75
    xs = np.arange(x0, x1, 3); ts = ta - jan * 0.75 + (xs - x0) / (x1 - x0) * jan
    idx = np.clip((ts * 100).astype(int), 0, len(e) - 1); amp = np.clip(e[idx], 0, 1) * 150
    for x, am, t in zip(xs, amp, ts):
        cor = M.VERM if t <= ta else (70, 70, 72)
        cv2.line(img, (int(x), int(yb - am)), (int(x), int(yb + am)), cor, 2)
    cv2.line(img, (int(ph), yb - 170), (int(ph), yb + 170), (230, 230, 230), 2)
    M.osd(img, "05-1", AN_CRED, modo, ta + 4100 - 3500, tl, False, extra)   # contador da fita (tempo dentro da gravação)
    return img


def fita_toca(a, b, falas=(), ganho=1.0, extra=None, trilha="mesma", silencio=False, minimo=0.0, sfx=()):
    base = b - a; dur = max(base, falas_dur(falas, minimo))
    fn = lambda tl, i: fita_tela(a + min(tl, base), tl, "normal" if tl <= base else "pausa", extra)
    return add(Beat(dur, fn, falas, sfx, [(0.0, AN_ARQ, a, b, 1.0, ganho, False)], trilha, silencio))


def fita_pausa(t, falas=(), minimo=3.0, trilha="mesma"):
    return add(Beat(falas_dur(falas, minimo), lambda tl, i: fita_tela(t, tl, "pausa"), falas, [], (), trilha))


def fita_volta(ta, tb, dur=0.8):
    fn = lambda tl, i: M.faixas_rebobina(fita_tela(ta + (tb - ta) * min(1, tl / dur), tl, "volta"), i)
    add(Beat(dur, fn, (), [(0, "fita")], (), "mesma"))


def tfa(t): return lambda tl, i: fita_tela(t, tl, "pausa")


# ---------------------------------------------------------------- abertura
def selo5(dur, falas):
    fundo = np.zeros((H, W, 3), np.float32); fundo[:] = M.FUNDO_ESCURO

    def fn(tl, i):
        return M.bate_carimbo(fundo, "reg05/P5_REGISTRO_05_transparente.png", min(1.0, tl / 0.16), largura=1100)
    return add(Beat(max(dur, falas_dur(falas)), fn, falas, [(0, "carimbo"), (0, "impacto")], (), "coracao"))


def abertura():
    preto(0.6, trilha=None)
    toca(EL, 20.0, 25.0, vel=0.6, z=1.25, alvo=EL_CANTO, falas=[(0.5, "ab1")], trilha="drone", sfx=[(0, "sobe")])
    preto(0.3)
    toca(RG, 0.0, 4.5, audio=1.0, z=1.2, alvo=RG_A, silencio=True, trilha=None)
    preto(0.3)
    mesa([(0.3, "ab2")], tela_fn=lambda tl, i: tela_de(SB, 13.0, "pausa", tl, seed=i, sem_osd=True), trilha="drone",
         empurra=0.05)
    cortes = [(SB, 13.0, SB_ROSTO), (KS, 18.0, KS_ESC), (MT, 14.5, MT_LARGA), (EL, 92.0, EL_MAOS), (KS, 27.0, KS_CAMA)]
    for k, (c, t, cx) in enumerate(cortes):
        mk = None
        add(Beat(0.55, (lambda c, t, mk: lambda tl, i: tela_de(c, t, "pausa", tl, marca=mk, seed=i, volta=tl < 0.06,
                                                                   sem_osd=True))(c, t, mk),
                 sfx=[(0, "corte")], trilha="coracao"))
    add(Beat(1.4, lambda tl, i: fita_tela(290 + tl, tl), (), [(0, "corte")], [(0.0, AN_ARQ, 290, 291.4, 1.0, 0.7, False)],
             "coracao"))
    preto(0.4)
    selo5(2.4, [(0.4, "ab3")])
    b = ficha("05-?", falas=[(0.2, "ab4")], lamp=(5, 2.4, 0.8)); b.sfx.insert(0, (0.0, "clique"))
    mesa([(0.3, "ab5")], tela_fn=lambda tl, i: tela_de(EL, 23.0, "pausa", tl, seed=i, sem_osd=True) // 2,
         trilha="cordas", empurra=0.05, sfx=[(0.0, "liga")])


# ---------------------------------------------------------------- 7 · a voz na câmera do quarto
def caso7():
    c = RG; chega("05-7", "r1", "caixinha")
    entra(c, 0.0, [(0.3, "r2")], minimo=2.6)
    passada(c, [(0.0, 4.5), (4.5, 10.5), (10.5, 15.8), (15.8, 20.0)], audio=1.0, amb="quarto", pico=12.0, g_amb=0.4)
    mesa([(0.3, "r3")], minimo=1.6, tela_fn=tf(c, 19.5), empurra=0.06, trilha="caixinha")
    fita(c, 19.5, 0.0, 0.7)
    toca(c, 0.0, 4.5, vel=0.6, falas=[(0.4, "r4")], trilha="vidro")
    toca(c, 4.5, 10.5, vel=0.6, falas=[(0.3, "r5")], trilha="vidro")
    toca(c, 10.5, 15.8, vel=0.6, falas=[(0.3, "r6")], trilha="vidro")
    toca(c, 15.8, 20.0, vel=1.0, audio=1.0, silencio=True,
         trilha=None)                                                                        # a menina responde
    mesa([(0.3, "r7")], tela_fn=tf(c, 3.0), empurra=0.07, trilha="caixinha")
    mesa([(0.3, "r8")], tela_fn=tf(c, 13.0), empurra=0.06, trilha="caixinha")
    tarja(congela(c, 1.0, falas=[(0.5, "r9")], minimo=4, marca=dict(caixa=RG_A, fator=1.3, t0=-1, pulsa=True),
                  z0=1.3, z1=1.3, alvo0=RG_A, alvo1=RG_A, pancada=False, trilha="caixinha"),
          "E SE A CÂMERA DO SEU QUARTO FALASSE?")
    veredito("05-7", 3, "r10", trilha="caixinha"); respiro()


# ---------------------------------------------------------------- 6 · Wichita
def caso6():
    c = KS; chega("05-6", "w1", "vento")
    entra(c, 1.0, [(0.3, "w2")], minimo=2.6)
    passada(c, [(0.0, 15.2), (15.2, 23.6), (23.6, 30.1)], audio=0.0, amb="casa", pico=26.0, g_amb=0.9)
    mesa([(0.3, "w3")], minimo=1.6, tela_fn=tf(c, 29.5), empurra=0.06, trilha="drone")
    fita(c, 29.5, 7.0, 0.7)
    toca(c, 7.0, 13.0, vel=0.5, falas=[(0.4, "w4")], trilha="vidro")
    toca(c, 15.2, 21.0, vel=0.5, falas=[(0.3, "w5")], trilha="vidro")   # círculo só no close (a tomada abre larga)
    toca(c, 23.6, 30.1, vel=0.4, falas=[(0.4, "w6")],
         clarear=0.25, alvo_cl=KS_CAMA, trilha="vidro")
    toca(c, 23.6, 30.1, vel=1.0, silencio=True, trilha=None)                                # na velocidade real
    mesa([(0.3, "w7")], tela_fn=tf(c, 27.0), empurra=0.07, trilha="vento")
    mesa([(0.3, "w8")], tela_fn=tf(c, 18.0), empurra=0.06, trilha="vento")
    tarja(congela(c, 27.0, falas=[(0.5, "w9")], minimo=4, marca=dict(caixa=KS_CAMA, fator=1.15, t0=-1, pulsa=True),
                  z0=1.2, z1=1.2, alvo0=KS_CAMA, alvo1=KS_CAMA, pancada=False, trilha="vento"), "VOCÊ ACORDARIA?")
    veredito("05-6", 4, "w10", trilha="vento"); respiro()


# ---------------------------------------------------------------- 5 · San Bernardino
def caso5():
    c = SB; chega("05-5", "b1", "drone")
    entra(c, 5.0, [(0.3, "b2")], minimo=2.6)
    passada(c, [(0.0, 23.8)], audio=0.0, amb="quarto", pico=11.5, g_amb=0.8)
    mesa([(0.3, "b3")], minimo=1.6, tela_fn=tf(c, 23.5), empurra=0.06, trilha="drone")
    fita(c, 23.5, 0.0, 0.7)
    toca(c, 0.0, 2.5, vel=0.4, falas=[(0.4, "b4")],
         trilha="vidro")
    congela(c, 6.0, minimo=3.0, clarear=0.35, cl_t0=0.6,
            alvo_cl=SB_CASAL, silencio=True, trilha=None)
    toca(c, 11.0, 14.0, vel=0.5, falas=[(0.3, "b5")], z=1.3, alvo=SB_ROSTO, trilha="vidro")
    toca(c, 14.0, 23.8, vel=1.0, falas=[(0.5, "b6")], trilha="drone")
    mesa([(0.3, "b7")], tela_fn=tf(c, 3.0), empurra=0.07, trilha="drone")
    mesa([(0.3, "b8")], tela_fn=tf(c, 16.0), empurra=0.06, trilha="drone")
    tarja(congela(c, 16.0, falas=[(0.5, "b9")], minimo=4, marca=dict(caixa=SB_ROSTO, fator=1.1, t0=-1, pulsa=True),
                  z0=1.2, z1=1.2, alvo0=SB_ROSTO, alvo1=SB_ROSTO, pancada=False, trilha="drone"),
          "QUANTO TEMPO ELE FICOU ALI?")
    veredito("05-5", 4, "b10", trilha="drone"); respiro()


# ---------------------------------------------------------------- 4 · Brian Shaffer
def caso4():
    c = SH; chega("05-4", "s1", "tique")
    entra(c, 600.0, [(0.3, "s2")], minimo=2.6)
    chave = "passada_05-4"
    S.TRILHAS[chave] = lambda d: S2.passada_som(d, "rua", d - 4, 0.6 * G_AMB)
    toca(c, 0.0, 4505.0, vel=60.0, extra=PASSADA + " · 60x", trilha=chave)                 # os 75 min, acelerados
    mesa([(0.3, "s3")], minimo=1.6, tela_fn=tf(c, 4500.0), empurra=0.06, trilha="tique")
    fita(c, 4500.0, 600.0, 0.8)
    congela(c, 600.0, falas=[(0.4, "s4")], minimo=4, marca=dict(caixa=SH_ENTRADA, fator=1.1, t0=0.4, seed=11),
            pancada=False, trilha="tique")
    toca(c, 600.0, 2600.0, vel=90.0, falas=[(0.3, "s5")], extra="▶▶ 90x", trilha="tique")
    toca(c, 2600.0, 4505.0, vel=90.0, falas=[(0.3, "s6")],
         extra="▶▶ 90x", trilha="tique")
    mesa([(0.3, "s7")], tela_fn=tf(c, 1200.0), empurra=0.07, trilha="tique")
    mesa([(0.3, "s8")], tela_fn=tf(c, 4400.0), empurra=0.06, trilha="tique")
    tarja(congela(c, 4500.0, falas=[(0.5, "s9")], minimo=4, marca=dict(caixa=SH_ENTRADA, fator=1.1, t0=-1, pulsa=True),
                  pancada=False, trilha="tique"), "POR ONDE ELE SAIU?")
    veredito("05-4", 4, "s10", trilha="tique"); respiro()


# ---------------------------------------------------------------- 3 · Lars Mittank
def caso3():
    c = MT; chega("05-3", "l1", "piano")
    mesa([(0.3, "l2")], tela_fn=tf(c, 14.5), empurra=0.06, trilha="piano")
    entra(c, 1.0, [(0.3, "l3")], minimo=2.6)
    passada(c, [(0.0, 4.8), (4.8, 6.4), (6.4, 9.2), (9.2, 11.8), (11.8, 13.4), (13.4, 16.1), (16.1, 18.9)], audio=0.0,
            amb="rua", pico=5.5, g_amb=0.8)
    mesa([(0.3, "l4")], minimo=1.6, tela_fn=tf(c, 18.5), empurra=0.06, trilha="piano")
    fita(c, 18.5, 0.0, 0.7)
    toca(c, 0.0, 4.8, vel=0.5, falas=[(0.4, "l5")], trilha="vidro")        # ele anda/corre pelo quadro: sem círculo fixo
    toca(c, 4.8, 9.2, vel=0.5, falas=[(0.3, "l6")], trilha="vidro")
    toca(c, 13.4, 18.9, vel=0.5, falas=[(0.3, "l7")], trilha="vidro")
    toca(c, 13.4, 18.9, vel=1.0, silencio=True, trilha=None)                                # na velocidade real
    mesa([(0.3, "l8")], tela_fn=tf(c, 17.5), empurra=0.07, trilha="piano")
    mesa([(0.3, "l9")], tela_fn=tf(c, 10.0), empurra=0.06, trilha="piano")
    tarja(congela(c, 14.5, falas=[(0.5, "l10")], minimo=4, marca=dict(caixa=MT_LARGA, fator=1.2, t0=-1, pulsa=True),
                  z0=1.2, z1=1.2, alvo0=MT_LARGA, alvo1=MT_LARGA, pancada=False, trilha="piano"),
          "DO QUE ELE ESTAVA FUGINDO?")
    veredito("05-3", 5, "l11", trilha="piano"); respiro()


# ---------------------------------------------------------------- 2 · Elisa Lam
def caso2():
    c = EL; chega("05-2", "e1", "zumbido")
    entra(c, 23.0, [(0.3, "e2")], minimo=2.6)
    passada(c, [(0.0, 176.5)], audio=0.0, amb="porao", pico=90.0, g_amb=0.6)
    mesa([(0.3, "e3")], minimo=1.6, tela_fn=tf(c, 176.0), empurra=0.06, trilha="zumbido")
    fita(c, 176.0, 0.0, 0.9)
    toca(c, 0.0, 18.0, vel=1.0, falas=[(0.4, "e4")],
         trilha="zumbido")
    toca(c, 19.0, 29.0, vel=0.5, falas=[(0.3, "e5")],
         trilha="vidro")
    toca(c, 84.0, 100.0, vel=0.6, falas=[(0.4, "e6")],
         clarear=0.2, alvo_cl=EL_MAOS, trilha="vidro")
    toca(c, 84.0, 100.0, vel=1.0, silencio=True, trilha=None)                               # na velocidade real
    toca(c, 128.0, 150.0, vel=1.0, falas=[(0.5, "e7")], trilha="zumbido")
    mesa([(0.3, "e8")], tela_fn=tf(c, 60.0), empurra=0.07, trilha="zumbido")
    mesa([(0.3, "e9")], tela_fn=tf(c, 23.0), empurra=0.06, trilha="zumbido")
    tarja(congela(c, 84.0, falas=[(0.5, "e10")], minimo=4, marca=dict(caixa=EL_MAOS, fator=1.15, t0=-1, pulsa=True),
                  pancada=False, trilha="zumbido"),
          "COM QUEM ELA ESTAVA FALANDO?")
    veredito("05-2", 5, "e11", trilha="zumbido"); respiro()


# ---------------------------------------------------------------- 1 · as fitas de Anneliese Michel
def caso1():
    chega("05-1", "n1", "drone_cordas")
    mesa([(0.3, "n2")], tela_fn=tfa(620.0), empurra=0.06, trilha="drone_cordas")
    mesa([(0.3, "n3")], tela_fn=tfa(620.0), empurra=0.06, trilha="drone_cordas")
    fita_toca(620.0, 646.0, extra=PASSADA, trilha="leito")                                  # a sessão, sem cortes
    mesa([(0.3, "n4")], minimo=1.6, tela_fn=tfa(646.0), empurra=0.06, trilha="drone")
    fita_volta(646.0, 290.0)
    fita_pausa(290.0, falas=[(0.4, "n5")], trilha="drone")
    fita_toca(290.0, 300.0, silencio=True, trilha=None)
    fita_pausa(230.0, falas=[(0.4, "n6")], trilha="drone")
    fita_toca(230.0, 242.0, silencio=True, trilha=None)
    fita_pausa(450.0, falas=[(0.4, "n7")], trilha="drone")
    fita_toca(450.0, 460.0, silencio=True, trilha=None)
    mesa([(0.3, "n8")], tela_fn=tfa(460.0), empurra=0.07, trilha="drone_cordas")
    mesa([(0.3, "n9")], tela_fn=tfa(460.0), empurra=0.06, trilha="drone_cordas")
    mesa([(0.3, "n10")], tela_fn=tfa(645.0), empurra=0.06, trilha="drone_cordas")
    tarja(fita_pausa(645.0, falas=[(0.5, "n11")], minimo=4, trilha="drone_cordas"), "O QUE FALAVA NAQUELAS FITAS?")
    veredito("05-1", 5, "n12", trilha="drone_cordas")


# ---------------------------------------------------------------- fecho
def fecho():
    tfn = lambda tl, i: tela_de(EL, 23.0, "pausa", tl, seed=i, sem_osd=True)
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
    for b in R.TL: b.sfx = [x for x in b.sfx if x[1] != "caneta"]              # o marcador novo não é desenhado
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
    saida = R.TMP / "Registros05_previa.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(aud),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(saida)], check=True)
    for a in arqs: os.remove(a)
    print("ok", saida, flush=True)
