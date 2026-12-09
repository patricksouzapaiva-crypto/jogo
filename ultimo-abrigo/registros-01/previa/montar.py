"""Registros do Abrigo 01 — montagem da PRÉVIA (narração rápida, trilha sintetizada).
Linguagem tirada dos canais de "flagrantes" que mais retêm: gancho com cortes rápidos, passada limpa curta,
volta/avanço de fita no OSD, câmera lenta, congelar com pancada, UMA marcação por vez (círculo à mão; retângulo só
nas aberturas de Neverland), zoom lento, clarear com legenda, silêncio antes da revelação, número na tela.
v2: identidade do episódio (P1/P1b/P3/P9/P10, fichas reais, carimbos P5, VT323), casos C/D/F trocados por
virais mais fortes (Cork, Kentucky, Manchester), trilha tensa e baixa, aviso final em duas telas.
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
VIR = os.environ.get("ABRIGO_VIRAIS", "/tmp/claude-0/abrigo/virais") + "/"
C = dict(arq=VIR + "V_deerpark_cork.mp4", reg="01-C", cred="Imagens: Deerpark CBS, Cork (2017)")
D = dict(arq=VIR + "V_kentucky.mp4", reg="01-D", cred="Imagens: morador de Morehead, via Paranormality Magazine")
E = dict(arq="E_finochietto.mp4", reg="01-E", cred="Imagens: Sanatório Finochietto, via TN", recorte=(0, 0, 100, 80))
Fn = dict(arq=VIR + "V_manchester.mp4", reg="01-F", cred="Imagens: câmeras do escritório, Manchester (2012)")
A1, A2, A3 = (49, 27, 23, 36), (48, 29, 24, 43), (54.0, 30.8, 3.4, 6.0)
B1, B2, B3 = (34.5, 35, 19.5, 51), (37.5, 35.5, 7, 10), (38.4, 37.2, 2.8, 4.4)
# Cork: a placa de piso molhado (parada, voando, o lugar vazio)
C1, C2, C3 = (33, 72, 6, 21), (27, 70, 12, 18), (30, 69, 11, 25)
CK = [(82.9, 33, 72, 6, 21), (83.2, 27, 70, 12, 18), (83.5, 22, 75, 14, 17), (83.8, 19, 84, 12, 15)]
# Kentucky: a figura (de longe, no meio, de perto)
K0, K12, K21, K26 = (34, 46, 8, 14), (47, 39, 11, 19), (26, 26, 20, 52), (63, 50, 17, 40)
E1, E2 = (28, 0, 42, 45), (28, 38, 20, 40)
# Manchester: papel no chão da recepção, a explosão, o cartaz da empresa
M1, M2, M3 = (50, 62, 14, 12), (20, 15, 45, 70), (84, 40, 15, 23)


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


def ficha(reg, linhas=(), falas=(), minimo=0.0, trilha="mesma", lamp=None, carimbo_em=None, extra_sfx=()):
    """a ficha real do pacote no mata-borrão: o texto é datilografado (ou, com lamp, as lamparinas nascem)"""
    letra = reg[-1]; t_tec = 3.4
    fim_lamp = (lamp[1] + lamp[2] * (lamp[0] - 1) + 0.8) if lamp else 0
    dur = falas_dur(falas, max(minimo, (0.6 + t_tec + 1.6) if not lamp else fim_lamp))
    sf = [(0.5, "datilo")] if not lamp else [(lamp[1] + k * lamp[2], "estalo") for k in range(lamp[0])]
    sf += list(extra_sfx)

    def fn(tl, i):
        dig = 1.0 if lamp else (tl - 0.5) / t_tec
        return M.na_mesa(M.cartao(letra, dig, lamp, tl), tl)
    b = add(Beat(dur, fn, falas, sf, (), trilha)); b.n_car = int(t_tec * 24); return b


def entra(c, t, falas=(), minimo=2.5, liga=True, trilha="mesma"):
    """a moldura P3: o tubo acende e a câmera entra no vidro até o clipe encher o quadro"""
    dur = falas_dur(falas, minimo); dz = min(2.4, dur * 0.8)

    def fn(tl, i):
        tela = tela_de(c, t, "pausa", tl, seed=i)
        if tl < 0.4: tela = (tela * (tl / 0.4)).astype(np.uint8); tela[SH // 2 - 3:SH // 2 + 3] = 255
        k = (tl - 0.3) / dz
        if k >= 1: return M.monitor(tela, seed=i)
        out = M.p3_zoom(tela, max(0.0, k))
        if k > 0.85: out = cv2.addWeighted(M.monitor(tela, seed=i), (k - 0.85) / 0.15, out, 1 - (k - 0.85) / 0.15, 0)
        return out
    return add(Beat(dur, fn, falas, [(0.0, "liga")] if liga else [], (), trilha))


def mesa(falas=(), minimo=3.0, tela_fn=None, fichas=0, trilha="mesma", empurra=0.04, luz=None, sfx=(), cena_nome=None):
    """P1 (tubo desligado), P1b (ligado, com o clipe no vidro) ou P9 (as seis fichas), com empurrão lento"""
    dur = falas_dur(falas, minimo)
    nome = cena_nome or ("P9" if fichas else ("P1b" if tela_fn else "P1"))
    centro = M.centro_tela("P1b")

    def fn(tl, i):
        img = M.cena(nome, tela_fn(tl, i) if tela_fn else None, 1 + empurra * tl / dur, centro)
        if luz: img = (img * luz(tl, dur)).astype(np.uint8)
        return img
    return add(Beat(dur, fn, falas, sfx, (), trilha))


def ronda(c, inicios, falas, fatia_min=1.6):
    """ronda pelas câmeras: cada trecho em velocidade normal, corte seco entre eles"""
    dur = falas_dur(falas); fatia = max(fatia_min, dur / len(inicios))
    dur = max(dur, fatia * len(inicios))

    def fn(tl, i):
        k = min(len(inicios) - 1, int(tl / fatia)); lt = tl - k * fatia
        return tela_de(c, inicios[k] + lt, "normal", tl, seed=i)
    return add(Beat(dur, fn, falas, [(k * fatia, "corte") for k in range(1, len(inicios))], (), "mesma"))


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


def selo(texto_s="REGISTRO 01", dur=2.6, falas=(), sfx_t=0.0):
    """a abertura do pacote: o carimbo P5 REGISTRO 01 bate no escuro"""
    fundo = np.zeros((H, W, 3), np.float32); fundo[:] = M.FUNDO_ESCURO
    final = M.png("Abertura_Registro_01.png")[..., :3]

    def fn(tl, i):
        k = (tl - sfx_t) / 0.16
        if k >= 1.4: return final.copy()
        img = M.bate_carimbo(fundo, "P5_REGISTRO_01_transparente.png", min(1.0, k), largura=760)
        if k > 1: img = cv2.addWeighted(final, (k - 1) / 0.4, img, 1 - (k - 1) / 0.4, 0)
        return img
    return add(Beat(max(dur, falas_dur(falas)), fn, falas, [(sfx_t, "carimbo"), (sfx_t, "impacto")], (), None, True))


def etiqueta(img, s, k):
    """tarja de número na tela (estilo dos canais de flagrantes)"""
    if k <= 0: return img
    x, y = 120, 150 + int(30 * (1 - k)); fz = 60
    ft = M.fonte(M.F_MONO, fz); w = int(ft.getlength(s)) + 50
    cam = img.copy(); cv2.rectangle(cam, (x, y), (x + w, y + 80), M.VERM, -1)
    img[:] = cv2.addWeighted(cam, 0.9 * k, img, 1 - 0.9 * k, 0)
    M.texto(img, s, (x + 25, y + 40), fz, ancora="lm", alfa=k); return img


# ---------------------------------------------------------------- o episódio
def abertura():
    preto(0.9, trilha=None)                                                       # preto e chiado
    cortes = [(A, 19.0, A2, 1.5), (B, 90.215, B2, 1.75), (C, 83.3, C2, 1.4), (D, 21.4, K21, 1.2),
              (E, 142.8, E2, 1.5), (Fn, 257.7, M2, 1.1)]
    for k, (c, t, cx, fa) in enumerate(cortes):
        d = 0.62
        add(Beat(d, (lambda c, t, cx, fa, k: lambda tl, i: M.monitor(
            tela_de(c, t, "pausa", tl, marca=dict(caixa=cx, fator=fa, t0=0.1, seed=10 + k), seed=i,
                    volta=tl < 0.06, sem_osd=True), seed=i))(c, t, cx, fa, k),
                 sfx=[(0, "corte"), (0.1, "caneta")], trilha="coracao"))
    preto(1.1)
    selo("REGISTRO 01", 3.0, falas=[(0.9, "ab1")], sfx_t=0.0)
    mesa([(0.3, "ab2")], trilha="coracao", empurra=0.07)                          # P1, tubo desligado, zoom lento
    colagem([(A, 13.5), (B, 20.0), (C, 80.0), (D, 12.0), (E, 139.84), (Fn, 248.0)],
            [(0.2, "ab3"), (0.4 + dur_fala("ab3"), "ab4")])
    TL[-1].sfx += [(0.0, "clique"), (0.0, "liga")]
    ficha("01-?", falas=[(0.2, "ab5")], lamp=(5, 2.6, 0.9))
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
    img, m = M.retrato()

    def fn(tl, i):
        out = M.na_mesa(img, tl, ang=1.5, mascara=m)
        return M.texto(out, "CATARINA HOWARD · RETRATO IMAGINADO", (W // 2, H - 40), 44, ancora="md", cor=(225, 225, 225))
    add(Beat(falas_dur([(0.4, fid)]), fn, [(0.4, fid)], [], (), "cordas"))


def fecha_ficha(reg, linhas, n, intervalo, fid, trilha="mesma", treme=False, t_fala=None):
    """as lamparinas nascem uma a uma (seis quadros cada), e depois bate ARQUIVADO"""
    letra = reg[-1]; t_ini = 0.6; fim = t_ini + intervalo * (n - 1) + 0.5
    tf = t_fala if t_fala is not None else fim
    lamp = (n, t_ini, intervalo)
    dur = falas_dur([(tf, fid)], fim + 0.6)
    sf = [(t_ini + k * intervalo, "estalo") for k in range(n)]
    add(Beat(dur, lambda tl, i: M.na_mesa(M.cartao(letra, 1, lamp, tl), tl), [(tf, fid)], sf, (), trilha))
    t_base = dur

    def fn(tl, i):
        k = suave((tl - 0.35) / 0.12) if tl >= 0.35 else 0
        tre = 9 * max(0.0, 1 - (tl - 0.35) / 0.25) if tl >= 0.35 else 0
        return M.na_mesa(M.cartao(letra, 1, lamp, t_base + tl, k), t_base + tl, tremor=tre)
    add(Beat(1.9, fn, (), [(0.35, "carimbo")], (), trilha))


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
    ficha("01-C", falas=[(0.8, "c1")], trilha="caixinha")
    entra(f, 60.0, [(0.4, "c2")], minimo=3)
    toca(f, 60.0, 72.0, falas=[(0.4, "c3"), (1.6 + dur_fala("c3"), "c4")], marca=dict(caixa=C1, fator=1.7, t0=0.4),
         trilha="vidro")
    # a espera e a placa: subida que corta seco, silêncio, impacto grave quando ela é arrancada
    toca(f, 79.7, 86.0, sfx=[(0.0, "sobe"), (3.3, "impacto")], silencio=True, trilha=None)
    fita(f, 86.0, 82.6, 0.6, trilha=None, silencio=True)
    toca(f, 82.6, 84.2, vel=0.25, falas=[(0.3, "c5")], segue=dict(chaves=CK, fator=1.6), trilha="drone")
    congela(f, 83.3, minimo=3.6, marca=dict(caixa=C2, fator=1.5, t0=0.35), z1=2.0, zt0=0.8, alvo0=C2, alvo1=C2,
            clarear=0.8, cl_t0=1.5, alvo_cl=C2, pancada=False, silencio=True, trilha=None)
    d6 = dur_fala("c6")
    b = mesa([(0.3, "c6")], tela_fn=lambda tl, i: tela_de(f, 83.3, "pausa", tl, seed=i), empurra=0.08, trilha="drone")
    base_fn = b.fn
    b.fn = lambda tl, i: etiqueta(base_fn(tl, i), "PEGADINHA OU POLTERGEIST?", suave((tl - 0.3 - d6 * 0.2) / 0.3))
    toca(f, 2.0, 2.0 + dur_fala("c7") + 0.8, falas=[(0.3, "c7")], trilha="caixinha")
    toca(f, 86.0, 98.0, falas=[(0.3, "c8")], marca=dict(tipo="ret", caixa=C3, t0=0.3 + dur_fala("c8") * 0.55, seed=31),
         trilha="vidro")
    congela(f, 83.3, falas=[(1.2, "c9")], minimo=4, marca=dict(caixa=C2, fator=1.5, t0=-1, pulsa=True), z0=2.0,
            z1=2.0, alvo0=C2, alvo1=C2, clarear=0.8, alvo_cl=C2, pancada=False, silencio=True, trilha=None)
    fecha_ficha("01-C", [], 3, 0.8, "c10", trilha="caixinha")
    transicao("c11", f, 86.0, trilha="vento")


def caso4():
    f = D
    ficha("01-D", falas=[(0.8, "d1")], trilha="vento")
    entra(f, 2.0, [(0.4, "d2")], minimo=2.4)
    congela(f, 2.0, falas=[(0.3, "d3")], minimo=4, marca=dict(caixa=K0, fator=1.7, t0=0.4), z1=1.6, zt0=1.0,
            alvo0=K0, alvo1=K0, pancada=False, trilha="vento")
    toca(f, 6.0, 19.6, falas=[(0.3, "d4")], sfx=[(10.4, "sobe")], trilha="vidro")
    toca(f, 19.6, 24.0, sfx=[(0.75, "impacto")], silencio=True, trilha=None)           # ela chega perto
    toca(f, 20.4, 23.0, vel=0.4, z=1.25, alvo=K21, clarear=0.6, alvo_cl=K21, falas=[(0.3, "d5")], trilha="drone")
    mesa([(0.3, "d6")], tela_fn=lambda tl, i: tela_de(f, 21.4, "pausa", tl, seed=i), empurra=0.08, trilha="vento")
    toca(f, 24.0, 32.5, falas=[(0.3, "d7")], trilha="vento")
    congela(f, 26.0, falas=[(0.3, "d8")], minimo=3, z1=1.3, zt0=0.5, alvo0=K26, alvo1=K26, pancada=False, trilha="vento")
    congela(f, 21.4, falas=[(1.2, "d9")], minimo=4, marca=dict(caixa=K21, fator=1.25, t0=-1, pulsa=True), z0=1.25,
            z1=1.25, alvo0=K21, alvo1=K21, clarear=0.6, alvo_cl=K21, pancada=False, silencio=True, trilha=None)
    fecha_ficha("01-D", [], 4, 0.7, "d10", trilha="vento")
    transicao("d11", f, 21.4, trilha="bip")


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
    ficha("01-F", falas=[(0.8, "f1")], trilha="tique")
    entra(f, 0.5, minimo=2.2)
    ronda(f, [2.5, 6.0, 21.0, 26.0, 36.5, 41.5, 46.5], [(0.2, "f2")])
    toca(f, 247.3, 251.0, falas=[(0.3, "f3")], marca=dict(caixa=M1, fator=1.6, t0=1.6), trilha="tique")
    # "E então…": a fileira de arquivos, o corte para a recepção e os papéis explodindo
    toca(f, 253.0, 262.0, falas=[(0.2, "f4")], sfx=[(1.2, "sobe"), (4.4, "impacto")], silencio=True, trilha=None)
    fita(f, 262.0, 257.2, 0.6, trilha=None, silencio=True)
    toca(f, 257.2, 258.4, vel=0.15, falas=[(0.4, "f5")], marca=dict(tipo="ret", caixa=M2, t0=1.4, seed=41), trilha="drone")
    mesa([(0.3, "f6")], tela_fn=lambda tl, i: tela_de(f, 257.8, "pausa", tl, seed=i), empurra=0.08, trilha="tique")
    toca(f, 0.0, 3.4, falas=[(0.3, "f7")], marca=dict(tipo="ret", caixa=M3, t0=0.3 + dur_fala("f7") * 0.3, seed=42),
         trilha="tique")
    congela(f, 257.8, falas=[(1.2, "f8")], minimo=4, marca=dict(tipo="ret", caixa=M2, t0=-1, pulsa=True, seed=41),
            pancada=False, silencio=True, trilha=None)
    fecha_ficha("01-F", [], 4, 0.7, "f9", trilha="tique")


def fecho():
    tf = lambda tl, i: tela_de(Fn, 257.8, "pausa", tl, seed=i, sem_osd=True)
    mesa([(0.5, "z1"), (1.4 + dur_fala("z1"), "z2"), (2.2 + dur_fala("z1") + dur_fala("z2"), "z3")], tela_fn=tf,
         fichas=6, trilha="drone_cordas", empurra=0.05)
    # o carimbo sobre as seis fichas (P9), e a fala final
    d4 = falas_dur([(0.3, "z4")], 4.0)
    def p9(tl, i):
        img = M.cena("P9", tf(tl, i))
        return M.bate_carimbo(img.astype(np.float32), "P5_ARQUIVADO_transparente.png",
                              suave((tl - d4 + 1.4) / 0.14) if tl > d4 - 1.4 else 0, largura=430, cx=952, cy=835, ang=4)
    add(Beat(d4, p9, [(0.3, "z4")], [(d4 - 1.4, "carimbo")], (), "drone_cordas"))
    # corte seco para P10 com o clique, 1,5 s de silêncio, preto, o carimbo de moldura vazia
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
    # as duas telas de aviso (modelo SVG do pacote), com a voz lendo
    d5 = dur_fala("z5"); txt = [x for k, x in __import__("falas").BLOCOS["fecho"] if k == "z5"][0]
    corte = txt.index("Se você"); t1 = 0.6 + d5 * corte / len(txt)
    def aviso(tl, i):
        n = 0 if tl < t1 else 1; t0 = 0 if n == 0 else t1
        a = suave((tl - t0) / 0.6); return (M.tela_aviso(n) * a).astype(np.uint8)
    add(Beat(max(0.6 + d5 + 2.5, t1 + 6.0), aviso, [(0.6, "z5")], (), (), None, True))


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
    for b in TL:
        for o, fid in b.falas: pos(b.ini + o, fala_wav(fid), voz)
        for o, nome in b.sfx:
            if nome == "datilo": x = S.datilografia(getattr(b, "n_car", 60))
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
    # v2: o leito nunca some de vez sob a voz (abaixa 45%); nos silêncios sai a trilha e fica só o chiado da fita
    env_v = np.convolve(np.abs(voz), np.ones(4800) / 4800, "same"); duck = 1 - 0.45 * np.clip(env_v / 0.03, 0, 1)
    sil_s = np.convolve(sil, np.ones(9600) / 9600, "same")
    mus *= duck * (1 - sil_s) * 0.42
    chi = S.chiado(n / SR + 0.01, 0.008)[:n] * (1 + 2.5 * sil_s)
    voz = S.norm(voz, 0.85) if np.abs(voz).max() > 0 else voz
    mix = voz + clip * 0.6 + fx * 0.75 + mus + chi[:n]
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
