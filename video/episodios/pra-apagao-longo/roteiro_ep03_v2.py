# ================================================================== O ROTEIRO v2 (ROTEIRO_EP03_v2.md)
# (este trecho é colado no montar_ep03_v2.py pelo próprio montador; não roda sozinho)
V2D = Path("/home/user/jogo/previas/custodia_ep03/v2"); GPT = V2D / "chatgpt"; REAL = E / "real"
G = lambda n: str(next(GPT.glob(n + "*.jpg")))                   # imagens do ChatGPT (sem tratamento: já vêm certas)
V = lambda n: str(V2D / f"{n}.jpg")                                # imagens v2 do vidIQ
FL = lambda n: next(str(x.name) for x in IM.glob(f"F{n:02d}_*"))
CORTES = {l.split()[0]: (REAL / l.split()[1], float(l.split()[2]), float(l.split()[3])) for l in open(REAL / "cortes.txt") if l.strip()}
def REAL_(r, t0, t1, off=0.0, vel=1.0, z=1.0):
    arq, ss, _d = CORTES[r]; return filme_seg(t0, t1, arq, ss + off, vel=vel, z=z)


def T_(x): global T; T = x; return x
def bloco_voz(t, papel_, ns, trat, imagens, gap=1.1, quem=None, g=-3):
    for i, n in enumerate(ns):
        d = len(fala(papel_, n)) / SR; t0 = t; t1 = t + d + gap
        if imagens and imagens[i]: imagens[i](t0, t1)
        voz(t, papel_, n, trat, g=g, quem=quem); t = t1
    return t
def IMG(nome, **k): return lambda a, b: img_seg(a, b, nome, **k)
def FRIO(nome, z=(1.0, 1.1), c=(0.5, 0.5), s=0.7, br=1.0): return lambda a, b: vis(a, b, lambda tt, u: enq(frio(nome, s, br), c[0], c[1], z[0] + (z[1] - z[0]) * u))
FITA, FLAG, OSC, FALHAS, CORTES_VOZ = [], [], [], [], []
LOOPS, NEG, ROLL = [], [], []


def falta(t, quem, txt, d=None, chiado=True):
    """fala NOVA da v2 que ainda não foi gravada: entra só a legenda (a voz entra na cota de amanhã)"""
    d = d or max(2.6, len(txt) / 13.5); partes = textwrap.wrap(txt, 62)
    blocos = [" ".join(partes[i:i + 2]) for i in range(0, len(partes), 2)]; tot = sum(len(b) for b in blocos); u = t
    for b in blocos:
        du = d * len(b) / tot; LEG.append((u, u + du + 0.2, b, quem)); u += du
    if chiado: aud(t, "chiado", d + 0.4, -27)
    return t + d


def gravador(t, rot, d): aud(t, "gravador"); FITA.append((t, t + d, rot))
def fita(t, n):
    card(t + 0.2, t + 2.4, [f"NOITE {n}"], tam=46, y=150, fundo=False, ult=BR, peso="Bold", vel=24, erro=False)
    gravador(t, f"CASSETE · NOITE {n}", 0); return t + 0.6
def fecha_fita(t0, t): FITA[-1] = (t0, t, FITA[-1][2])


# ---------------- a térmica do homem do grito: ele esfria, ela ganha contorno (o que eles comem, mostrado)
_tf = {}
def termo_feed_seg(t0, t1, k0=0.3, k1=0.8):
    """térmica feita da própria foto (F04v2): o calor sai da cor real (pele/camisa quentes, parede/cadeira frias).
    O homem do grito esfria (38,9 → 34,1); a Célia é fria por dentro e fica um pouco mais morna no fim."""
    if "base" not in _tf:
        im = foto(V("F04v2")); g = cv2.GaussianBlur(im.mean(2) / 255, (0, 0), 1.5).astype(np.float32)
        r_, gg_, b_ = im[..., 0], im[..., 1], im[..., 2]
        calor = np.clip((r_ - 0.5 * gg_ - 0.5 * b_ + 10) / 90, 0, 1).astype(np.float32)        # pele e laranja = quente
        calor = cv2.GaussianBlur(calor, (0, 0), 3)
        yy_, xx_ = np.mgrid[0:H, 0:W].astype(np.float32)
        def reg(x0, x1, y0, y1, s):
            m = ((xx_ > x0 * W) & (xx_ < x1 * W) & (yy_ > y0 * H) & (yy_ < y1 * H)).astype(np.float32); return cv2.GaussianBlur(m, (0, 0), s)
        _tf.update(g=g, calor=calor, homem=reg(.19, .5, .22, 1.0, 25), celia=reg(.08, .27, .2, .66, 6) * cv2.GaussianBlur(np.clip((g - 0.38) / 0.25, 0, 1), (0, 0), 4))
    def fn(t, u):
        e = np.clip((u - k0) / (k1 - k0), 0, 1); e = e * e * (3 - 2 * e)
        hm, cm = _tf["homem"], _tf["celia"]
        h = 0.2 + 0.18 * _tf["g"] + _tf["calor"] * (0.42 * (1 - hm) + hm * (0.78 - 0.55 * e)) + hm * _tf["g"] * 0.12 * (1 - e)
        h = h * (1 - cm * (0.65 - 0.2 * e))                                         # ela: fria por dentro, esquenta um pouco
        h = np.clip(h + 0.012 * np.sin(t * 9), 0, 1)
        r = cv2.applyColorMap((h * 255).astype(np.uint8), cv2.COLORMAP_INFERNO)[..., ::-1].astype(np.float32)
        r = enq(r, 0.3, 0.5, 1.0 + 0.25 * u)
        im = Image.fromarray(np.clip(r, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        d.text((60, 110), "TERM · CAM 03 · GUICHÊ 12", font=F("Bold", 34), fill=(235, 235, 235)); d.text((W - 380, 110), "■ 15° ■■■ 37°", font=F("Bold", 30), fill=(235, 235, 235))
        tc = 38.9 - 4.8 * e; d.text((int(0.42 * W), int(0.2 * H)), f"{tc:4.1f} °C".replace(".", ","), font=F("Bold", 54), fill=(255, 255, 255))
        return np.asarray(im).astype(np.float32)
    vis(t0, t1, fn)


def carimbo_exec(t0, t1, txt="EXECUTADO", cx=W * 0.56, cy=H * 0.52, ang=12):
    aud(t0, "carimbo")
    def fn(d, t, u):
        s = 1.6 - 0.6 * min(1, (t - t0) / 0.12); f = MAQ(int(150 * s))
        L = Image.new("RGBA", (int(1100 * s), int(260 * s)), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.rectangle((8, 8, L.size[0] - 8, L.size[1] - 8), outline=(185, 25, 25, 220), width=int(12 * s))
        tw = dl.textlength(txt, font=f); dl.text(((L.size[0] - tw) / 2, L.size[1] * 0.18), txt, font=f, fill=(185, 25, 25, 225))
        L = L.rotate(ang, expand=True, resample=Image.BICUBIC); d._image.alpha_composite(L, (int(cx - L.size[0] / 2), int(cy - L.size[1] / 2)))
    ov(t0, t1, fn)


def derrete(t, papel_, n, trat, cauda=1.5, g=-2, quem=None):
    """a voz derrete no fim ("encaminhado"): satura, picota e repete de trás pra frente por baixo. O tom não muda."""
    v = trat(fala(papel_, n)); m = int(cauda * SR); a, b = v[:-m], v[-m:].copy()
    x = np.arange(m) / SR
    b = np.round(np.tanh(norm(b) * 5) * 6) / 6                                  # saturação + bitcrush
    b = b * (0.35 + 0.65 * (np.sin(2 * np.pi * 17 * x) > -0.2))                 # picote de fita
    aud(t, "voz", a, g, False); aud(t + len(a) / SR, "voz", norm(b).astype(np.float32), g - 1, False)
    rev = b[::-1].astype(np.float32)
    for j in range(4): aud(t + len(a) / SR + 0.4 + j * (cauda * 0.8), "voz", norm(filtro(rev, 250, 3000)) * (0.8 - 0.15 * j), g - 9, False)
    txt = FALAS[papel_][n - 1]; LEG.append((t, t + len(v) / SR + 0.3, txt, quem))
    FALHAS.append((t + len(a) / SR, t + len(v) / SR + 0.8))
    return t + len(v) / SR + 4 * cauda * 0.8


def gagueja(t, papel_, n, trat, corte=0.62, vezes=5, g=-2, quem=None):
    """a fita trava: o começo da fala repete (Bom di— Bom di—) e depois segue normal"""
    v = trat(fala(papel_, n)); m = int(corte * SR); pedaco = v[:m] * np.interp(np.arange(m), [0, m - 300, m], [1, 1, 0]).astype(np.float32)
    for j in range(vezes): aud(t + j * corte * 1.04, "voz", pedaco, g, False); aud(t + j * corte * 1.04, "corte") if j else None
    t2 = t + vezes * corte * 1.04 + 0.3
    LEG.append((t, t2, "Bom di— Bom di— Bom di—", quem))
    aud(t2, "voz", v, g, False)
    txt = FALAS[papel_][n - 1]; LEG.append((t2, t2 + len(v) / SR + 0.3, txt, quem))
    return t, t2, t2 + len(v) / SR


MARCAS = [(0.0, "Gancho")]
# ---------------- 0:00 GANCHO: a última fita, antes de tudo
t = 0.4; preto(0, t + 2.2); gravador(t, "CASSETE · ÚLTIMA FITA", 0); aud(t + 0.3, "respiro", -20)
t0f = t
t = falta(t + 1.2, "JOEL", "Ela tá no vidro. Ela tá no vidro da guarita. Eu não peguei senha. Eu juro que eu não peguei senha.", d=6.0)
img_seg(t0f + 2.2, t, V("Vidro"), z=(1.0, 1.12), c0=(0.45, 0.4), brilho=0.55)
img_seg(t, t + 7.4, G("C1"), z=(1.0, 1.35), c0=(0.5, 0.45), c1=(0.66, 0.36), brilho=0.9)
painel(t + 0.4, t + 7.4, "047", "12"); voz(t + 1.2, "painel", 1, t_teto, g=-8, quem="PAINEL")
falta(t + 4.4, "JOEL", "...não é a minha. Não é a minha.", d=2.8); t += 7.4
aud(t, "ar", 6.0)
img_seg(t, t + 4.6, G("C3"), z=(1.25, 1.6), c0=(0.72, 0.3), c1=(0.75, 0.22), brilho=0.85)
voz(t + 0.9, "celia", 2, t_perto, g=-1, quem="?"); t += 4.6
fecha_fita(t0f, t)
aud(t, "stinger"); preto(t, t + 0.5); t += 0.5
aud(t, "boom", -4); preto(t, t + 7.0)
def titulo(d, tt, u):
    centro(d, "ARQUIVOS DA CUSTÓDIA", F("ExtraBold", 104), 360, BR)
    if u > 0.12: centro(d, "#3 · PRA-047 · OS DE SANGUE FRIO", F("Bold", 56), 510, VERM)
    if u > 0.35: centro(d, "ÁREA -3 · ARQUIVO MORTO", F("Medium", 34), 630, CINZA, False)
ov(t, t + 7.0, titulo); t += 7.2

# ---------------- 0:40 O VÍDEO DE TREINAMENTO (Prelinger de verdade + o locutor deles)
MARCAS.append((t, "O vídeo de treinamento"))
JING0 = t; SYN0 = t; aud(t, "corte")
integ_seg(t, t + 5.0, cartela_integ(["PADRÃO DE ATENDIMENTO", "Nº 47", "FORMAÇÃO DE BALCÃO"], sub="USO INTERNO · CASTA 4")); t += 5.0
# defeito 1: o sorriso trava e a voz gagueja junto
REAL_("R04", t, t + 9.5)
a_, t2_, fim_ = gagueja(t + 0.3, "narrador", 1, t_vhs, quem="LOCUTOR")
LOOPS.append((t + 0.3, t2_, t + 0.3, 0.62 * 1.04)); FALHAS.append((t + 0.3, t + 0.45))
REAL_("R04", t + 9.5, fim_ + 0.8, off=1.5); REAL_("R03", fim_ + 0.8 - 0.01, fim_ + 0.8)          # (o filme segue como se nada)
t = fim_ + 0.8
t = falta(t, "LOCUTOR", "Se esta fita está tocando, você está esperando. Não se preocupe. Esperar é o que você faz melhor.", d=6.0)
REAL_("R01", t - 6.0, t)
# o que eles comem, dito com todas as letras
a6 = t
t = bloco_voz(t, "narrador", [6], t_vhs, [lambda a, b: REAL_("R09", a, b)], gap=0.6, g=-2, quem="LOCUTOR")
FLAG.append((a6 + 2.1, 12, G("V4")))  # (centro puxado pra direita no quadro(): a criatura aparece)                                                 # defeito 2: o quadro que não era pra aparecer
t = bloco_voz(t, "narrador", [5], t_vhs, [lambda a, b: dois(a, b, lambda x, y: REAL_("R03", x, y, off=2), IMG(G("C4"), z=(1.0, 1.15)), 0.55)], gap=0.6, g=-2, quem="LOCUTOR")
t = falta(t, "LOCUTOR", "O calor de que você precisa está do outro lado do balcão. A raiva é o calor mais fácil de colher.", d=6.2)
REAL_("R19", t - 6.2, t)
t = falta(t, "LOCUTOR", "Faça ele esperar. Ele esquenta. Então respire.", d=3.6)
REAL_("R01", t - 3.6, t, off=3)
t = bloco_voz(t, "narrador", [8], t_vhs, [lambda a, b: REAL_("R02", a, b)], gap=0.4, g=-2, quem="LOCUTOR")
aud(t - 0.4, "respiro", -9)
t = bloco_voz(t, "narrador", [11], t_vhs, [lambda a, b: dois(a, b, lambda x, y: REAL_("R08", x, y), lambda x, y: REAL_("R17", x, y), 0.5)], gap=0.8, g=-2, quem="LOCUTOR")
aud(t, "jingle_some"); t = interr(t, "semsinal", 1.0)

# ---------------- AS FITAS DO JOEL (7 noites; cada regra do vídeo aplicada NELE)
MARCAS.append((t, "As fitas do Joel"))
AR0 = t
img_seg(t, t + 5.0, G("V1"), z=(1.0, 1.08), brilho=0.85)
card(t + 0.3, t + 4.8, ["SEU JOEL · VIGIA NOTURNO · 23 ANOS DE POSTO", "UMA FITA POR NOITE, DEPOIS DO APAGÃO."], tam=44, y=820, fundo=False, ult=BR); t += 5.2

# NOITE 1
MARCAS.append((t, "Noite 1"))
t0 = t; t = fita(t, 1)
t = bloco_voz(t, "joel_a", [1], t_cassete, [lambda a, b: dois(a, b, IMG(FL(24), z=(1.0, 1.1), brilho=0.7), IMG(V("F01v2"), z=(1.0, 1.12), brilho=0.8), 0.5)], gap=0.5, quem="JOEL")
t = falta(t, "JOEL", "O rendeiro da manhã não veio. Liguei na empresa. Mandaram aguardar.", d=4.6)
img_seg(t - 4.6, t, FL(2), z=(1.1, 1.2), brilho=0.7); fecha_fita(t0, t)
t = bloco_voz(t, "narrador", [13], t_vhs, [lambda a, b: REAL_("R03", a, b, off=1)], gap=0.5, g=-3, quem="LOCUTOR")

# NOITE 2: o homem do grito, e o que ela come dele
MARCAS.append((t, "Noite 2 · O guichê 12"))
t0 = t; t = fita(t, 2); a2 = t
t = bloco_voz(t, "joel_a", [2], t_cassete, [IMG(V("F04v2"), z=(1.0, 1.25), c0=(0.4, 0.45), c1=(0.25, 0.4), brilho=0.9)], gap=0.3, quem="JOEL")
cctv(a2, t, "CAM 03 · GUICHÊS 12-15", 15 * 3600 + 42 * 60 + 8); fecha_fita(t0, t)
img_seg(t, t + 4.2, V("F04v2"), z=(1.5, 1.6), c0=(0.27, 0.4), brilho=0.95); cctv(t, t + 4.2, "CAM 03 · GUICHÊ 12 · ÁUDIO", 15 * 3600 + 43 * 60 + 31)
FALHAS.append((t + 0.2, t + 0.5)); tc = voz(t + 0.3, "cidadao", 1, t_cctv, g=-2, quem="CÂMERA 03"); t += 4.2
termo_feed_seg(t, t + 9.0); aud(t, "corte"); aud(t + 2.4, "respiro", -5); aud(t + 5.6, "respiro", -9)
card(t + 6.0, t + 9.0, ["ELA NÃO TEM CALOR.", "ELA PEGA O DELE."], tam=52, y=800, fundo=False, ult=VERM, erro=False); t += 9.2
t0 = t; gravador(t, "CASSETE · NOITE 2", 0)
t = bloco_voz(t + 0.2, "joel_a", [3], t_cassete, [lambda a, b: REAL_("R02", a, b, off=1)], gap=0.3, quem="JOEL")
t = falta(t, "JOEL", "Ele saiu com a boca roxa. De frio. Num calor desse. Dormiu no banco do ponto de ônibus.", d=5.6)
REAL_("R01", t - 5.6, t, off=1)
t = falta(t, "JOEL", "Liguei de novo na empresa. Transferiram. Depois transferiram de novo.", d=4.4)
img_seg(t - 4.4, t, G("V2"), z=(1.0, 1.15), c0=(0.55, 0.5)); aud(t - 4.0, "espera", 3.6); fecha_fita(t0, t)
t = bloco_voz(t, "narrador", [17], t_vhs, [lambda a, b: REAL_("R05", a, b)], gap=0.5, g=-3, quem="LOCUTOR")

# NOITE 3: a Célia não vai embora (e não se mexe)
MARCAS.append((t, "Noite 3 · Dona Célia"))
t0 = t; t = fita(t, 3); a3 = t
t = bloco_voz(t, "joel_a", [4], t_cassete, [IMG(G("C1"), z=(1.0, 1.06), c0=(0.6, 0.45))], gap=0.4, quem="JOEL")
img_seg(t, t + 7.0, G("C1"), z=(1.25, 1.32), c0=(0.67, 0.37), brilho=0.9)
cctv(a3, t + 7.0, "CAM 03 · GUICHÊ 12", 2 * 3600 + 4 * 60 + 11, vel=1.0)
card(t + 1.0, t + 6.8, ["ELA FICOU ASSIM 41 MINUTOS.", "SEM PISCAR."], tam=50, y=810, fundo=False, erro=False); t += 7.0
t = falta(t, "JOEL", "Pediram um papel pra liberar o meu turno. Eu levei. Faltava outro.", d=4.4)
img_seg(t - 4.4, t, FL(9), z=(1.0, 1.1), brilho=0.8); fecha_fita(t0, t)
t = bloco_voz(t, "narrador", [14], t_vhs, [lambda a, b: REAL_("R16", a, b)], gap=0.5, g=-3, quem="LOCUTOR")

# NOITE 4: a luz roxa
MARCAS.append((t, "Noite 4 · A luz roxa"))
t0 = t; t = fita(t, 4)
t = bloco_voz(t, "joel_a", [5], t_cassete, [lambda a, b: dois(a, b, IMG(G("C1"), z=(1.3, 1.4), c0=(0.62, 0.7), brilho=0.55), lambda x, y: escama_seg(x, y), 0.4)], gap=0.3, quem="JOEL")
aud(t, "obturador"); escama_seg(t, t + 3.4, z=(1.25, 1.45), c0=(0.5, 0.65)); t += 3.4
t = falta(t, "JOEL", "Três dias que eu não vou em casa. O celular fica sem sinal. Só aqui dentro.", d=4.6)
img_seg(t - 4.6, t, G("V1"), z=(1.15, 1.25), c0=(0.3, 0.6), brilho=0.7); fecha_fita(t0, t)
t = interr(t, "semsinal", 1.2); aud(t - 0.9, "plim_longe")

# NOITE 5: SUSTO 1, as cabeças levantam juntas
MARCAS.append((t, "Noite 5 · Senha 047 (susto 1)"))
t0 = t; t = fita(t, 5); a5 = t
t = bloco_voz(t, "joel_a", [6], t_cassete, [IMG(V("F06v2"), z=(1.0, 1.12), c0=(0.5, 0.6), brilho=0.75)], gap=0.2, quem="JOEL")
cctv(a5, t + 2.6, "CAM 01 · SALA DE ESPERA", 3 * 3600 + 12 * 60 + 2); painel(a5 + 6.0, t + 2.6, "047", "12")
img_seg(t, t + 2.6, V("F06v2"), z=(1.12, 1.14), c0=(0.5, 0.6), brilho=0.7); t += 2.6
aud(t, "stinger"); aud(t, "plim", -8); FALHAS.append((t, t + 0.35))
img_seg(t, t + 1.6, V("Cabecas"), z=(1.05, 1.0)); cctv(t, t + 1.6, "CAM 01 · SALA DE ESPERA", 3 * 3600 + 12 * 60 + 9)
img_seg(t + 1.6, t + 3.4, G("C2"), z=(1.0, 1.1), c0=(0.5, 0.35)); aud(t + 1.6, "boom", -5); t += 3.4
t = bloco_voz(t, "joel_a", [7], t_cassete, [IMG(V("F04v2"), z=(1.6, 1.8), c0=(0.33, 0.35), brilho=0.45, gama=1.2)], gap=0.6, quem="JOEL")
t = falta(t, "JOEL", "Hoje eu gritei no telefone. Com a empresa. Eu nunca grito.", d=4.0)
REAL_("R19", t - 4.0, t, off=1); fecha_fita(t0, t)
t = bloco_voz(t, "narrador", [19], t_vhs, [lambda a, b: REAL_("R06", a, b)], gap=0.5, g=-3, quem="LOCUTOR")
aud(t - 0.6, "respiro", -10)

# NOITE 6: o arquivo morto (negativo, a ficha dele, a voz que derrete)
MARCAS.append((t, "Noite 6 · O arquivo morto"))
t0 = t; t = fita(t, 6)
t = bloco_voz(t, "joel_b", [1], t_cassete, [lambda a, b: dois(a, b, IMG(FL(7), z=(1.0, 1.25), c0=(0.45, 0.6), brilho=0.8), IMG(G("C6"), z=(1.0, 1.15), c0=(0.5, 0.5)), 0.45)], gap=0.4, g=0, quem="JOEL")
REAL_("R11", t, t + 6.0); NEG.append((t + 0.8, t + 5.6)); FALHAS.append((t + 0.8, t + 1.0)); FALHAS.append((t + 5.5, t + 5.7))   # defeito 3: negativo, áudio rolando
falta(t + 0.5, "JOEL", "Fichário que não acaba mais. Tudo com nome de gente.", d=4.0); t += 6.0
a8 = t
t = bloco_voz(t, "joel_a", [8], t_cassete, [lambda a, b: dois(a, b, IMG(G("C5"), z=(1.0, 1.2), c0=(0.35, 0.45)), lambda x, y: doc_seg(x, y, form_ficha_joel(), c0=(0.5, 0.25), c1=(0.55, 0.6), z=(1.0, 1.12)), 0.4)], gap=0.4, quem="JOEL")
t = falta(t, "JOEL", "A da minha filha também tá lá. Escrito: em espera.", d=3.8)
REAL_("R12", t - 3.8, t); fecha_fita(t0, t)
a9 = t; t = derrete(t, "narrador", 26, t_vhs, quem="LOCUTOR")                        # defeito 4: "encaminhado" derrete
REAL_("R10", a9, t)

# NOITE 7: ele entende; tracking perdido; SUSTO 2 (a térmica)
MARCAS.append((t, "Noite 7 · Ele entende (susto 2)"))
t0 = t; t = fita(t, 7)
t = falta(t, "JOEL", "Eles comem a raiva da gente. O calor. Quando a pessoa grita, ela esquenta, e eles respiram ela.", d=6.4)
t = falta(t, "JOEL", "Por isso o ar é gelado. Por isso a fila não anda. Por isso sempre falta um papel.", d=5.4)
t = falta(t, "JOEL", "Vinte e três anos eles me deixando esperar. Eu tô quente, filha. Eu tô maduro.", d=5.6)
img_seg(t0 + 0.6, t, G("V1"), z=(1.0, 1.3), c0=(0.3, 0.55), c1=(0.2, 0.6), brilho=0.8)
aud(t - 3.0, "ar", 5.0)
ROLL.append((t, t + 2.4)); TRACK_FIX = (t - 0.6, 3.2); aud(t, "chiado", 2.4, -14)          # defeito 6: tracking perdido
img_seg(t, t + 2.4, G("V1"), z=(1.3, 1.3), c0=(0.2, 0.6), brilho=0.8); t += 2.4
termica_seg(t, t + 5.0); aud(t, "corte"); aud(t + 3.2, "stinger"); t += 5.0
img_seg(t, t + 1.4, V("Vidro"), z=(1.25, 1.15), c0=(0.45, 0.33)); aud(t, "boom", -3); t += 1.4
t = bloco_voz(t, "joel_b", [2], t_cassete, [IMG(G("C3"), z=(1.0, 1.2), c0=(0.65, 0.4), brilho=0.8)], gap=0.4, g=0, quem="JOEL")
fecha_fita(t0, t); t = interr(t, "rew", 1.4)

# ---------------- A ÚLTIMA FITA: o gancho, agora inteiro
MARCAS.append((t, "A última fita"))
t0 = t; gravador(t, "CASSETE · ÚLTIMA FITA", 0); t += 0.4
img_seg(t, t + 30, G("V1"), z=(1.2, 1.5), c0=(0.35, 0.5), brilho=0.4, gama=1.2)
t = falta(t + 0.3, "JOEL", "Filha, se você tá ouvindo... não pega senha. Não senta. Não espera ninguém.", d=5.4)
aud(t + 0.4, "plim_longe"); voz(t + 1.4, "painel", 1, t_longe, g=-12, quem="PAINEL, NO SALÃO")
t = falta(t + 4.2, "JOEL", "Ela tá no vidro. Eu não peguei senha.", d=3.0)
voz(t + 0.6, "celia", 2, t_perto, g=-3, quem="?")
aud(t + 4.6, "cadeira"); aud(t + 6.2, "passos", 5.2)
aud(t + 11.0, "respiro", -4); aud(t + 14.0, "respiro", -6); t += 17.6
aud(t, "gravador"); t += 0.6; fecha_fita(t0, t)
VIS[-1] = (VIS[-1][0], t, VIS[-1][2])
aud(t, "ar", 6.0)
doc_seg(t, t + 7.0, form_ficha_joel(), c0=(0.5, 0.4), c1=(0.55, 0.55), z=(1.05, 1.15))
carimbo_exec(t + 1.6, t + 7.0)
caneta(t + 3.4, t + 7.0, "38,9 → 34,1", 1150, 330, ang=-4, tam=64); t += 7.2
AR1 = t

# ---------------- FECHO: o golpe em quem assiste
MARCAS.append((t, "Fecho"))
aud(t, "jingle_volta")
t = falta(t, "LOCUTOR", "Este vídeo tem nove minutos. Você ficou até o fim. Você não olhou o relógio.", d=5.2)
REAL_("R01", t - 5.2, t, off=1.5)
t = bloco_voz(t, "narrador", [27], t_vhs, [lambda a, b: REAL_("R18", a, b)], gap=0.2, g=-2, quem="LOCUTOR")
t = interr(t, "porcima", 2.2, CORTES["R02"][0], CORTES["R02"][1] + 3, "JOEL: ...não senta. não senta.")   # defeito 5: a fita gravada por cima
aud(t, "jingle_para")
painel(t, t + 4.2, "000", "12", grande=True); preto(t, t + 4.2); voz(t + 0.9, "painel", 2, t_teto, g=-6, quem="PAINEL"); t += 4.2
img_seg(t, t + 9.0, G("V3"), z=(1.0, 1.25), c0=(0.45, 0.75), brilho=0.95); aud(t, "ar", 9.0); aud(t + 4.5, "respiro", -12)
card(t + 4.0, t + 9.0, ["A CADEIRA AINDA ESTÁ QUENTE."], tam=54, y=150, fundo=False, ult=BR, erro=False); t += 9.0
aud(t, "boom", -5); preto(t, t + 7.0)
card(t + 0.3, t + 3.4, ["QUANTO TEMPO VOCÊ ESPEROU HOJE?"], tam=62, ult=BR); t += 3.6
card(t, t + 3.4, ["ELES NÃO TÊM PRESSA."], tam=66, ult=VERM); t += 3.6
aud(t, "corte"); img_seg(t, t + 7.0, FL(24), z=(1.08, 1.16), brilho=0.4)
card(t + 1.5, t + 7.0, ["PRÓXIMA FITA: PRA-021 · OS CONTADORES"], tam=40, y=900, ult=BR, peso="Bold", fundo=False)
card(t + 3.5, t + 7.0, ["QUEM SABE, PESA."], tam=36, y=960, ult=VERM, peso="Bold", fundo=False); t += 7.0
# (sem créditos no vídeo: aviso de ficção e créditos ficam na descrição)
DUR = t
