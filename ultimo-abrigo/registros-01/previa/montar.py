"""Registros do Abrigo 01 — montagem da PRÉVIA (narração rápida, trilha sintetizada).
Linguagem tirada dos canais de "flagrantes" que mais retêm: gancho com cortes rápidos, passada limpa curta,
volta/avanço de fita no OSD, câmera lenta, congelar com pancada, UMA marcação por vez (círculo à mão; retângulo só
nas aberturas de Neverland), zoom lento, clarear com legenda, silêncio antes da revelação, número na tela.
Uso: python3 montar.py [--so-audio] [--trecho INI FIM]   saída em $ABRIGO_TMP/Registros01_previa.mp4"""
import math, os, subprocess, sys, wave
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import motor as M
import sons as S
from motor import W, H, FPS, SR, SW, SH, suave

TMP = M.TMP; TMP.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- medidas (marcações conferidas, % do quadro)
A = dict(arq="A_hampton.mp4", reg="01-A", cred="Imagens: Historic Royal Palaces")
B = dict(arq="B_209.mp4", reg="01-B", cred="Imagens: Jimmynut22 (YouTube)", recorte=(0, 4.72, 100, 96.94))
C = dict(arq="C_caic.mp4", reg="01-C", cred="Imagens: vídeo que circulou nas redes em março de 2017")
D = dict(arq="D_santafe.mp4", reg="01-D", cred="Imagens: câmera do fórum de Santa Fé, via Santa Fe New Mexican e KRQE")
E = dict(arq="E_finochietto.mp4", reg="01-E", cred="Imagens: Sanatório Finochietto, via TN", recorte=(0, 0, 100, 80))
Fn = dict(arq="F_neverland.mp4", reg="01-F", cred="Imagens: CNN / Larry King Live")
A1, A2, A3 = (49, 27, 23, 36), (48, 29, 24, 43), (54.0, 30.8, 3.4, 6.0)
B1, B2, B3 = (34.5, 35, 19.5, 51), (37.5, 35.5, 7, 10), (38.4, 37.2, 2.8, 4.4)
C1 = (57.5, 40, 20, 29)
D2 = (75.5, 35, 5, 8)
D1_CH = [(4.60, 86.6, 41.2), (5.00, 86.0, 45.4), (5.81, 84.2, 52.1), (6.00, 82.1, 55.4), (6.41, 82.1, 55.4),
         (6.81, 78.8, 61.7), (7.21, 78.8, 61.7), (7.41, 76.6, 65.0), (7.61, 74.6, 69.1), (8.01, 74.6, 69.1),
         (8.21, 73.0, 72.3), (8.61, 72.4, 73.2), (9.01, 71.0, 77.0), (9.21, 69.2, 80.4), (9.61, 69.2, 80.4),
         (9.81, 67.4, 82.9), (10.01, 65.8, 83.5), (10.21, 65.8, 83.5), (10.61, 63.2, 84.0), (11.01, 60.4, 84.2),
         (11.41, 57.3, 83.5), (12.21, 51.0, 84.0), (12.81, 48.2, 83.8)]
D1_KEYS = [(t, x - 1.3, y - 1.7, 2.6, 3.4) for t, x, y in D1_CH]
E1, E2 = (28, 0, 42, 45), (28, 38, 20, 40)
F1_KEYS = [(285.05, 88, 33, 7, 21), (285.32, 83, 33, 7, 22), (285.59, 78, 32, 8, 23), (285.85, 81, 34, 7, 18)]
F1 = (83, 33, 7, 22)
F2A, F2B = (75, 4, 17, 51), (17, 0, 38, 75)


def fonte(c): return M.F(c["arq"], c.get("recorte"))


def dur_fala(fid):
    with wave.open(str(M.NARR / f"{fid}.wav")) as w: return w.getnframes() / w.getframerate()


# ---------------------------------------------------------------- linha do tempo
class Beat:
    def __init__(self, dur, fn, falas=(), sfx=(), clip_audio=(), trilha="mesma", silencio=False):
        self.dur, self.fn = dur, fn
        self.falas, self.sfx, self.clip_audio = list(falas), list(sfx), list(clip_audio)
        self.trilha, self.silencio = trilha, silencio


TL = []


def add(b): TL.append(b); return b


def falas_dur(falas, minimo=0.0, cauda=0.6):
    fim = max([o + dur_fala(f) for o, f in falas] or [0]); return max(minimo, fim + cauda)


def _marca(tela, f, jan, m, tl):
    """m = dict(tipo='circ'|'ret', caixa, fator, t0, pulsa, seed)"""
    if not m: return
    k = suave((tl - m.get("t0", 0)) / 0.5) if m.get("t0", 0) >= 0 else 1.0
    if k <= 0: return
    alfa = 1.0
    if m.get("pulsa"): alfa = 0.55 + 0.45 * math.cos(2 * math.pi * tl / 1.6)
    if "some" in m: alfa *= 1 - suave((tl - m["some"]) / 0.3)
    x, y, w, h = M.caixa_px(f, m["caixa"])
    x0, y0 = M.para_tela(f, jan, x, y); x1, y1 = M.para_tela(f, jan, x + w, y + h)
    if m.get("tipo", "circ") == "circ":
        fa = m.get("fator", 1.5); M.circulo(tela, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 * fa, (y1 - y0) / 2 * fa,
                                            k, m.get("seed", 1), alfa)
    else:
        M.retangulo(tela, x0, y0, x1 - x0, y1 - y0, k, m.get("seed", 2), alfa)


def tela_de(c, t, modo, tl, z=1.0, alvo=None, marca=None, clarear=0.0, alvo_cl=None, extra=None, seed=0,
            volta=False, sem_osd=False):
    f = fonte(c); tela, jan = M.tela_clipe(f, t, z, alvo, clarear, alvo_cl)
    _marca(tela, f, jan, marca, tl)
    if volta: M.faixas_rebobina(tela, seed)
    if not sem_osd: M.osd(tela, c["reg"], c["cred"], modo, t, tl, clarear > 0.3, extra)
    return tela


def zoom_em(tl, z0, z1, t0, d):
    return z0 + (z1 - z0) * suave((tl - t0) / d) if d > 0 else z1


def alvo_em(tl, a0, a1, t0, d):
    if a0 is None or a1 is None or a0 == a1: return a1 or a0
    k = suave((tl - t0) / d); return tuple(p + (q - p) * k for p, q in zip(a0, a1))


# --- tipos de trecho
def toca(c, t0, t1, vel=1.0, falas=(), z=1.0, alvo=None, clarear=0.0, alvo_cl=None, marca=None, segue=None,
         audio=0.0, audio_grave=False, sfx=(), trilha="mesma", silencio=False, minimo=0.0, extra=None):
    """toca o arquivo de t0 a t1 (vel<1 = câmera lenta). Se a narração for mais longa, segura o último quadro.
    segue = chaves de rastreio (círculo acompanha o alvo)."""
    base = (t1 - t0) / vel; dur = max(base, falas_dur(falas, minimo))
    modo = "lento" if vel < 0.99 else "normal"

    def fn(tl, i):
        t = min(t1, t0 + tl * vel); md = modo if tl <= base else "pausa"
        mk = marca
        if segue:
            cx = M.interp_chaves(segue["chaves"], t)
            mk = dict(tipo="circ", caixa=cx, fator=segue.get("fator", 1.75), t0=-1, seed=segue.get("seed", 4))
            if t < segue["chaves"][0][0] - 0.05 or t > segue["chaves"][-1][0] + 0.12: mk = None
        return tela_de(c, t, md, tl, z, alvo, mk, clarear, alvo_cl, extra, i)
    ca = [(0.0, c["arq"], t0, t1, vel, audio, audio_grave)] if audio > 0 else []
    return add(Beat(dur, fn, falas, sfx, ca, trilha, silencio))


def congela(c, t, falas=(), minimo=3.0, marca=None, z0=1.0, z1=1.0, zt0=0.8, zd=2.5, alvo0=None, alvo1=None,
            clarear=0.0, cl_t0=0.0, alvo_cl=None, pancada=True, trilha="mesma", silencio=False, sfx=(), extra=None):
    dur = falas_dur(falas, minimo)
    sf = list(sfx)
    if pancada: sf.append((0.0, "pancada"))
    if marca and marca.get("t0", 0) >= 0: sf.append((marca.get("t0", 0), "caneta"))

    def fn(tl, i):
        z = zoom_em(tl, z0, z1, zt0, zd); alvo = alvo_em(tl, alvo0, alvo1, zt0, zd)
        cl = clarear * suave((tl - cl_t0) / 0.8) if clarear else 0.0
        return tela_de(c, t, "pausa", tl, z, alvo, marca, cl, alvo_cl, extra, i)
    return add(Beat(dur, fn, falas, sf, (), trilha, silencio))


def fita(c, ta, tb, dur=0.7, z=1.0, alvo=None, trilha="mesma", silencio=False):
    def fn(tl, i):
        t = ta + (tb - ta) * (tl / dur)
        return tela_de(c, t, "volta" if tb < ta else "avanca", tl, z, alvo, None, 0, None, None, i, volta=True)
    return add(Beat(dur, fn, (), [(0, "fita")], (), trilha, silencio))


def preto(dur, falas=(), trilha=None, silencio=True, sfx=()):
    return add(Beat(dur, lambda tl, i: np.zeros((H, W, 3), np.uint8), falas, sfx, (), trilha, silencio))


def ficha(reg, linhas, falas=(), minimo=0.0, trilha="mesma", lamp=None, carimbo_em=None, extra_sfx=()):
    n = sum(len(l) for l in linhas); cps = 26; t_tec = n / cps
    fim_lamp = (lamp[1] + lamp[2] * (lamp[0] - 1) + 0.6) if lamp else 0
    dur = falas_dur(falas, max(minimo, (0.6 + t_tec + 1.2) if not lamp else fim_lamp))
    sf = [(0.5, "datilo")] if not lamp else [(lamp[1] + k * lamp[2], "estalo") for k in range(lamp[0])]
    sf += list(extra_sfx)
    if carimbo_em is not None: sf.append((carimbo_em, "carimbo")); dur = max(dur, carimbo_em + 1.4)

    def fn(tl, i):
        nc = n if lamp else int(max(0, tl - 0.5) * cps)
        ck = suave((tl - carimbo_em) / 0.18) if carimbo_em is not None else None
        p = M.ficha_img(reg, linhas, nc, lamp, tl, ck if ck and ck > 0 else None)
        return M.na_mesa(p, tl)
    b = add(Beat(dur, fn, falas, sf, (), trilha)); b.n_car = n; return b


def entra(c, t, falas=(), minimo=2.5, liga=True, trilha="mesma"):
    """da mesa para dentro do monitor (a câmera se aproxima e a tela acende)"""
    dur = falas_dur(falas, minimo); dz = min(2.2, dur * 0.8)

    def fn(tl, i):
        k = suave(tl / dz); tela = tela_de(c, t, "pausa", tl, seed=i)
        if tl < 0.35: tela = (tela * (tl / 0.35)).astype(np.uint8); tela[SH // 2 - 3:SH // 2 + 3] = 255
        mon = M.monitor(tela, seed=i)
        if k >= 0.999: return mon
        esc = 0.46 + 0.54 * k; cx = 1180 + (960 - 1180) * k; cy = 470 + (540 - 470) * k
        out = M.MESA.copy(); mw, mh = int(W * esc), int(H * esc)
        mini = cv2.resize(mon, (mw, mh), interpolation=cv2.INTER_AREA)
        x0, y0 = int(cx - mw / 2), int(cy - mh / 2)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + mw), min(H, y0 + mh)
        out[ya:yb, xa:xb] = mini[ya - y0:yb - y0, xa - x0:xb - x0]; return out
    return add(Beat(dur, fn, falas, [(0.0, "liga")] if liga else [], (), trilha))


def mesa(falas=(), minimo=3.0, tela_fn=None, fichas=0, trilha="mesma", empurra=0.04, luz=None, sfx=()):
    dur = falas_dur(falas, minimo)

    def fn(tl, i):
        mon = M.monitor(tela_fn(tl, i), seed=i) if tela_fn else None
        img = M.mesa_monitor(mon, fichas=fichas)
        s = 1 + empurra * tl / dur; img = cv2.resize(img, None, fx=s, fy=s)
        y0, x0 = (img.shape[0] - H) // 2, (img.shape[1] - W) // 2; img = img[y0:y0 + H, x0:x0 + W]
        if luz: img = (img * luz(tl, dur)).astype(np.uint8)
        return img
    return add(Beat(dur, fn, falas, sfx, (), trilha))


def colagem(lista, falas):
    """o monitor de perto passando os registros, quadro a quadro, com volta de fita entre eles"""
    dur = falas_dur(falas); fatia = dur / len(lista)

    def fn(tl, i):
        k = min(len(lista) - 1, int(tl / fatia)); c, t0 = lista[k]; lt = tl - k * fatia
        passo = int(lt * 6) / 6                       # quadro por quadro (6 por segundo)
        return tela_de(c, t0 + passo, "lento", tl, seed=i, volta=lt < 0.25)
    return add(Beat(dur, fn, falas, [(k * fatia, "fita") for k in range(1, len(lista))], (), "mesma"))


def monitor_tela(beat_fn):
    """envolve uma função de tela (SHxSW) no monitor de perto"""
    return lambda tl, i: M.monitor(beat_fn(tl, i), seed=i)


def selo(texto_s, dur=2.6, falas=(), sfx_t=0.0):
    def fn(tl, i):
        img = np.zeros((H, W, 3), np.uint8); k = suave((tl - sfx_t) / 0.16)
        if k <= 0: return img
        p = np.zeros((300, 1100, 3), np.uint8); cv2.rectangle(p, (10, 10), (1090, 290), M.VERM, 14)
        M.texto(p, texto_s, (550, 150), 150, cor=M.VERM, f=M.F_SERIF, sombra=False, ancora="mm")
        esc = 1 + 0.5 * (1 - k); R = cv2.getRotationMatrix2D((550, 150), -6, esc); R[0, 2] += W / 2 - 550; R[1, 2] += H / 2 - 150
        return cv2.warpAffine(p, R, (W, H))
    return add(Beat(max(dur, falas_dur(falas)), fn, falas, [(sfx_t, "carimbo")], (), None, True))


def etiqueta(img, s, k):
    """tarja de número na tela (estilo dos canais de flagrantes)"""
    if k <= 0: return img
    x, y = 120, 140 + int(30 * (1 - k)); fz = 44
    ft = M.fonte(M.F_MONO, fz); w = int(ft.getlength(s)) + 50
    cam = img.copy(); cv2.rectangle(cam, (x, y), (x + w, y + 76), (25, 25, 190), -1)
    img[:] = cv2.addWeighted(cam, 0.9 * k, img, 1 - 0.9 * k, 0)
    M.texto(img, s, (x + 25, y + 38), fz, ancora="lm", alfa=k); return img


# ---------------------------------------------------------------- o episódio
def abertura():
    cortes = [(A, 19.0, A2, 1.5), (B, 90.215, B2, 1.75), (C, 47.0, C1, 1.5), (D, 7.207, (77.5, 60, 2.6, 3.4), 1.75),
              (E, 142.8, E2, 1.5), (Fn, 285.318, F1, 1.75)]
    for k, (c, t, cx, fa) in enumerate(cortes):
        d = 0.62
        add(Beat(d, (lambda c, t, cx, fa, k: lambda tl, i: M.monitor(
            tela_de(c, t, "pausa", tl, marca=dict(caixa=cx, fator=fa, t0=0.12, seed=10 + k), seed=i,
                    volta=tl < 0.06, sem_osd=True), seed=i))(c, t, cx, fa, k),
                 sfx=[(0, "corte"), (0.12, "caneta")], trilha="coracao"))
    preto(1.1)
    selo("REGISTRO 01", 3.0, falas=[(0.9, "ab1")], sfx_t=0.0)
    mesa([(0.3, "ab2")], trilha="coracao")
    colagem([(A, 13.5), (B, 20.0), (C, 40.0), (D, 4.5), (E, 139.84), (Fn, 280.0)],
            [(0.2, "ab3"), (0.4 + dur_fala("ab3"), "ab4")])
    ficha("01-?", ["Escala do Abrigo:", "de 1 a 5 lamparinas,", "pelo quanto o registro perturba."],
          falas=[(0.2, "ab5")], lamp=(5, 2.6, 0.9))
    entra(A, 13.5, [(0.2, "ab6")], minimo=3.2, trilha="cordas")


def caso1():
    f = A
    ficha("01-A", ["Palácio de Hampton Court,", "perto de Londres, Inglaterra.", "Inverno de 2003.",
                   "Fonte: câmeras de segurança do palácio,", "divulgadas pelo Historic Royal Palaces."],
          falas=[(0.8, "a1"), (1.4 + dur_fala("a1"), "a2")], trilha="cordas")
    entra(f, 13.5, [(0.4, "a3")], minimo=3.0)
    toca(f, 13.5, 27.0, silencio=True, trilha=None)                       # passada limpa
    fita(f, 27.0, 13.5, trilha="cordas")
    toca(f, 13.5, 15.0, vel=0.25, falas=[(0.4, "a4")])
    congela(f, 15.0, minimo=4.6, marca=dict(caixa=A1, fator=1.5, t0=0.35), z1=1.75, zt0=1.0, alvo0=A1, alvo1=A1)
    congela(f, 15.0, minimo=1.5, marca=dict(caixa=A1, fator=1.5, t0=-1), z0=1.75, z1=1.75, alvo0=A1, alvo1=A1,
            pancada=False, silencio=True, trilha=None)
    fita(f, 15.0, 16.5, 0.5, trilha=None, silencio=True)
    toca(f, 16.5, 19.0, vel=0.25, falas=[(0.6, "a5")], silencio=True, trilha=None)
    congela(f, 19.0, minimo=3.4, marca=dict(caixa=A2, fator=1.5, t0=0.35), z1=1.46, zt0=1.0, zd=2.0,
            alvo0=A2, alvo1=A2, silencio=True, trilha=None)
    congela(f, 19.0, falas=[(0.4, "a6")], minimo=6.0, marca=dict(caixa=A3, fator=1.75, t0=2.7),
            z0=1.46, z1=2.5, zt0=0.0, zd=2.5, alvo0=A2, alvo1=A3, clarear=1.0, cl_t0=2.6, alvo_cl=A3, pancada=False,
            silencio=True, trilha=None)
    toca(f, 19.0, 27.0, falas=[(0.3, "a7")], sfx=[(7.2, "pancada")], silencio=True, trilha=None)
    congela(f, 27.0, minimo=2.0, pancada=False, silencio=True, trilha=None)
    congela(f, 27.0, falas=[(0.2, "a8")], minimo=3, z1=1.3, zt0=0, zd=8, alvo0=A1, alvo1=A1, pancada=False, trilha="cordas")
    congela(f, 19.0, falas=[(0.3, "a9")], minimo=3.5, z0=2.5, z1=2.5, alvo0=A3, alvo1=A3, clarear=1.0, alvo_cl=A3,
            pancada=True)
    retrato("a10")
    toca(f, 6.0, 13.0, vel=7.0 / max(7.0, dur_fala("a11") + 0.8), falas=[(0.3, "a11")])
    congela(f, 19.0, falas=[(1.2, "a12")], minimo=4, marca=dict(caixa=A3, fator=1.75, t0=-1, pulsa=True),
            z0=2.5, z1=2.5, alvo0=A3, alvo1=A3, clarear=1.0, alvo_cl=A3, pancada=False, silencio=True, trilha=None)
    fecha_ficha("01-A", ["Hampton Court, Inglaterra. 2003."], 4, 0.7, "a13", trilha="cordas")
    transicao("a14", f, 27.0)


def retrato(fid):
    img = cv2.imread(str(Path("/tmp/claude-0/abrigo/ret/catarina.jpg")))
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY); g = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
    sep = np.clip(g * np.array([0.78, 0.92, 1.05]), 0, 255).astype(np.uint8)
    papel = M.PAPEL.copy(); r = cv2.resize(sep, (400, 403))
    papel[110:513, 70:470] = r; cv2.rectangle(papel, (64, 104), (476, 519), (60, 60, 70), 3)
    cv2.rectangle(papel, (200, 88), (260, 130), (150, 150, 160), -1)                       # clipe
    M.texto(papel, "CATARINA HOWARD", (520, 170), 40, cor=(30, 30, 40), f=M.F_MAQ, sombra=False)
    for k, s in enumerate(["5ª esposa de Henrique VIII", "presa em Hampton Court", "executada em 1542",
                           "", "retrato atribuído a", "Hans Holbein (dom. público)"]):
        M.texto(papel, s, (520, 240 + 46 * k), 28, cor=(40, 40, 50), f=M.F_MAQ, sombra=False)
    add(Beat(falas_dur([(0.4, fid)]), lambda tl, i: M.na_mesa(papel, tl, ang=1.5), [(0.4, fid)], [], (), "cordas"))


def fecha_ficha(reg, linhas, n, intervalo, fid, trilha="mesma", treme=False, t_fala=None):
    t_ini = 0.6; fim = t_ini + intervalo * (n - 1) + 0.5
    tf = t_fala if t_fala is not None else fim
    b = ficha(reg, linhas + ["", "ESCALA DO ABRIGO:"], falas=[(tf, fid)], lamp=(n, t_ini, intervalo, treme), trilha=trilha)
    car = b.dur + 0.2
    ficha(reg, linhas + ["", "ESCALA DO ABRIGO:"], lamp=(n, -10, 0, False), carimbo_em=0.35, minimo=1.8, trilha=trilha)
    TL[-1].sfx = [(0.35, "carimbo")]


def transicao(fid, c, t, trilha="drone"):
    tf = lambda tl, i: M.faixas_rebobina(tela_de(c, t, "pausa", tl, seed=i, sem_osd=True) // 2, i)
    mesa([(0.4, fid)], tela_fn=tf, fichas=0, trilha=trilha)


def caso2():
    f = B
    ficha("01-B", ["Corredor de um hotel da rede Wingate,", "Illinois, Estados Unidos.",
                   "Data na descrição: 14 de setembro de 2003.", "Publicado em 2012.", "Fonte: canal Jimmynut22."],
          trilha="zumbido")
    entra(f, 20.0, [(0.5, "b1")], minimo=2.6)
    toca(f, 20.0, 31.0, falas=[(0.2, "b2")])
    congela(f, 31.0, falas=[(2.2, "b3")], minimo=2.2 + dur_fala("b3") + 4.8, marca=dict(caixa=B1, fator=1.42, t0=0.4),
            z1=1.23, zt0=1.0, alvo0=B1, alvo1=B1, pancada=False, trilha="zumbido_sobe")
    toca(f, 31.0, 35.0, z=1.23, alvo=B1, audio=1.0, silencio=True, trilha=None)      # o grito, som original
    preto(1.5)
    toca(f, 31.3, 33.0, vel=0.25, z=1.23, alvo=B1, audio=0.8, audio_grave=True, falas=[(3.6, "b4")], silencio=True, trilha=None)
    fita(f, 33.0, 89.0, 0.8, trilha=None, silencio=True)
    toca(f, 89.0, 90.215, vel=0.25, silencio=True, trilha=None)
    congela(f, 90.215, falas=[(4.0, "b5")], minimo=6, marca=dict(caixa=B2, fator=1.75, t0=0.35), z1=2.5, zt0=1.1,
            alvo0=B3, alvo1=B3, silencio=True, trilha=None)
    toca(f, 40.0, 40.0 + dur_fala("b6") + 0.8, falas=[(0.3, "b6")], trilha="piano")
    d7 = dur_fala("b7")
    tf = lambda tl, i: tela_de(f, 31.0, "pausa", tl, seed=i)
    b = mesa([(0.3, "b7")], tela_fn=tf, empurra=0.08)
    base_fn = b.fn
    b.fn = lambda tl, i: etiqueta(base_fn(tl, i), "2 MILHÕES DE VIEWS EM 24 H · SNOPES", suave((tl - 0.3 - d7 * 0.35) / 0.3))
    toca(f, 80.0, 89.5, falas=[(0.3, "b8")])
    congela(f, 32.5, falas=[(1.2, "b9")], minimo=4, marca=dict(caixa=B1, fator=1.42, t0=-1, pulsa=True),
            z0=1.23, z1=1.23, alvo0=B1, alvo1=B1, pancada=False, silencio=True, trilha=None)
    fecha_ficha("01-B", ["Wingate, Illinois. Quarto 209."], 5, 0.3, "b10", trilha="piano")
    transicao("b11", f, 31.0, trilha="caixinha")


def caso3():
    f = C
    ficha("01-C", ["CAIC de Araucária, região", "metropolitana de Curitiba (PR).", "Março de 2017.",
                   "Fonte: vídeo de celular que", "viralizou nas redes."], falas=[(0.8, "c1")], trilha="caixinha")
    entra(f, 36.5, [(0.4, "c2")], minimo=3)
    toca(f, 36.5, 47.5, audio=0.9, silencio=True, trilha=None)                     # passada limpa, som original
    # a batida três vezes em câmera lenta, som grave e arrastado
    fita(f, 47.5, 42.9, 0.6, trilha=None, silencio=True)
    toca(f, 42.9, 43.7, vel=0.25, audio=0.9, audio_grave=True, falas=[(0.3, "c3")], silencio=True, trilha=None)
    TL[-1].dur = 3.2
    fita(f, 43.7, 42.9, 0.4, trilha=None, silencio=True)
    toca(f, 42.9, 43.7, vel=0.25, audio=0.9, audio_grave=True, silencio=True, trilha=None)
    fita(f, 43.7, 42.9, 0.4, trilha=None, silencio=True)
    resta = max(3.2, dur_fala("c3") + 0.3 - (3.2 + 0.4 + 3.2 + 0.4))
    toca(f, 42.9, 43.7, vel=0.25, audio=0.9, audio_grave=True, minimo=resta, silencio=True, trilha=None)
    toca(f, 45.0, 47.0, vel=0.25, silencio=True, trilha=None)
    congela(f, 47.0, falas=[(3.6, "c4")], minimo=5, marca=dict(caixa=C1, fator=1.5, t0=0.35), z1=2.17, zt0=1.0,
            alvo0=C1, alvo1=C1, clarear=1.0, cl_t0=3.0, alvo_cl=C1, trilha="pulso")
    toca(f, 36.5, 42.0, falas=[(0.2, "c5")], trilha="pulso")
    congela(f, 42.0, minimo=2.0, pancada=False, silencio=True, trilha=None)
    toca(f, 36.5, 47.4, audio=0.5, falas=[(0.3, "c6")], trilha=None)
    congela(f, 47.0, falas=[(0.5, "c7")], minimo=7.5, z1=2.17, zt0=0.2, zd=3.0, alvo0=C1, alvo1=C1, clarear=1.0,
            cl_t0=0.5, alvo_cl=C1, pancada=False, trilha="pulso",
            sfx=[(1.0, "batida1"), (3.2, "batida2"), (5.4, "batida3")])
    congela(f, 47.0, falas=[(1.2, "c8")], minimo=4, marca=dict(caixa=C1, fator=1.5, t0=-1, pulsa=True), z0=2.17,
            z1=2.17, alvo0=C1, alvo1=C1, pancada=False, silencio=True, trilha=None)
    fecha_ficha("01-C", ["CAIC, Araucária (PR). 2017."], 3, 0.8, "c9", trilha="pulso")
    transicao("c10", f, 47.0, trilha="theremin")


def caso4():
    f = D
    ficha("01-D", ["Fórum de Santa Fé, Novo México,", "Estados Unidos. 15 de junho de 2007.",
                   "Fonte: câmera de segurança do fórum,", "via Santa Fe New Mexican e KRQE."],
          falas=[(0.8, "d1")], trilha="theremin")
    entra(f, 3.4, [(0.6, "d2")], minimo=3)
    toca(f, 3.4, 12.9)                                                            # passada limpa
    fita(f, 12.9, 4.4)
    toca(f, 4.4, 12.85, z=1.5, alvo=(48, 41, 39, 43), falas=[(0.2, "d3")],
         segue=dict(chaves=D1_KEYS, fator=1.75))                                 # o círculo segue a luz
    pts = [(x, y) for _, x, y in D1_CH]
    b = congela(f, 12.81, falas=[(0.8, "d4")], minimo=6, z0=1.5, z1=1.5, alvo0=(48, 41, 39, 43), alvo1=(48, 41, 39, 43))
    # o trajeto é desenhado na própria tela (antes do monitor)
    def fn(tl, i):
        fo = fonte(f); tela, jan = M.tela_clipe(fo, 12.81, 1.5, (48, 41, 39, 43))
        p = np.array([M.para_tela(fo, jan, x * fo.w / 100, y * fo.h / 100) for x, y in pts], np.float32)
        M.linha_trajeto(tela, p, suave((tl - 0.6) / 3.0))
        M.osd(tela, f["reg"], f["cred"], "pausa", 12.81, tl)
        return M.monitor(tela, seed=i)
    b.fn = lambda tl, i: fn(tl, i); b.sfx.append((0.6, "caneta"))
    toca(f, 99.0, 100.5, vel=0.25, falas=[(0.3, "d5")], trilha="theremin")
    TL[-1].fn = (lambda tl, i, d=TL[-1].dur: tela_de(f, min(100.5, 99.0 + tl * 0.25), "lento" if tl < 6 else "pausa", tl,
                                                     zoom_em(tl, 1.0, 4.0, 0.0, 2.8), D2, seed=i))
    congela(f, 100.5, minimo=3.5, marca=dict(caixa=D2, fator=1.5, t0=0.35), z0=4.0, z1=4.0, alvo0=D2, alvo1=D2,
            silencio=True, trilha=None)
    toca(f, 3.4, 12.9, falas=[(0.2, "d6")], trilha="tique")
    toca(f, 21.7, 24.6, falas=[(0.3, "d7")], trilha="tique")
    congela(f, 100.5, falas=[(1.2, "d8")], minimo=4, marca=dict(caixa=D2, fator=1.5, t0=-1, pulsa=True), z0=4.0,
            z1=4.0, alvo0=D2, alvo1=D2, pancada=False, silencio=True, trilha=None)
    fecha_ficha("01-D", ["Fórum de Santa Fé, EUA. 2007."], 2, 1.1, "d9", trilha="tique")
    transicao("d10", f, 12.9, trilha="bip")


def caso5():
    f = E
    ficha("01-E", ["Sanatório Finochietto, Buenos Aires,", "Argentina. Novembro de 2022.",
                   "Fonte: câmera de segurança do hospital,", "mostrada pela TN (Todo Noticias)."],
          falas=[(0.8, "e1")], trilha="bip")
    entra(f, 115.28, [(0.4, "e2")], minimo=3)
    toca(f, 115.28, 117.52)                                                       # passada limpa
    toca(f, 139.84, 146.1)
    fita(f, 146.1, 115.9, 0.7)
    toca(f, 115.9, 116.72, vel=0.25)
    congela(f, 116.72, minimo=4.2, marca=dict(caixa=E1, fator=1.5, t0=0.35), clarear=1.0, cl_t0=1.4, alvo_cl=E1)
    toca(f, 139.84, 146.1, falas=[(0.3, "e3")])
    toca(f, 141.8, 142.8, vel=0.25, falas=[(0.2, "e4")])
    congela(f, 142.8, falas=[(3.0, "e5")], minimo=5, marca=dict(caixa=E2, fator=1.5, t0=0.35), z1=1.56, zt0=1.0,
            alvo0=E2, alvo1=E2)
    congela(f, 142.8, falas=[(0.3, "e6")], minimo=3, z0=1.56, z1=1.56, alvo0=E2, alvo1=E2, pancada=False)
    congela(f, 142.8, minimo=3.0, z0=1.56, z1=1.56, alvo0=E2, alvo1=E2, pancada=False, trilha="plano")   # linha reta
    tf = lambda tl, i: tela_de(f, min(78.0, 72.0 + tl), "normal" if tl < 6 else "pausa", tl, seed=i)
    mesa([(0.3, "e7"), (0.9 + dur_fala("e7"), "e8")], tela_fn=tf, trilha="bip")
    toca(f, 139.84, 146.1, vel=6.26 / (dur_fala("e9") + 0.8), falas=[(0.3, "e9")])
    congela(f, 142.8, falas=[(1.2, "e10")], minimo=4, marca=dict(caixa=E2, fator=1.5, t0=-1, pulsa=True), z0=1.56,
            z1=1.56, alvo0=E2, alvo1=E2, pancada=False, silencio=True, trilha=None)
    fecha_ficha("01-E", ["Sanatório Finochietto, Argentina. 2022."], 5, 0.55, "e11", treme=True, trilha="bip")
    transicao("e12", f, 142.8, trilha="celesta")


def caso6():
    f = Fn
    ficha("01-F", ["Rancho Neverland, Califórnia,", "Estados Unidos. Julho de 2009.",
                   "Fonte: equipe do programa", "Larry King Live, da CNN."], falas=[(0.8, "f1")], trilha="celesta")
    entra(f, 276.0, [(0.4, "f2")], minimo=3)
    toca(f, 276.0, 288.0)                                                         # passada limpa
    fita(f, 288.0, 282.5, 0.6)
    toca(f, 282.5, 286.3, falas=[(0.2, "f3")], trilha=None, silencio=True)       # a celesta para
    fita(f, 286.3, 284.6, 0.5, trilha=None, silencio=True)
    toca(f, 284.6, 285.318, vel=0.25, segue=dict(chaves=F1_KEYS, fator=1.75), trilha=None, silencio=True)
    congela(f, 285.318, falas=[(3.8, "f4")], minimo=5, marca=dict(caixa=F1, fator=1.75, t0=-1), z1=2.5, zt0=0.8,
            alvo0=F1, alvo1=F1, clarear=1.0, cl_t0=3.0, alvo_cl=F1, trilha="vento")
    d5 = dur_fala("f5")
    congela(f, 285.318, falas=[(0.3, "f5")], minimo=4, pancada=False, z0=2.5, z1=1.0, zt0=0.0, zd=1.5, alvo0=F1, alvo1=F1,
            marca=dict(tipo="ret", caixa=F2A, t0=1.6, seed=21, some=1.6 + d5 * 0.5), trilha="vento")
    b = TL[-1]; base = b.fn
    def dois(tl, i, base=base, d5=d5):
        if tl < 1.6 + d5 * 0.5 + 0.3: return base(tl, i)
        return tela_de(f, 285.318, "pausa", tl, marca=dict(tipo="ret", caixa=F2B, t0=1.6 + d5 * 0.5 + 0.3, seed=22), seed=i)
    b.fn = dois; b.sfx += [(1.6, "caneta"), (1.9 + d5 * 0.5, "caneta")]
    toca(f, 286.5, 288.0, vel=0.25, falas=[(3.0, "f6")], minimo=6, trilha="vento")
    congela(f, 285.318, falas=[(1.2, "f7")], minimo=4, marca=dict(caixa=F1, fator=1.75, t0=-1, pulsa=True), z0=2.5,
            z1=2.5, alvo0=F1, alvo1=F1, clarear=1.0, alvo_cl=F1, pancada=False, silencio=True, trilha=None)
    fecha_ficha("01-F", ["Neverland, Califórnia. 2009."], 4, 0.7, "f8", trilha="vento")


def fecho():
    tf = lambda tl, i: tela_de(Fn, 287.5, "pausa", tl, seed=i, sem_osd=True)
    mesa([(0.5, "z1"), (1.4 + dur_fala("z1"), "z2"), (2.2 + dur_fala("z1") + dur_fala("z2"), "z3")], tela_fn=tf,
         fichas=6, trilha="drone_cordas", empurra=0.06)
    mesa([(0.3, "z4")], minimo=4.5, tela_fn=tf, fichas=6, luz=lambda tl, d: 1 - suave((tl - 2.8) / 1.2))
    def selo_vazio(tl, i):
        img = np.zeros((H, W, 3), np.uint8); k = suave(tl / 0.16)
        if k > 0:
            r = int(160 * (1 + 0.4 * (1 - k))); cv2.circle(img, (W // 2, H // 2), r, M.VERM, 14, cv2.LINE_AA)
            cv2.circle(img, (W // 2, H // 2), r - 26, M.VERM, 5, cv2.LINE_AA)
        return img
    add(Beat(2.2, selo_vazio, (), [(0, "carimbo")], (), None, True))
    preto(3.0)
    def aviso(tl, i):
        img = np.zeros((H, W, 3), np.uint8); a = suave(tl / 0.8)
        for k, s in enumerate(["Os trechos usados aqui pertencem a quem os gravou ou publicou,",
                               "e aparecem para análise e comentário. Se você é dono de algum desses vídeos",
                               "e não quer que ele apareça, entre em contato pelo e-mail da descrição."]):
            M.texto(img, s, (W // 2, 470 + 56 * k), 30, cor=(220, 220, 220), f=M.F_MONO, ancora="mm", alfa=a)
        return img
    add(Beat(falas_dur([(0.6, "z5")], 8.0), aviso, [(0.6, "z5")], (), (), None, True))


def montar_tl():
    TL.clear(); abertura(); caso1(); caso2(); caso3(); caso4(); caso5(); caso6(); fecho()
    t = 0.0
    for b in TL: b.ini = t; t += b.dur
    return t


# ---------------------------------------------------------------- vídeo
def quadro(i):
    t = i / FPS
    lo, hi = 0, len(TL) - 1
    while lo < hi:
        m = (lo + hi + 1) // 2
        if TL[m].ini <= t: lo = m
        else: hi = m - 1
    b = TL[lo]; out = b.fn(t - b.ini, i)
    if out.shape[:2] == (SH, SW): out = M.monitor(out, seed=i)
    return out


def render_parte(args):
    k, i0, i1, saida = args
    montar_tl()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "4500k", "-maxrate", "6M", "-bufsize", "12M",
                          "-pix_fmt", "yuv420p", saida], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(np.ascontiguousarray(quadro(i)).tobytes())
        if (i - i0) % 900 == 0: print(f"  parte {k}: {i - i0}/{i1 - i0}", flush=True)
    p.stdin.close(); p.wait(); return saida


# ---------------------------------------------------------------- áudio
def ler_audio(arq, t0, t1, vel=1.0, grave=False):
    af = []
    if vel != 1.0:
        af = [f"asetrate={int(SR * vel)},aresample={SR}"] if grave else [f"atempo={max(0.5, vel)}" if vel >= 0.5 else
                                                                          f"atempo=0.5,atempo={vel / 0.5}"]
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", str(M.VID / arq), "-ac", "1", "-ar", str(SR)]
    if af: cmd += ["-af", ",".join(af)]
    raw = subprocess.run(cmd + ["-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def fala_wav(fid):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(M.NARR / f"{fid}.wav"), "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def montar_audio(total):
    n = int(total * SR) + SR; voz, clip, fx, mus, sil = (np.zeros(n) for _ in range(5))

    def pos(t, x, tr):
        p = int(t * SR); m = min(len(x), n - p)
        if m > 0: tr[p:p + m] += x[:m]
    batida = ler_audio("C_caic.mp4", 43.05, 43.6)
    for b in TL:
        for o, fid in b.falas: pos(b.ini + o, fala_wav(fid), voz)
        for o, nome in b.sfx:
            if nome == "datilo": x = S.datilografia(getattr(b, "n_car", 60))
            elif nome.startswith("batida"):
                v = {"batida1": 0.6, "batida2": 0.45, "batida3": 0.35}[nome]
                x = ler_audio("C_caic.mp4", 43.05, 43.6, v, True) * 0.9
            else: x = S.EFEITOS[nome]()
            pos(b.ini + o, x, fx)
        for o, arq, t0, t1, vel, g, grave in b.clip_audio:
            x = ler_audio(arq, t0, t1, vel, grave) * g; pos(b.ini + o, x, clip)
        if b.silencio:
            p0, p1 = int(b.ini * SR), int((b.ini + b.dur) * SR); sil[p0:p1] = 1
    # trilha: trechos contínuos com a mesma chave
    atual, ini = None, 0.0
    marcas = []
    for b in TL:
        k = atual if b.trilha == "mesma" else b.trilha
        if k != atual:
            if atual: marcas.append((atual, ini, b.ini))
            atual, ini = k, b.ini
    if atual: marcas.append((atual, ini, total))
    for k, a, z in marcas:
        x = S.TRILHAS[k](z - a + 0.6); e = S.env(len(x), 0.6, 0.6); pos(a, x * e, mus)
    # mixagem: trilha abaixa sob a voz e some nos silêncios; chiado de fita sempre baixo, mais alto no silêncio
    env_v = np.convolve(np.abs(voz), np.ones(4800) / 4800, "same"); duck = 1 - 0.55 * np.clip(env_v / 0.03, 0, 1)
    sil_s = np.convolve(sil, np.ones(9600) / 9600, "same")
    mus *= duck * (1 - sil_s) * 0.55
    chi = S.chiado(n / SR, 0.010) * (1 + 3.0 * sil_s)
    voz = S.norm(voz, 0.85) if np.abs(voz).max() > 0 else voz
    mix = voz + clip * 0.9 + fx * 0.8 + mus + chi[:n]
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    out = TMP / "audio_previa.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        s = (np.clip(mix, -1, 1) * 32000).astype(np.int16); w.writeframes(np.repeat(s[:, None], 2, 1).tobytes())
    return out


if __name__ == "__main__":
    total = montar_tl(); nq = int(total * FPS)
    print(f"duração {total / 60:.1f} min, {len(TL)} trechos, {nq} quadros", flush=True)
    if "--quadros" in sys.argv:            # PNGs de conferência em tempos dados
        ts = [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1:]]
        for t in ts: cv2.imwrite(str(TMP / f"q_{t:07.2f}.jpg"), quadro(int(t * FPS)), [cv2.IMWRITE_JPEG_QUALITY, 85])
        sys.exit()
    aud = montar_audio(total); print("áudio ok", flush=True)
    if "--so-audio" in sys.argv: sys.exit()
    np_ = 4; cortes = np.linspace(0, nq, np_ + 1).astype(int)
    partes = [(k, cortes[k], cortes[k + 1], str(TMP / f"parte{k}.mp4")) for k in range(np_)]
    with Pool(np_) as pool: arqs = pool.map(render_parte, partes)
    lst = TMP / "lista.txt"; lst.write_text("".join(f"file '{a}'\n" for a in arqs))
    saida = TMP / "Registros01_previa.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(aud),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(saida)], check=True)
    for a in arqs: os.remove(a)
    print("ok", saida, flush=True)
