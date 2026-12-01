"""O QUE É A CRIATURA? #3 — Sorria: as peças com a identidade PRÓPRIA do episódio (01/12; PROMPTS_IDENTIDADE.md).
O prontuário de um hospital psiquiátrico: mesa de metal sob luz FLUORESCENTE que pisca (≠ luminária do #1, vela do #2),
letra de máquina de escrever (Special Elite), anotação à caneta, um vermelho só (o carimbo e o sorriso).
Motor do #1 (cinema01/identidade/criatura.py: câmera, sombra, grão) + utilidades do #2 (feitico.py: renderizar, Sons).
Peças:
  abertura   a pasta do paciente abre; a Polaroid riscada cai; uma caneta desenha o SORRISO; o carimbo bate "Nº 3"
  pista      prancheta: "PISTA 1" carimbado + a frase datilografada; um sorrisinho à caneta no canto
  teoria     frasco de remédio âmbar; no rótulo, "SUSPEITO I" e o nome datilografados
  suspeito / checklist   ficha de avaliação: 7 quadradinhos; ✓ à caneta; ✗ rasura; "N DE 7"; DESCARTADA = carimbo "ALTA"
  placar     negatoscópio: 4 Polaroids; a luz atrás acende conforme a força; descartado = apaga + carimbo "ALTA"
  veredito   a ficha com o sorriso de sangue; o carimbo "DIAGNÓSTICO" bate; "Parasita." datilografado
  spoiler    "SPOILER" datilografado + "pule para mm:ss"; duas faixas de contenção cruzam a tela
  prova      a pulseira de internação com o nome da prova (DUCHENNE · WERTHER · KURU)
Uso: python3 prontuario.py <peça> saida.mp4 [n|desc] [previa=t1,t2]"""
import math, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parents[1] / "cinema02-obsessao" / "identidade"))
import feitico as Fz  # noqa: E402  (importa o motor do #1 junto)
K = Fz.K
K.CAM = Fz.CAM = CAM = AQUI / "camadas"
from criatura import W, H, ease, eout, lin, de_pil, mat_cam, mat_obj, por, FONTES  # noqa: E402

ELITE = str(FONTES / "SpecialElite-Regular.ttf")
STENCIL = str(FONTES / "StardosStencil-Bold.ttf")
TINTA = (30, 28, 34)              # fita da máquina (RGB)
CANETA = (22, 30, 70)            # caneta esferográfica azul-escura
VERM = (178, 22, 26)             # o único vermelho: carimbo
rng = np.random.default_rng(23)
Sons = Fz.Sons

EP = {
    "pistas": ["Ela passa pelo olhar", "Uma semana", "Só você vê", "Ela usa quem você ama", "Ela sabe o que você esconde",
               "Existe uma saída. E ela é pior", "O sorriso"],
    "itens": ["passa pelo olhar", "uma semana", "só você vê", "usa quem você ama", "sabe o que você esconde",
              "a saída é pior", "o sorriso"],
    # ✓ de cada suspeito (o julgamento derruba: a doença, depois a culpa, depois a corrente)
    "suspeitos": [("A CORRENTE", [1, 1, 0, 0, 0, 1, 0]), ("O PARASITA", [1, 1, 1, 1, 1, 1, 1]),
                  ("A MORTE QUE RI", [1, 1, 0, 0, 0, 0, 1]), ("A CULPA", [1, 0, 1, 1, 1, 0, 0])],
    "provas": ["DUCHENNE", "WERTHER", "KURU"],
}
ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII"]


# ------------------------------------------------------------------ luz fluorescente e acabamento frio
def luz_fluor(t, cx, cy, z, rot, foco=(960, 520)):
    M = mat_cam(cx, cy, z, rot)
    yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32) * 4
    inv = np.linalg.inv(M); wx = inv[0, 0] * xx + inv[0, 1] * yy + inv[0, 2]; wy = inv[1, 0] * xx + inv[1, 1] * yy + inv[1, 2]
    d = ((wx - foco[0]) / 1100) ** 2 + ((wy - foco[1]) / 700) ** 2
    ciclo = (t * 1.0) % 7.3                           # a lâmpada falha: duas piscadas a cada ~7 s
    falha = 0.45 if (0.30 < ciclo < 0.36 or 0.48 < ciclo < 0.55) else 0.0
    zumbido = 1 + 0.012 * math.sin(t * 2 * math.pi * 60 / 7.0)
    L = (0.70 + 0.55 * np.exp(-d * 1.1)) * (1 - falha) * zumbido
    return cv2.resize(L.astype(np.float32), (W, H))


def acabar_frio(tela, L, t, fim, fade=True):
    img = tela * L[..., None]
    img = img * np.array([1.0, 1.04, 0.92], np.float32)            # verde-hospital desbotado (BGR)
    cinza = img.mean(2, keepdims=True); img = img * 0.82 + cinza * 0.18
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.5 * np.clip(((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2 - 0.12, 0, 1)
    img = img * v[..., None]
    img += (rng.standard_normal((H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)) * 0.022
    f = lin(t, 0, 0.45) if not fade else min(lin(t, 0, 0.45), 1 - lin(t, fim - 0.5, 0.5))
    return (np.clip(img * f, 0, 1) * 255).astype(np.uint8)


Fz.luz_vela = luz_fluor          # o renderizar do #2 usa estes dois nomes
Fz.acabar = acabar_frio
renderizar = Fz.renderizar
carregar = Fz.carregar
cabe = Fz.cabe


def fundo(nome="ID41_mesa_1.png", larg=2250):
    img = carregar(nome)
    return img, mat_obj(960, 540, larg / img.shape[1], 0, img.shape[1], img.shape[0])


# ------------------------------------------------------------------ texto datilografado, carimbo, caneta
def datilo(im, linhas, prog):
    """linhas = [(texto, fonte, tam, cor, x, y)] em fração do papel; prog 0..1 revela LETRA A LETRA (máquina)"""
    out = im.copy(); d = ImageDraw.Draw(out)
    tot = sum(len(l[0]) for l in linhas); n = int(round(prog * tot))
    for txt, arq, tam, cor, x, y in linhas:
        if n <= 0: break
        f = ImageFont.truetype(arq, tam); X, Y = x * im.width, y * im.height
        w = f.getlength(txt)
        if X < 0.03 * im.width - 1 or X + w > 0.97 * im.width + 1:
            raise SystemExit(f"TEXTO CORTADO: '{txt}' ({tam}px) {X:.0f}–{X + w:.0f} no papel de {im.width}px")
        d.text((X, Y), txt[:n], font=f, fill=cor + (232,)); n -= len(txt)
    return out


def carimbo_img(linhas, larg=900, alt=300):
    """impressão de carimbo vermelho com falhas de tinta e moldura (RGBA)"""
    im = Image.new("L", (larg, alt), 0); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, larg - 8, alt - 8), 18, outline=255, width=10)
    tams = [cabe(l, STENCIL, int(alt * (0.62 if len(linhas) == 1 else 0.36)), larg * 0.84) for l in linhas]
    tot = sum(t * 1.1 for t in tams); y = (alt - tot) / 2 - 6
    for l, t in zip(linhas, tams):
        f = ImageFont.truetype(STENCIL, t); d.text(((larg - d.textlength(l, font=f)) / 2, y), l, font=f, fill=255); y += t * 1.1
    a = np.asarray(im).astype(np.float32) / 255
    r1 = cv2.GaussianBlur(rng.random((alt, larg)).astype(np.float32), (0, 0), 2.0)
    r2 = cv2.GaussianBlur(rng.random((alt, larg)).astype(np.float32), (0, 0), 12)
    a = np.clip(a * np.clip((r1 - 0.36) * 4 + (r2 - 0.5) * 2.5 + 0.6, 0, 1), 0, 1) * 0.9
    out = np.zeros((alt, larg, 4), np.uint8); out[..., 0], out[..., 1], out[..., 2] = VERM
    out[..., 3] = (cv2.GaussianBlur(a, (0, 0), 0.7) * 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def estampar(im, stamp, cx, cy, ang, prog):
    """carimba (prog 0→1: a tinta aparece de uma vez quando o carimbo toca) o RGBA 'stamp' no papel 'im' (centro em px)"""
    if prog <= 0: return im
    s = stamp.rotate(ang, expand=True, resample=Image.BICUBIC)
    a = np.asarray(s.getchannel("A")).astype(np.float32) * min(1, prog); s.putalpha(Image.fromarray(a.astype(np.uint8)))
    out = im.copy(); out.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2))); return out


def caneta_traco(d, pts, prog, larg=7, cor=CANETA):
    if prog <= 0 or len(pts) < 2: return
    n = max(2, int(len(pts) * min(1, prog)))
    d.line(pts[:n], fill=cor + (235,), width=larg, joint="curve")


def visto(x, y, tam):
    a, b, c = (x - tam * .4, y), (x - tam * .08, y + tam * .34), (x + tam * .5, y - tam * .45)
    return [(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s) for s in np.linspace(0, 1, 8)] + \
           [(b[0] + (c[0] - b[0]) * s, b[1] + (c[1] - b[1]) * s) for s in np.linspace(0, 1, 14)]


def rasura(x, y, tam):
    pts = []
    for k in range(24):
        s = k / 23; pts.append((x - tam * .5 + tam * s, y + tam * .35 * math.sin(s * math.pi * 7)))
    return pts


def sorriso_caneta(x, y, tam):
    """o sorrisinho à caneta (a assinatura do #3): dois pontos e um arco largo demais"""
    arco = [(x + tam * math.cos(a_), y + tam * 0.55 * math.sin(a_)) for a_ in np.linspace(0.15, math.pi - 0.15, 22)]
    return arco


# ------------------------------------------------------------------ ABERTURA
def abertura(saida, num="3", filme="Sorria"):
    DUR = 9.2
    mesa, Mm = fundo("ID41_mesa_1.png")
    fech = carregar("ID50_pasta_fechada_1.png"); aber = Image.open(CAM / "ID50_pasta_aberta_1.png").convert("RGBA")
    pol0 = Image.open(CAM / "ID45_polaroid_1.png").convert("RGBA"); pol1 = Image.open(CAM / "ID45_polaroid_sorriso_1.png").convert("RGBA").resize(pol0.size)
    car = carregar("ID47_carimbo_1.png"); can = carregar("ID51_caneta_1.png")
    stamp = carimbo_img([f"ARQUIVO Nº {num}"], 620, 150)
    aw, ah = aber.size; ea = 1500 / aw; ef = ea * ah / fech.shape[0]
    pw, ph = pol0.size; ep = 0.40 * ah * ea / ph
    cache = {}; som = Sons()

    def pasta(ps):        # a pasta aberta com o carimbo na aba esquerda (ps = tinta)
        k = round(ps, 2)
        if k not in cache:
            cache[k] = de_pil(estampar(aber, stamp, aw * 0.25, ah * 0.32, 8, ps))
        return cache[k]
    pc = {}

    def polaroid(pr):     # o sorriso vermelho aparece da esquerda p/ a direita, seguindo a caneta
        k = round(pr, 2)
        if k not in pc:
            m = Image.new("L", pol0.size, 0); ImageDraw.Draw(m).rectangle((0, 0, int(pw * (0.25 + 0.55 * pr)) if pr > 0 else 0, ph), fill=255)
            from PIL import ImageFilter
            m = m.filter(ImageFilter.GaussianBlur(14)); img = Image.composite(pol1, pol0, m) if pr > 0 else pol0
            pc[k] = de_pil(img)
        return pc[k]
    tit = Image.new("RGBA", (1800, 420), (0, 0, 0, 0)); tc = {}

    def titulo(p1, p2):
        k = (round(p1, 2), round(p2, 2))
        if k not in tc:
            a = "O QUE É A CRIATURA?"; ta = cabe(a, ELITE, 130, 1800 * 0.9)
            b = f"arquivo nº {num} · {filme}"; tb = cabe(b, ELITE, 92, 1700)
            im = datilo(tit, [(a, ELITE, ta, (232, 228, 214), (1 - ImageFont.truetype(ELITE, ta).getlength(a) / 1800) / 2, 0.06)], p1)
            im = datilo(im, [(b, ELITE, tb, (215, 50, 50), (1 - ImageFont.truetype(ELITE, tb).getlength(b) / 1800) / 2, 0.55)], p2)
            tc[k] = de_pil(im)
        return tc[k]

    def quadro(t):
        z = 1.08 - 0.06 * ease(lin(t, 0, DUR)); C = mat_cam(960, 520, z, 0.4 * math.sin(t * 0.35))
        tela = np.zeros((H, W, 3), np.float32); por(tela, mesa, C @ Mm)
        som(t, 0.0, "ep09_fluorescente", -14)
        u = eout(lin(t, 0.1, 0.9)); som(t, 0.15, "ep09_papel", -12)
        cx, cy = 960, 470
        abre = ease(lin(t, 1.3, 0.6)); som(t, 1.3, "ep09_papel", -10)
        Ma = mat_obj(cx, cy - (1 - u) * 900, ea, -1.5, aw, ah)
        if abre < 1:   # a pasta fechada fica sobre a metade direita da aberta
            Mf = mat_obj(cx + aw * ea * 0.25, cy - (1 - u) * 900, ef, -1.5, fech.shape[1], fech.shape[0])
            por(tela, fech, C @ Mf, alfa=1 - abre, sombra=1, z=0.08)
        ps = 1.0 if t > 5.05 else 0.0
        por(tela, pasta(ps), C @ Ma, alfa=abre, sombra=1, z=0.05)
        cai = eout(lin(t, 2.0, 0.5)); som(t, 2.05, "ep09_papel", -14)
        if t > 1.9:
            Mp = mat_obj(cx + aw * ea * 0.25, cy + 10 - (1 - cai) * 120, ep * (1 + 0.15 * (1 - cai)), 4 - 6 * (1 - cai), pw, ph)
            pr = ease(lin(t, 2.9, 1.5))
            por(tela, polaroid(pr), C @ Mp, alfa=min(1, cai * 3), sombra=1, z=0.25 * (1 - cai) + 0.04)
            if 2.6 < t < 4.8:      # a caneta passa desenhando
                som(t, 2.9, "ep08_pincel", -14)
                px = cx + aw * ea * 0.25 - pw * ep * 0.32 + pw * ep * 0.62 * pr
                py = cy - ph * ep * 0.12 + 30 * math.sin(pr * math.pi)
                Mc = mat_obj(px + 330, py - 260, 0.55, -38, can.shape[1], can.shape[0])
                por(tela, can, C @ Mc, alfa=min(lin(t, 2.6, 0.3), 1 - lin(t, 4.5, 0.3)), sombra=1, z=0.2)
        desce = lin(t, 4.6, 0.45); sobe = lin(t, 5.3, 0.5)
        if 4.3 < t < 6.0:
            som(t, 5.0, "ep08_carimbo", -5)
            alvo = Ma @ np.array([aw * 0.25, ah * 0.32, 1], np.float32)
            y = alvo[1] - 600 + 600 * ease(desce) - 700 * ease(sobe)
            por(tela, car, C @ mat_obj(alvo[0], y, 0.62, 0, car.shape[1], car.shape[0]), sombra=1, z=0.5 * (1 - ease(desce)) + 0.06)
        p1 = lin(t, 6.0, 1.0); p2 = lin(t, 6.9, 0.9)
        if t > 6.0:
            som(t, 6.0, "tecla", -14); som(t, 6.4, "tecla", -14); som(t, 6.8, "tecla", -15); som(t, 7.3, "tecla", -14)
            som(t, 6.0, "ep09_sn_gongo_cinema", -14)
            tela *= 1 - 0.6 * lin(t, 5.9, 0.6)
            por(tela, titulo(p1, p2), mat_obj(960, 860, 1.0, 0, 1800, 420))
        return tela, (960, 520, z, 0)
    renderizar(saida, DUR, quadro, som)


# ------------------------------------------------------------------ PISTA
def pista(saida, num, frase):
    DUR = 6.8
    mesa, Mm = fundo("ID41_mesa_2.png")
    base = Image.open(CAM / "ID44_prancheta_1.png").convert("RGBA"); bw, bh = base.size
    stamp = carimbo_img([f"PISTA {num}"], int(bw * 0.62), int(bh * 0.13))
    larg = bw * 0.80
    for tam in (96, 86, 78, 70, 62):
        f = ImageFont.truetype(ELITE, tam); pal, lt, at = frase.split(), [], ""
        for p in pal:
            if at and f.getlength(at + " " + p) > larg: lt.append(at); at = p
            else: at = (at + " " + p).strip()
        lt.append(at)
        if len(lt) <= 4: break
    y0 = 0.40 + (0.42 - len(lt) * tam * 1.25 / bh) / 2
    ls = [(l, ELITE, tam, TINTA, (1 - ImageFont.truetype(ELITE, tam).getlength(l) / bw) / 2, y0 + k * tam * 1.25 / bh) for k, l in enumerate(lt)]
    cache = {}; som = Sons(); esc = 900 / bh
    can = carregar("ID51_caneta_2.png")

    def papel(ps, pt, pc):
        k = (round(ps, 2), round(pt, 2), round(pc, 2))
        if k not in cache:
            im = estampar(base, stamp, bw * 0.5, bh * 0.25, -3, ps)
            im = datilo(im, ls, pt)
            if pc > 0:
                d = ImageDraw.Draw(im); x, y = bw * 0.80, bh * 0.86
                d.ellipse((x - 26, y - 22, x - 14, y - 10), fill=CANETA + (230,)); d.ellipse((x + 14, y - 22, x + 26, y - 10), fill=CANETA + (230,))
                caneta_traco(d, sorriso_caneta(x, y - 4, 52), pc, 6)
            cache[k] = de_pil(im)
        return cache[k]

    def quadro(t):
        z = 1.02 + 0.035 * ease(lin(t, 0, DUR)); C = mat_cam(960, 540, z, -0.4 + 0.4 * ease(lin(t, 0, 2.5)))
        tela = np.zeros((H, W, 3), np.float32); por(tela, mesa, C @ Mm)
        u = eout(lin(t, 0.0, 0.8)); som(t, 0.05, "ep09_papel", -10)
        ps = 1.0 if t > 1.05 else 0.0
        som(t, 1.0, "ep08_carimbo", -8)
        pt = lin(t, 1.5, 2.6)
        for q in range(9):
            som(t, 1.5 + q * 0.29, "tecla", -16 - (q % 3))
        pc = ease(lin(t, 4.6, 0.8)); som(t, 4.6, "ep08_pincel", -18)
        Mb = mat_obj(960, 545 + (1 - u) * 900, esc, -1.2, bw, bh)
        por(tela, papel(ps, pt, pc), C @ Mb, sombra=1, z=0.25 * (1 - u) + 0.05)
        if 4.3 < t < 5.8:
            pnt = Mb @ np.array([bw * 0.80, bh * 0.86, 1], np.float32)
            por(tela, can, C @ mat_obj(pnt[0] + 300, pnt[1] - 240, 0.5, -40, can.shape[1], can.shape[0]),
                alfa=min(lin(t, 4.3, 0.3), 1 - lin(t, 5.5, 0.3)), sombra=1, z=0.2)
        return tela, (960, 540, z, 0)
    renderizar(saida, DUR, quadro, som)


# ------------------------------------------------------------------ TEORIA (frasco)
def teoria(saida, num, nome):
    DUR = 5.8
    mesa, Mm = fundo("ID41_mesa_1.png")
    fr = Image.open(CAM / "ID43_frasco_1.png").convert("RGBA"); fw, fh = fr.size
    sub = f"SUSPEITO {ROMANOS[num - 1]}"
    pal = nome.split(); lt = []
    for w_ in pal:   # uma palavra por linha, juntando artigos
        if lt and (len(lt[-1]) <= 2 or w_.lower() == "ri"): lt[-1] += " " + w_
        else: lt.append(w_)
    tam = min(cabe(l, ELITE, 150, fw * 0.86) for l in lt)
    ts = cabe(sub, ELITE, 64, fw * 0.84)
    ls = [(sub, ELITE, ts, VERM, (1 - ImageFont.truetype(ELITE, ts).getlength(sub) / fw) / 2, 0.38)]
    yy = 0.38 + ts * 1.6 / fh + max(0, (0.80 - 0.38 - ts * 1.6 / fh - len(lt) * tam * 1.15 / fh) / 2)
    for l in lt:
        ls.append((l, ELITE, tam, TINTA, (1 - ImageFont.truetype(ELITE, tam).getlength(l) / fw) / 2, yy)); yy += tam * 1.15 / fh
    cache = {}; som = Sons(); esc = 1000 / fh
    pol = carregar("ID45_polaroid_2.png")

    def frasco(p):
        k = round(p, 2)
        if k not in cache: cache[k] = de_pil(datilo(fr, ls, p))
        return cache[k]

    def quadro(t):
        z = 1.03 + 0.04 * ease(lin(t, 0, DUR)); C = mat_cam(960, 540, z, 0.4 - 0.4 * ease(lin(t, 0, 2)))
        tela = np.zeros((H, W, 3), np.float32); por(tela, mesa, C @ Mm)
        por(tela, pol, C @ mat_obj(1480, 560, 0.55, 7, pol.shape[1], pol.shape[0]), sombra=1, z=0.03, alfa=0.9)
        u = eout(lin(t, 0.0, 0.9)); som(t, 0.05, "whoosh", -20); som(t, 0.85, "impacto", -22)
        p = lin(t, 1.2, 2.4)
        for q in range(8): som(t, 1.2 + q * 0.3, "tecla", -16 - (q % 3))
        por(tela, frasco(p), C @ mat_obj(820 - (1 - u) * 1200, 540, esc, -2 + (1 - u) * 12, fw, fh), sombra=1, z=0.12)
        return tela, (960, 540, z, 0)
    renderizar(saida, DUR, quadro, som)


# ------------------------------------------------------------------ CHECKLIST (ficha de avaliação)
LINHAS_Y = [0.29, 0.38, 0.47, 0.565, 0.655, 0.75, 0.84]


def checklist(saida, nome, marcas, apresentacao=False):
    itens = EP["itens"]; n = len(itens)
    tempos = [2.4 + 0.75 * k for k in range(n)]
    t_tot = tempos[-1] + 0.9; t_desc = t_tot + 1.0
    DUR = (t_tot + 1.2) if apresentacao else (t_desc + 2.2)
    if apresentacao: marcas = [1 if m else None for m in marcas]
    mesa, Mm = fundo("ID41_mesa_2.png")
    base = Image.open(CAM / "ID46_checklist_1.png").convert("RGBA"); bw, bh = base.size
    tt = cabe(nome, ELITE, 92, bw * 0.84)
    titulo = [(nome, ELITE, tt, TINTA, (1 - ImageFont.truetype(ELITE, tt).getlength(nome) / bw) / 2, 0.10)]
    tl = min(cabe(it, ELITE, 60, bw * 0.74) for it in itens)
    linhas = [(it, ELITE, tl, TINTA, 0.17, y - tl * 0.9 / bh) for it, y in zip(itens, LINHAS_Y)]
    alta = carimbo_img(["ALTA"], int(bw * 0.7), int(bh * 0.17)); tot_st = None
    cache = {}; som = Sons(); esc = 920 / bh
    can = carregar("ID51_caneta_1.png")

    def ficha(t):
        p_tit = lin(t, 0.8, 0.9)
        ps = [lin(t, tempos[k] - 0.6, 0.45) for k in range(n)]
        pm = [ease(lin(t, tempos[k], 0.35)) for k in range(n)]
        p_tot = 1.0 if (not apresentacao and t > t_tot) else 0.0
        p_desc = 1.0 if (not apresentacao and t > t_desc) else 0.0
        chave = (round(p_tit, 2), tuple(round(x, 2) for x in ps), tuple(round(x, 2) for x in pm), p_tot, p_desc)
        if chave not in cache:
            im = datilo(base, titulo, p_tit)
            for k in range(n): im = datilo(im, [linhas[k]], ps[k])
            d = ImageDraw.Draw(im)
            for k, m in enumerate(marcas):
                if m is None: continue
                x, y = bw * 0.085, bh * LINHAS_Y[k] - bh * 0.012
                caneta_traco(d, visto(x, y, bw * 0.06) if m else rasura(x, y + 4, bw * 0.05), pm[k], 9 if m else 6)
            if p_tot:
                txt = f"{sum(1 for m in marcas if m)} DE {n}"
                im = estampar(im, carimbo_img([txt], int(bw * 0.42), int(bh * 0.09)), bw * 0.72, bh * 0.94, -4, 1)
            if p_desc:
                im = estampar(im, alta, bw * 0.5, bh * 0.52, -16, 1)
            cache[chave] = de_pil(im)
        return cache[chave]

    def quadro(t):
        z = 1.0 + 0.04 * ease(lin(t, 0, DUR)); C = mat_cam(960, 540, z, 0)
        tela = np.zeros((H, W, 3), np.float32); por(tela, mesa, C @ Mm)
        u = eout(lin(t, 0.1, 0.7)); som(t, 0.15, "ep09_papel", -12)
        for k in range(n):
            som(t, tempos[k] - 0.6, "tecla", -17); som(t, tempos[k], "ep08_pincel", -22)
        if not apresentacao:
            som(t, t_tot, "ep08_carimbo", -12); som(t, t_desc, "ep08_carimbo", -4)
        Mt = mat_obj(960, 545 + (1 - u) * 800, esc, -1.0, bw, bh)
        por(tela, ficha(t), C @ Mt, sombra=1, z=0.25 * (1 - u) + 0.05)
        k = sum(1 for x in range(n) if t > tempos[x] - 0.3) - 1
        if 0 <= k < n and t < tempos[-1] + 0.6 and marcas[k] is not None:   # a caneta acompanha a marca
            pnt = Mt @ np.array([bw * 0.085, bh * LINHAS_Y[k], 1], np.float32)
            por(tela, can, C @ mat_obj(pnt[0] + 330, pnt[1] - 250, 0.5, -38, can.shape[1], can.shape[0]),
                alfa=min(lin(t, tempos[0] - 0.3, 0.3), 1 - lin(t, tempos[-1] + 0.3, 0.3)), sombra=1, z=0.2)
        return tela, (960, 540, z, 0)
    renderizar(saida, DUR, quadro, som)


# ------------------------------------------------------------------ PLACAR (negatoscópio)
PAINEIS = [(111, 451), (484, 825), (857, 1195), (1226, 1564)]   # x no ID42 (1672×941); y ~ 250–700


def placar(saida, nomes, marcas, descartados=()):
    DUR = 7.0
    neg = carregar("ID42_negatoscopio_1.png"); nh, nw = neg.shape[:2]; en = W / nw * 1.02
    Mn = mat_obj(960, 540, en, 0, nw, nh)
    pols = [Image.open(CAM / f"ID45_polaroid_{1 + k % 2}.png").convert("RGBA") for k in range(4)]
    ja = set(descartados[:-1]); agora = descartados[-1] if descartados else None
    T_DESC = 4.4
    pts = [sum(1 for m in mk if m) for mk in marcas]
    alta = carimbo_img(["ALTA"], 520, 170)
    cache = {}; som = Sons()

    def pol(k, nome, st):
        c = (k, st)
        if c not in cache:
            im = pols[k].copy(); pw, ph = im.size
            nm = nome.split(" ", 1)[1] if nome.split(" ", 1)[0] in ("O", "A") else nome
            tn = cabe(nm, ELITE, 120, pw * 0.86)
            im = datilo(im, [(nm, ELITE, tn, TINTA, (1 - ImageFont.truetype(ELITE, tn).getlength(nm) / pw) / 2, 0.84)], 1)
            if st: im = estampar(im, alta, pw * 0.5, ph * 0.42, -18, 1)
            cache[c] = de_pil(im)
        return cache[c]

    def quadro(t):
        z = 1.0 + 0.03 * ease(lin(t, 0, DUR)); C = mat_cam(960, 540, z, 0)
        tela = np.zeros((H, W, 3), np.float32); por(tela, neg, C @ Mn)
        som(t, 0.0, "ep09_fluorescente_tenso", -16)
        for k in range(4):
            x0, x1 = PAINEIS[k]
            a = (Mn @ np.array([x0, 230, 1], np.float32))[:2]; b = (Mn @ np.array([x1, 720, 1], np.float32))[:2]
            forca = pts[k] / 7
            if k in ja: forca = 0
            elif k == agora: forca *= 1 - ease(lin(t, T_DESC, 0.5))
            acende = ease(lin(t, 1.0 + 0.25 * k, 0.6)) * forca
            pisca = 1 - (0.5 if (k == agora and T_DESC - 0.6 < t < T_DESC and int(t * 18) % 2) else 0)
            som(t, 1.0 + 0.25 * k, "ep11_lanterna_clique", -14)
            if acende > 0:   # a luz atrás do painel (branco-frio), com halo
                m = np.zeros((H, W), np.float32); cv2.rectangle(m, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), 1.0, -1)
                m = cv2.GaussianBlur(m, (0, 0), 18) * acende * pisca
                tela[:] = tela * (1 - 0.85 * m[..., None]) + np.array([0.96, 0.98, 0.93], np.float32) * 0.85 * m[..., None]
            entra = eout(lin(t, 0.2 + 0.18 * k, 0.5)); som(t, 0.2 + 0.18 * k, "ep09_papel", -20)
            st = (k in ja) or (k == agora and t > T_DESC + 0.3)
            img = pol(k, nomes[k], st); ph, pw = img.shape[:2]; ep_ = (b[1] - a[1]) * 0.92 / ph
            treme = math.sin(t * 60) * 3 * (lin(t, T_DESC - 0.4, 0.4) if k == agora and t < T_DESC + 0.3 else 0)
            Mp = mat_obj((a[0] + b[0]) / 2 + treme, (a[1] + b[1]) / 2 + 10 - (1 - entra) * 700, ep_, (-2, 1.5, -1, 2)[k], pw, ph)
            por(tela, img, C @ Mp, sombra=0.6, z=0.03)
            if k == agora: som(t, T_DESC + 0.3, "ep08_carimbo", -6)
        return tela, (960, 540, z, 0)
    renderizar(saida, DUR, quadro, som)


# ------------------------------------------------------------------ VEREDITO
def veredito(saida, frase="Parasita."):
    DUR = 9.0
    fic, Mf = fundo("ID52_sorriso_ficha_1.png", 2050)
    car = carregar("ID47_carimbo_2.png")
    st = carimbo_img(["DIAGNÓSTICO"], 760, 170)
    tira = Image.new("RGBA", (1500, 200), (236, 230, 214, 245)); tc = {}
    som = Sons()

    def tira_t(p):
        k = round(p, 2)
        if k not in tc:
            tt = cabe(frase, ELITE, 120, 1500 * 0.9)
            tc[k] = de_pil(datilo(tira, [(frase, ELITE, tt, TINTA, (1 - ImageFont.truetype(ELITE, tt).getlength(frase) / 1500) / 2, 0.14)], p))
        return tc[k]
    st_np = de_pil(st)

    def quadro(t):
        z = 1.0 + 0.05 * ease(lin(t, 0, DUR)); C = mat_cam(960, 520, z, 0)
        tela = np.zeros((H, W, 3), np.float32); por(tela, fic, C @ Mf)
        som(t, 0.0, "ep09_fluorescente_tenso", -14)
        alvo = (1290, 300)
        desce = lin(t, 1.6, 0.5); sobe = lin(t, 2.4, 0.6)
        if 1.2 < t < 3.2:
            som(t, 2.1, "ep08_carimbo", -3); som(t, 2.12, "ep11_impacto_grave", -8)
            y = alvo[1] - 650 + 650 * ease(desce) - 750 * ease(sobe)
            por(tela, car, C @ mat_obj(alvo[0], y, 0.62, 0, car.shape[1], car.shape[0]), sombra=1, z=0.5 * (1 - ease(desce)) + 0.06)
        if t > 2.1:
            por(tela, st_np, C @ mat_obj(alvo[0], alvo[1], 0.75, 8, 760, 170), alfa=1)
            if t < 2.22: tela *= 1.2
        v = eout(lin(t, 3.6, 0.7)); som(t, 3.6, "ep09_papel", -12)
        p = lin(t, 4.3, 1.4)
        for q in range(5): som(t, 4.3 + q * 0.28, "tecla", -14)
        if t > 3.5:
            por(tela, tira_t(p), C @ mat_obj(960, 930 + (1 - v) * 400, 0.9, -1, 1500, 200), sombra=1, z=0.08)
        return tela, (960, 520, z, 0)
    renderizar(saida, DUR, quadro, som)


# ------------------------------------------------------------------ SPOILER
def spoiler(saida, pular):
    DUR = 6.0
    mesa, Mm = fundo("ID41_mesa_2.png")
    fx = carregar("ID49_faixa_1.png"); fx2 = carregar("ID49_faixa_2.png")
    papel = Image.new("RGBA", (1300, 560), (232, 226, 210, 250)); cache = {}; som = Sons()

    def folha(p1, p2):
        k = (round(p1, 2), round(p2, 2))
        if k not in cache:
            t1 = cabe("SPOILER", ELITE, 230, 1300 * 0.86); t2_ = f"pule para {pular}"; t2 = cabe(t2_, ELITE, 96, 1300 * 0.8)
            im = datilo(papel, [("SPOILER", ELITE, t1, VERM, (1 - ImageFont.truetype(ELITE, t1).getlength("SPOILER") / 1300) / 2, 0.12)], p1)
            im = datilo(im, [(t2_, ELITE, t2, TINTA, (1 - ImageFont.truetype(ELITE, t2).getlength(t2_) / 1300) / 2, 0.68)], p2)
            cache[k] = de_pil(im)
        return cache[k]

    def quadro(t):
        z = 1.0 + 0.04 * ease(lin(t, 0, DUR)); C = mat_cam(960, 540, z, 0)
        tela = np.zeros((H, W, 3), np.float32); por(tela, mesa, C @ Mm)
        u = eout(lin(t, 0.0, 0.6)); som(t, 0.05, "ep09_papel", -12)
        p1 = lin(t, 0.7, 0.8); p2 = lin(t, 1.6, 1.0)
        for q in range(7): som(t, 0.7 + q * 0.28, "tecla", -15)
        por(tela, folha(p1, p2), C @ mat_obj(960, 420 + (1 - u) * 700, 1.0, -1.5, 1300, 560), sombra=1, z=0.05)
        for k, (img, ang, t0) in enumerate(((fx, 11, 3.0), (fx2, -11, 3.35))):
            e = eout(lin(t, t0, 0.45)); som(t, t0, "whoosh", -14); som(t, t0 + 0.4, "impacto", -12)
            if e > 0:
                lado = -1 if k == 0 else 1
                Mx = mat_obj(960 + lado * (1 - e) * 2200, 800, 1.35, ang, img.shape[1], img.shape[0])
                por(tela, img, C @ Mx, sombra=1, z=0.15 * (1 - e) + 0.04)
        return tela, (960, 540, z, 0)
    renderizar(saida, DUR, quadro, som)


# ------------------------------------------------------------------ PROVA (pulseira)
def prova(saida, nome):
    DUR = 5.0
    mesa, Mm = fundo("ID41_mesa_1.png")
    pu = Image.open(CAM / "ID48_pulseira_1.png").convert("RGBA"); pw, ph = pu.size
    tam = cabe(nome, ELITE, 96, pw * 0.64)
    ls = [(nome, ELITE, tam, TINTA, (1 - ImageFont.truetype(ELITE, tam).getlength(nome) / pw) / 2, 0.815)]
    sub = [("PROVA DE FORA", ELITE, 36, VERM, (1 - ImageFont.truetype(ELITE, 36).getlength("PROVA DE FORA") / pw) / 2, 0.762)]
    cache = {}; som = Sons(); esc = 1100 / pw

    def pul(p):
        k = round(p, 2)
        if k not in cache: cache[k] = de_pil(datilo(datilo(pu, sub, min(1, p * 3)), ls, max(0, p * 1.5 - 0.5)))
        return cache[k]

    def quadro(t):
        z = 1.02 + 0.04 * ease(lin(t, 0, DUR)); C = mat_cam(960, 560, z, 0.3 * math.sin(t * 0.5))
        tela = np.zeros((H, W, 3), np.float32); por(tela, mesa, C @ Mm)
        u = eout(lin(t, 0.0, 0.8)); som(t, 0.05, "ep09_papel", -12)
        p = lin(t, 1.0, 2.2)
        for q in range(7): som(t, 1.0 + q * 0.3, "tecla", -15)
        por(tela, pul(p), C @ mat_obj(960, 520 + (1 - u) * 800, esc, -2, pw, ph), sombra=1, z=0.2 * (1 - u) + 0.05)
        return tela, (960, 540, z, 0)
    renderizar(saida, DUR, quadro, som)


if __name__ == "__main__":
    peca, saida = sys.argv[1], sys.argv[2]
    resto = [a for a in sys.argv[3:] if not a.startswith("previa=")]
    for a in sys.argv[3:]:
        if a.startswith("previa="): Fz.PREVIA = a.split("=")[1].split(",")
    nn = int(resto[0]) if resto and resto[0].isdigit() else 1
    if peca == "pista": pista(saida, nn, EP["pistas"][nn - 1])
    elif peca in ("checklist", "suspeito"):
        nome, m = EP["suspeitos"][nn - 1]; checklist(saida, nome, [bool(x) for x in m], apresentacao=(peca == "suspeito"))
    elif peca == "teoria": teoria(saida, nn, EP["suspeitos"][nn - 1][0])
    elif peca == "placar":
        desc = tuple(int(x) for x in resto[0].split(",")) if resto else ()
        placar(saida, [n_ for n_, _ in EP["suspeitos"]], [m for _, m in EP["suspeitos"]], desc)
    elif peca == "veredito": veredito(saida)
    elif peca == "spoiler": spoiler(saida, resto[0] if resto else "11:00")
    elif peca == "prova": prova(saida, EP["provas"][nn - 1])
    elif peca == "abertura": abertura(saida)
