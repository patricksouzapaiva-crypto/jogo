"""Smile Dog — "O Disquete": montagem do rascunho completo (28/11).
A abertura é a aprovada (exemplo_gancho.py, 0–69 s). Depois, cada arquivo do disquete é uma seção: a narração do Vigia
(narrar.py) esticada com as pausas do roteiro, as telas desenhadas em código (Windows 95 / DOS num CRT), filmes caseiros
em domínio público (Prelinger) com noite americana e VHS, as imagens do cachorro (do usuário), os 8 sons perturbadores
(sons_perturbadores.py) e a trilha em 5 momentos (orquestra VSCO-2 CE, CC0 + síntese).
Cada troca de plano é uma fusão de 1 s. Saída: SD/SmileDog_rascunho1.mp4 (1920x1080, H.264 yuv420p).
Uso: python3 montar.py [--so-som] [--quadros t1,t2,...]"""
import json, os, math, os, re, subprocess, sys, unicodedata, wave
from multiprocessing import Pool
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parents[1] / "painel" / "ferramentas"))
import exemplo_gancho as E
import sons_perturbadores as SP

SD, PD = E.SD, E.PD
W, H, FPS, SR = E.W, E.H, E.FPS, E.SR
NAR = SD / "narracao"; SPT = SD / "sons_perturbadores"
IMG = AQUI / "imagens"; REC = AQUI / "recortes"
AVATAR = AQUI.parents[1] / "painel" / "avatares" / "vigia_hd"
FUSAO = 1.0
ABERTURA = 69.0                      # o exemplo aprovado inteiro (aviso → NOITE 1)
SANS, SANS_B, MONO, MONO_B = E.SANS, E.SANS_B, E.MONO, E.MONO_B
suave, zoom, vhs, pil2cv = E.suave, E.zoom, E.vhs, E.pil2cv


def crt(im, f, liga=1.0):
    return E.crt(im * 0.6, f, liga)
rng = np.random.default_rng(2026)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())


# ============================== NARRAÇÃO ==============================
def ler(p):
    return E.ler_wav(p)


def esticar(sec):
    """corta a seção em frases e põe as pausas do roteiro; devolve (áudio 48k, palavras com tempo novo)"""
    x = ler(NAR / f"{sec}.wav"); ws = json.load(open(NAR / f"{sec}.json"))
    # 29/11: a narração inteira foi regravada numa chamada só (mesma voz do começo ao fim); o remendo do "chiou" saiu.
    frases, atual = [], []
    for k, w in enumerate(ws):
        atual.append(w)
        prox = ws[k + 1][1] if k + 1 < len(ws) else None
        fim_frase = w[0].rstrip().endswith((".", "?", "!", "…"))
        if prox is None or fim_frase or prox - w[2] > 0.6:
            frases.append((atual, prox - w[2] if prox else 0, fim_frase)); atual = []
    # 29/11 (usuário: "corta frase, repete parte como se fosse um erro"): antes cada pedaço ia de (1ª palavra − 0,06 s)
    # a (última + 0,14 s) e, com pausa curta, um pedaço invadia o outro (sílaba repetida) ou cortava o fim da palavra.
    # Agora o corte cai no ponto de MENOR energia entre o fim de uma frase e o começo da seguinte: pedaços contíguos,
    # sem sobreposição e sem perder nada.
    env = np.convolve(np.abs(x), np.ones(int(0.02 * SR)) / int(0.02 * SR), "same")
    def vale(a, b):
        i, j = int(max(0, a) * SR), int(min(len(x) / SR, b) * SR)
        if j - i < 4: return (a + b) / 2
        return (i + int(np.argmin(env[i:j]))) / SR
    cortes = [0.0]
    for k in range(len(frases) - 1):
        fim_k, ini_k1 = frases[k][0][-1][2], frases[k + 1][0][0][1]
        cortes.append(vale(fim_k - 0.04, max(ini_k1, fim_k) + 0.04))
    cortes.append(len(x) / SR)
    out, novas, t = [], [], 0.0
    for k, (pal, gap, fim) in enumerate(frases):
        a, b = cortes[k], cortes[k + 1]
        seg = x[int(a * SR):int(b * SR)].copy()
        r = min(len(seg) // 2, int(0.008 * SR))
        if r: seg[:r] *= np.linspace(0, 1, r); seg[-r:] *= np.linspace(1, 0, r)
        for w in pal: novas.append((w[0], t + w[1] - a, t + w[2] - a))
        out.append(seg); t += len(seg) / SR
        pausa = 1.4 if gap > 0.9 else (0.6 if fim else 0.2)
        out.append(np.zeros(int(pausa * SR), np.float32)); t += pausa
    y = np.concatenate(out)
    # um pouco mais devagar (o Vigia calmo demais): 0.94 sem mudar o tom
    tmp_i, tmp_o = SD / f"_e_{sec}.wav", SD / f"_s_{sec}.wav"
    salvar_mono(tmp_i, y)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp_i), "-af", "atempo=0.94", str(tmp_o)], check=True)
    y = ler(tmp_o)
    return y, [(p, a / 0.94, b / 0.94) for p, a, b in novas]


def salvar_mono(p, y):
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())


def achar(ws, frase, depois=0.0, fim=False):
    alvo = norm(frase).split(); P = [norm(w[0]) for w in ws]
    for i in range(len(P) - len(alvo) + 1):
        if ws[i][1] >= depois and P[i:i + len(alvo)] == alvo:
            return ws[i + len(alvo) - 1][2] if fim else ws[i][1]
    # o Whisper errou alguma palavra: a janela de palavras mais parecida (por letras)
    from difflib import SequenceMatcher
    alvo_s = " ".join(alvo); melhor, bi = 0, None
    for i in range(len(P) - len(alvo) + 1):
        if ws[i][1] < depois: continue
        r = SequenceMatcher(None, " ".join(P[i:i + len(alvo)]), alvo_s).ratio()
        if r > melhor: melhor, bi = r, i
    if bi is None or melhor < 0.6: raise KeyError(frase)
    print(f"  (âncora aproximada {melhor:.2f}: '{frase}' → '{' '.join(P[bi:bi + len(alvo)])}')")
    return ws[bi + len(alvo) - 1][2] if fim else ws[bi][1]


# ============================== TELAS (Windows 95 no CRT) ==============================
CINZA = (192, 192, 192)
F16, F18B = ImageFont.truetype(SANS, 16), ImageFont.truetype(SANS_B, 18)


def janela(img, x0, y0, x1, y1, titulo, menu="Arquivo   Editar   Exibir   Ajuda", branco=(232, 232, 228)):
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x1, y1], fill=CINZA)
    d.line([(x0, y0), (x1, y0)], fill=(255, 255, 255)); d.line([(x0, y0), (x0, y1)], fill=(255, 255, 255))
    d.line([(x1, y0), (x1, y1)], fill=(60, 60, 60)); d.line([(x0, y1), (x1, y1)], fill=(60, 60, 60))
    for i in range(x1 - x0 - 8):
        c = (int(16 * i / (x1 - x0)), int(132 * i / (x1 - x0)), int(128 + 80 * i / (x1 - x0)))
        d.line([(x0 + 4 + i, y0 + 4), (x0 + 4 + i, y0 + 30)], fill=c)
    d.text((x0 + 12, y0 + 7), titulo, font=F18B, fill=(255, 255, 255))
    for i, s in enumerate(["_", "□", "X"]):
        bx = x1 - 82 + i * 26; d.rectangle([bx, y0 + 8, bx + 22, y0 + 27], fill=CINZA, outline=(0, 0, 0))
        d.text((bx + 6, y0 + 5), s, font=F16, fill=(0, 0, 0))
    if menu: d.text((x0 + 12, y0 + 40), menu, font=F16, fill=(0, 0, 0))
    d.rectangle([x0 + 8, y0 + 66, x1 - 8, y1 - 10], fill=branco, outline=(90, 90, 90))
    return d


def quebrar(txt, largura, fonte, d):
    linhas = []
    for par in txt.split("\n"):
        atual = ""
        for p in par.split(" "):
            t = (atual + " " + p).strip()
            if d.textlength(t, font=fonte) > largura and atual: linhas.append(atual); atual = p
            else: atual = t
        linhas.append(atual)
    return linhas


def bloco_notas(titulo, texto, mostrar, cursor=True, destaque=None):
    """Bloco de Notas com o texto digitado até 'mostrar' caracteres"""
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = janela(img, 50, 50, 910, 660, titulo + " - Bloco de Notas", "Arquivo   Editar   Pesquisar   Ajuda")
    f = ImageFont.truetype(MONO, 21)
    linhas = quebrar(texto[:max(0, int(mostrar))], 800, f, d)
    linhas = linhas[-21:]
    for i, l in enumerate(linhas):
        cor = (150, 0, 0) if destaque and destaque in l else (10, 10, 10)
        d.text((68, 128 + i * 25), l, font=f, fill=cor)
    if cursor and linhas:
        x = 68 + d.textlength(linhas[-1], font=f); d.line([(x + 2, 128 + (len(linhas) - 1) * 25), (x + 2, 150 + (len(linhas) - 1) * 25)], fill=(0, 0, 0), width=2)
    return img


def thumb(p, w, h):
    im = Image.open(p).convert("RGB"); return ImageOps.fit(im, (w, h), Image.LANCZOS)


SEQ = [IMG / "sequencia" / f for f in ["parte_01.png", "parte_02.png", "parte_03.webp", "parte_04.png"]]


def icone_txt(d, x, y): E._icone_txt(d, x, y)


def pasta_a(noite, selecionado=False, cursor=None):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = janela(img, 60, 60, 900, 640, "3½ Disquete (A:)")
    fs = F16
    itens = [("LEIAME.TXT", E._icone_txt), ("MARY_E.LOG", E._icone_txt), ("REGRA.TXT", E._icone_txt),
             ("VERSOES", E._icone_pasta), ("ATAQUE.HTM", E._icone_htm)]
    for i, (nome, ic) in enumerate(itens):
        x = 110 + (i % 4) * 190; y = 160 + (i // 4) * 150
        ic(d, x + 40, y); w = d.textlength(nome, font=fs); d.text((x + 63 - w / 2, y + 66), nome, font=fs, fill=(0, 0, 0))
    tb = thumb(SEQ[noite - 1], 150, 113); x = 110 + 190; y = 310; tx, ty = x + 63 - 75, y - 10
    img.paste(tb, (tx, ty)); d.rectangle([tx - 1, ty - 1, tx + 150, ty + 113], outline=(0, 0, 0))
    nome = "SMILE.JPG"; w = d.textlength(nome, font=fs)
    if selecionado:
        d.rectangle([x + 63 - w / 2 - 3, y + 108, x + 63 + w / 2 + 3, y + 128], fill=(0, 0, 128)); d.text((x + 63 - w / 2, y + 108), nome, font=fs, fill=(255, 255, 255))
    else:
        d.text((x + 63 - w / 2, y + 108), nome, font=fs, fill=(0, 0, 0))
    if cursor: d.polygon([(cursor[0] + a, cursor[1] + b) for a, b in E.SETA], fill=(255, 255, 255), outline=(0, 0, 0))
    return img, (tx + 75, ty + 56)


def cartao_noite(n, p):
    txt = f"NOITE {n}"[:max(0, int(p / 0.14))]
    img = E.txt_img(W, H, [txt + ("_" if int(p * 2.2) % 2 == 0 else " ")], MONO_B, 40, (205, 205, 205), x=360, y=330)
    return img


# ============================== IMAGENS DE CENA ==============================
_cache = {}


def frame_pd(arq, t, crop=None):
    k = (arq, t)
    if k not in _cache:
        o = SD / f"pd_{Path(arq).stem}_{t}.png"
        if not o.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(PD / arq), "-frames:v", "1", str(o)], check=True)
        im = cv2.imread(str(o)).astype(np.float32) / 255
        if crop: l, r, tt, b = crop; h, w = im.shape[:2]; im = im[tt:h - b, l:w - r]
        _cache[k] = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC)
    return _cache[k]


def rgba(p, altura):
    k = (str(p), altura)
    if k not in _cache:
        im = Image.open(p).convert("RGBA"); im = im.resize((int(im.width * altura / im.height), altura), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32) / 255; _cache[k] = (a[..., [2, 1, 0]], a[..., 3:])
    return _cache[k]


def por(fundo, p, cx, base, altura, escuro=0.35, opac=1.0, borrar=0.0, frio=True):
    cor, al = rgba(p, altura); h, w = al.shape[:2]
    x0, y0 = int(cx - w / 2), int(base - h)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return fundo
    c = cor[ya - y0:yb - y0, xa - x0:xb - x0] * escuro; a = al[ya - y0:yb - y0, xa - x0:xb - x0] * opac
    if frio: c = c * np.array([1.12, 1.0, 0.85], np.float32)
    if borrar: c = cv2.GaussianBlur(c, (0, 0), borrar); a = cv2.GaussianBlur(a, (0, 0), borrar)[..., None] if a.ndim == 2 else cv2.GaussianBlur(a[..., 0], (0, 0), borrar)[..., None]
    out = fundo.copy(); out[ya:yb, xa:xb] = out[ya:yb, xa:xb] * (1 - a) + c * a
    return out


ROSTO = None


def rosto_escondido(im, x, y, tam, opac):
    """o rosto no fundo preto, somado (só aparece onde há luz nele): quase invisível"""
    global ROSTO
    if ROSTO is None: ROSTO = cv2.imread(str(IMG / "elementos" / "01_rosto_fundo_preto.png")).astype(np.float32) / 255
    r = cv2.resize(ROSTO, (tam, tam)); x0, y0 = int(x - tam / 2), int(y - tam / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + tam), min(H, y0 + tam)
    out = im.copy(); out[ya:yb, xa:xb] = np.maximum(out[ya:yb, xa:xb], r[ya - y0:yb - y0, xa - x0:xb - x0] * opac)
    return out


def sala(t, z0=1.0, z1=1.12, luz=0.5):
    """a sala escura da foto: o porão do filme da Prelinger (Walt), bem escuro, com o flash da câmera no meio"""
    im = frame_pd("202522_Walt_Builds_a_Family_Fallout_Shelter.mp4", 762.0, (40, 40, 20, 20))
    im = E.noite(im, 0.6)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    flash = np.exp(-(((xx - W * 0.55) / 420) ** 2 + ((yy - H * 0.55) / 330) ** 2))[..., None]
    im = im * (0.25 + luz * flash)
    return im


def vigia(t, pose, nivel, t0, f):
    """o Vigia numa fita: fundo escuro, ele recortado; 'nivel' de corrupção 0..3"""
    if nivel >= 3 and rng.random() < 0.18: t = t - 0.25                      # quadros perdidos (segura o anterior)
    fundo = cv2.GaussianBlur(sala(t, luz=0.35), (0, 0), 6) * 0.7
    resp = 1 + 0.006 * math.sin((t - t0) * 1.6)
    alt = int(700 * resp)
    im = por(fundo, AVATAR / f"{pose}.png", W / 2, H + 120, alt, escuro=0.82, frio=False)
    im = zoom(im, 1.0 + 0.04 * suave((t - t0) / 12))
    if nivel >= 1 and int(t * 3.1) % 7 == 0:                                   # salto de quadros
        im = np.roll(im, int(rng.integers(-24, 24)), 1)
    if nivel >= 2 and (t % 9) < 1.0:                                           # perde a cor
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]; im = im * 0.2 + g * 0.8
    return vhs(im, f, 0.6 + 0.5 * nivel)


def envelope(t, t0):
    if E.ENV is None: E.ENV = E._envelope()
    ENV = E.ENV; EH, EW = ENV.shape[:2]; p = suave((t - t0) / 9)
    z = 1.0 + 0.35 * p; cw, ch = EW / z * 0.82, EH / z * 0.82; cx, cy = 800, 640
    M = np.float32([[W / cw, 0, -(cx - cw / 2) * W / cw], [0, H / ch, -(cy - ch / 2) * H / ch]])
    return cv2.warpAffine(ENV, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def disquete_queimando(t, t0):
    p = min(1, max(0, (t - t0) / 14))
    img = Image.new("RGB", (W, H), (6, 5, 5)); d = ImageDraw.Draw(img)
    x0, y0 = 300, 200; d.rectangle([x0, y0, x0 + 360, y0 + 370], fill=(22, 24, 32))
    d.rectangle([x0 + 90, y0, x0 + 280, y0 + 120], fill=(120, 122, 128)); d.rectangle([x0 + 210, y0 + 15, x0 + 250, y0 + 105], fill=(25, 25, 30))
    d.rectangle([x0 + 40, y0 + 190, x0 + 320, y0 + 350], fill=(210, 205, 190))
    d.text((x0 + 60, y0 + 230), "smile", font=ImageFont.truetype(E.MAO, 64), fill=(30, 30, 90))
    im = pil2cv(img)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # derrete: o plástico escorre para baixo e se deforma cada vez mais
    onda = (np.sin(xx / 37 + t * 0.7) * 0.5 + np.sin(xx / 13 - t) * 0.5) * 30 * p
    mapy = (yy - onda * ((yy - 200) / 400).clip(0, 1) - 60 * p * ((yy - 200) / 400).clip(0, 1)).astype(np.float32)
    im = cv2.remap(im, xx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    im = im * (1 - 0.85 * p * ((yy - 150) / 500).clip(0, 1)[..., None])        # enegrece de baixo pra cima
    fogo = (0.55 + 0.45 * math.sin(t * 9.1) * math.sin(t * 5.3)) * np.exp(-((yy - H) / 300) ** 2)[..., None]
    return np.clip(im * 0.5 + fogo * np.array([0.05, 0.28, 0.75], np.float32) * (0.4 + 0.6 * p), 0, 1)


def email_janela(de, assunto, corpo, mostrar=9999, anexo=False, lista=None, sel=None):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = janela(img, 40, 40, 920, 670, "Caixa de entrada - Correio", "Arquivo   Editar   Exibir   Mensagem   Ajuda")
    f = F16; fm = ImageFont.truetype(MONO, 19)
    if lista:
        d.rectangle([48, 106, 912, 128], fill=(200, 200, 200)); d.text((56, 108), "De", font=f, fill=(0, 0, 0)); d.text((330, 108), "Assunto", font=f, fill=(0, 0, 0))
        for i, (a, b) in enumerate(lista):
            y = 132 + i * 24
            if sel == i: d.rectangle([48, y - 2, 912, y + 20], fill=(0, 0, 128))
            c = (255, 255, 255) if sel == i else (0, 0, 0)
            d.text((56, y), a, font=f, fill=c); d.text((330, y), b, font=ImageFont.truetype(SANS_B if i == sel else SANS, 16), fill=c)
        y0 = 140 + len(lista) * 24 + 14
    else:
        y0 = 120
    if de:
        d.line([(48, y0 - 6), (912, y0 - 6)], fill=(120, 120, 120))
        d.text((60, y0), f"De: {de}", font=f, fill=(0, 0, 0)); d.text((60, y0 + 22), f"Assunto: {assunto}", font=f, fill=(0, 0, 0))
        linhas = quebrar(corpo[:int(mostrar)], 800, fm, d)
        for i, l in enumerate(linhas): d.text((60, y0 + 60 + i * 24), l, font=fm, fill=(10, 10, 10))
        if anexo:
            ya = y0 + 70 + len(linhas) * 24 + 16
            d.rectangle([60, ya, 280, ya + 34], fill=(225, 225, 225), outline=(0, 0, 0))
            d.text((72, ya + 7), "📎 smile.jpg (46 KB)", font=f, fill=(0, 0, 0)); d.text((74, ya + 7), "@", font=f, fill=(0, 0, 0))
    return img


def navegador(t, t_rec):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = janela(img, 40, 40, 920, 670, "LENDAS DA REDE - smile.jpg - Navegador", "Arquivo   Editar   Exibir   Ir   Favoritos   Ajuda", branco=(192, 192, 192))
    ft = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf", 34)
    fn = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf", 20)
    recarregando = t_rec is not None and t >= t_rec
    k = 1.0 if not recarregando else min(1, (t - t_rec) / 2.5)                 # a página "carrega" de novo, de cima pra baixo
    d.text((70, 120), "O ATAQUE DE 2002", font=ft, fill=(0, 0, 0))
    txt = ("Dizem que em 2002 um hacker inundou os foruns de um site de humor muito famoso com o smile.jpg. "
           "Quase metade dos usuarios teria tido crises epilepticas. Moderadores apagaram tudo em horas.\n\n"
           "NENHUM RASTRO DO ARQUIVO OU DO LINK JAMAIS FOI ENCONTRADO.")
    for i, l in enumerate(quebrar(txt, 520, fn, d)): d.text((70, 180 + i * 26), l, font=fn, fill=(0, 0, 0))
    d.text((70, 520), "voltar | inicio | lendas | contato", font=fn, fill=(0, 0, 200))
    d.line([(70, 543), (390, 543)], fill=(0, 0, 200))
    # a "imagem" da página: quebrada (X vermelho) → depois de recarregar, um quadrado preto
    bx, by = 620, 180
    if not recarregando:
        d.rectangle([bx, by, bx + 240, by + 180], outline=(120, 120, 120)); d.text((bx + 8, by + 6), "X", font=F18B, fill=(200, 0, 0))
        d.text((bx + 30, by + 6), "smile.jpg", font=F16, fill=(60, 60, 60))
    else:
        d.rectangle([bx, by, bx + 240, by + 180], fill=(0, 0, 0))
    im = pil2cv(img)
    if recarregando and k < 1:
        corte = int(110 + (650 - 110) * k); im[corte:660, 48:912] = 0.75
    return im


VERS = None


def versoes_tiles():
    global VERS
    if VERS is not None: return VERS
    fontes = sorted((IMG / "variacoes").glob("*.png")) + SEQ + [IMG / "elementos" / "01_rosto_fundo_preto.png"]
    tiles = []
    for k in range(48):
        p = fontes[k % len(fontes)]; im = Image.open(p).convert("RGB")
        w, h = im.size; s = rng.uniform(0.5, 1.0); cw, ch = int(w * s), int(h * s)
        x, y = int(rng.uniform(0, w - cw)), int(rng.uniform(0, h - ch)); im = im.crop((x, y, x + cw, y + ch))
        im = ImageOps.fit(im, (120, 90), Image.LANCZOS)
        r = k % 6
        if r == 1: im = Image.merge("RGB", (im.split()[0].point(lambda v: min(255, v * 1.6)), im.split()[1].point(lambda v: v * 0.4), im.split()[2].point(lambda v: v * 0.4)))
        if r == 2: im = ImageOps.posterize(im, 2)
        if r == 3: im = ImageOps.grayscale(im).convert("RGB")
        if r == 4: im = ImageOps.mirror(im)
        if r == 5: im = ImageEnhance.Contrast(im).enhance(2.2)
        tiles.append(im)
    VERS = tiles; return tiles


def pasta_versoes(t, t0, zoom_out=0.0):
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = janela(img, 40, 40, 920, 670, "A:\\VERSOES")
    tiles = versoes_tiles(); n = min(len(tiles), int((t - t0) * 3) + 6)
    for i in range(n):
        x = 70 + (i % 6) * 140; y = 120 + (i // 6) * 118 - int(max(0, (t - t0 - 8)) * 14)
        if y < 100 or y > 620: continue
        img.paste(tiles[i], (x, y)); d.text((x, y + 92), f"SMILE{i:03d}.JPG", font=ImageFont.truetype(SANS, 12), fill=(0, 0, 0))
    im = pil2cv(img)
    if zoom_out > 0:   # vira um mosaico de centenas
        m = cv2.resize(im[110:650, 50:910], (int(860 / (1 + 3 * zoom_out)), int(540 / (1 + 3 * zoom_out))))
        mos = np.tile(m, (int(1 + 3 * zoom_out) + 1, int(1 + 3 * zoom_out) + 1, 1))[:540, :860]
        im[110:650, 50:910] = mos
    return im


def visualizador(t, t0, dur_carga):
    """o SMILE.JPG abrindo linha por linha (JPEG dos anos 90)"""
    img = Image.new("RGB", (W, H), (0, 0, 0)); d = janela(img, 90, 40, 870, 680, "smile.jpg - Visualizador de imagens", "Arquivo   Exibir   Ajuda", branco=(0, 0, 0))
    im = pil2cv(img)
    foto = cv2.resize(cv2.imread(str(IMG / "variacoes" / "02_close.png")).astype(np.float32) / 255, (744, 558))
    p = min(1, max(0, (t - t0) / dur_carga)); linhas = int(558 * p)
    bloco = (linhas // 8) * 8
    if bloco > 0: im[112:112 + bloco, 108:852] = foto[:bloco]
    if 0 < p < 1:   # a faixa ainda "chegando", borrada em blocos
        b = foto[bloco:bloco + 8]; b = cv2.resize(cv2.resize(b, (744 // 16, 1)), (744, b.shape[0]), interpolation=cv2.INTER_NEAREST)
        im[112 + bloco:112 + bloco + b.shape[0], 108:852] = b
    return im


# ============================== O PLANO (seções → planos) ==============================
class Plano:
    def __init__(self):
        self.planos = []        # (inicio, fn(t, f) -> img BGR float em W×H, já no "visual final")
        self.voz = []           # (inicio, áudio)
        self.sfx = []           # (inicio, áudio estéreo/mono, ganho, pan)
        self.trilha = []        # (nome, inicio, fim)
        self.mudos = []         # (inicio, dur) : só o zumbido (ou nada)
        self.fita = []          # (inicio, fim) : chiado de fita (planos de VHS)
        self.cidade = []
        self.fades = []         # (inicio, dur): a trilha some devagar (sem corte seco)

    def plano(self, t, fn): self.planos.append((t, fn))


P = Plano()


def montar_plano():
    t = ABERTURA
    secoes = {}
    for s in ["vigia", "mary", "regra", "versoes", "ataque", "noite4", "smile", "fecho"]:
        secoes[s] = esticar(s)

    def voz(sec, inicio):
        y, ws = secoes[sec]; P.voz.append((inicio, y)); return [(p, a + inicio, b + inicio) for p, a, b in ws], inicio + len(y) / SR

    # ---------- O VIGIA ----------
    t0 = t + 0.6; P.plano(t, lambda tt, f, t0=t0: vigia(tt, "c_serio_frontal", 0, t0, f))
    ws, fim = voz("vigia", t0 + 1.2); t = fim + 1.0; P.fita.append((t0, t))

    # ---------- MARY_E.LOG ----------
    ws, fim = voz("mary", t + 1.6)
    LOG = ("MARY_E.LOG\n\nChicago, 1992. BBS. Eu era a sysop.\nAlguem postou um link. Umas 400 pessoas clicaram.\n"
           "Uma semana depois chegou um envelope pardo. Sem remetente. Um disquete.\nEu nao abri.\n\nele vem toda noite\n")
    a_viram = achar(ws, "o que elas viram"); a_semana = achar(ws, "uma semana depois"); a_sonho = achar(ws, "no sonho")
    a_falava = achar(ws, "ele falava com ela"); a_nao = achar(ws, "a mary disse nao"); a_voltou = achar(ws, "e ele voltou")
    a_esc = achar(ws, "um escritor que") - 1.5; a_meses = achar(ws, "meses depois"); a_mes = achar(ws, "naquele mesmo")
    a_morreu = achar(ws, "tinha morrido", fim=True); a_ter = achar(ws, "achou o disquete") - 1.2
    a_chiou = achar(ws, "chiou"); a_modem = achar(ws, "com o modem")
    tl = t
    P.plano(tl, lambda tt, f, a=tl: crt(pil2cv(bloco_notas("MARY_E.LOG", LOG, (tt - a - 1.0) * 14)), f))
    P.sfx.append((a_modem - 0.3, "modem", 0.35, 0.3))
    def cena_viram(tt, f, a=a_viram):
        im = sala(tt, luz=0.55); im = zoom(im, 1.03 + 0.06 * suave((tt - a) / 20))
        p = suave((tt - (a + 9)) / 6)                                          # a mão entra pela esquerda
        im = por(im, REC / "04_mao_chamando.png", -380 + 520 * p, H * 0.70, 300, escuro=0.42, borrar=1.0)
        return vhs(im, f, 0.9)
    P.plano(a_viram - 0.4, cena_viram); P.fita.append((a_viram - 0.4, a_semana))
    P.plano(a_semana - 0.3, lambda tt, f, a=a_semana: vhs(envelope(tt, a), f, 0.8))
    def cena_sonho(tt, f, a=a_sonho):
        im = sala(tt, luz=0.45); im = zoom(im, 1.0 + 0.1 * suave((tt - a) / 30), 0.55, 0.55)
        im = por(im, REC / "02_husky_corpo_inteiro.png", W * 0.58, H * 0.9, 380, escuro=0.18, borrar=1.6, opac=0.9)
        im = por(im, REC / "04_mao_chamando.png", 140, H * 0.66, 260, escuro=0.35, borrar=1.2)
        return vhs(im, f, 1.0)
    P.plano(a_sonho - 0.4, cena_sonho); P.fita.append((a_sonho - 0.4, a_nao))
    P.sfx.append((a_falava - 0.6, "sussurro_invertido", 0.55, 0.0))
    REP = "".join(f"noite {k:>4}: ele vem toda noite\n" for k in range(1, 5480, 37))
    P.plano(a_nao - 0.3, lambda tt, f, a=a_nao: crt(pil2cv(bloco_notas("MARY_E.LOG", REP, (tt - a) * 160, False)), f))
    P.trilha.append(("mary15", a_voltou - 0.5, a_morreu))
    def cena_2007(tt, f, a=a_esc):
        im = E.noite(frame_pd("CTA98222.mp4", 412.0, (20, 20, 15, 15)), 0.85); im = zoom(im, 1.02 + 0.05 * suave((tt - a) / 18))
        im = rosto_escondido(im, 120, 250, 150, 0.16)                         # 1º cachorro escondido
        return vhs(im, f, 1.0, osd=[("▶ PLAY", (60, 50)), ("NOV 09 2007", (60, H - 110))])
    P.plano(a_esc, cena_2007); P.fita.append((a_esc, a_meses))
    CORPO = ("Eu podia mostrar pra qualquer um. Um estranho. Um colega de trabalho. Ate pro Terence.\n"
             "E ai talvez eu dormisse. Mas e se ele mentisse?\n\n"
             "Eu nao suporto a ideia de estragar a vida de outra pessoa. E ate hoje eu nao suporto.\n\nM.")
    P.plano(a_meses - 0.3, lambda tt, f, a=a_meses: crt(pil2cv(email_janela("mary.e", "o disquete", CORPO, (tt - a - 2) * 16)), f))
    P.plano(a_mes - 0.3, lambda tt, f, a=a_mes: crt(pil2cv(E.txt_img(W, H, ["De: terence", "", "a mary morreu."[:max(0, int((tt - a - 3) * 9))]],
                                                                           MONO, 26, (190, 192, 190), x=120, y=280)), f))
    P.mudos.append((a_morreu + 0.1, 3.0))
    P.plano(a_ter, lambda tt, f, a=a_ter: vhs(disquete_queimando(tt, a), f, 0.9))
    P.sfx.append((a_chiou - 0.4, "chiado_que_vira_ganido", 0.75, 0.0)); P.fita.append((a_ter, fim + 1))
    t = fim + 1.6
    P.plano(t, lambda tt, f: crt(pil2cv(pasta_a(2)[0]), f))                      # a miniatura mudou (parte_02)
    t += 4.0
    P.plano(t, lambda tt, f, a=t: crt(pil2cv(cartao_noite(2, tt - a - 0.5)), f))
    P.sfx.append((t - 0.5, "ofego_lento", 0.6, -0.8)); t += 4.2

    # ---------- REGRA.TXT ----------
    ws, fim = voz("regra", t + 1.0)
    P.plano(t, lambda tt, f, a=t: vigia(tt, "c_preocupado", 1, a, f)); P.fita.append((t, t + 8))
    a_reg = achar(ws, "a regra e simples"); a_viu = achar(ws, "voce viu"); a_pal = achar(ws, "palavra", a_viu)
    a_se = achar(ws, "se nao espalhar"); a_noite = achar(ws, "toda noite", fim=True); a_rep = achar(ws, "repara no que")
    a_logica = achar(ws, "e a mesma logica"); a_entendeu = achar(ws, "a mary entendeu")
    def cena_regra(tt, f):
        linhas = ["VOCÊ VIU."] * (tt >= a_viu) + ["ESPALHE A PALAVRA."] * (tt >= a_pal) + ["OU ELE VEM."] * (tt >= a_se)
        img = bloco_notas("REGRA.TXT", "\n\n".join(linhas), 999, True, destaque="OU ELE VEM")
        return crt(pil2cv(img), f)
    P.plano(a_reg - 0.5, cena_regra)
    P.sfx.append((a_noite + 0.2, "caixinha_desafinada", 0.7, 0.0)); P.mudos.append((a_noite + 2.0, 1.0))
    def cena_corrente(tt, f, a=a_rep):
        im = E.noite(frame_pd("NewNeigh1953.mp4", 195.0, (10, 10, 10, 10)), 0.9); im = zoom(im, 1.02 + 0.08 * suave((tt - a) / 16), 0.4, 0.5)
        im = rosto_escondido(im, 860, 110, 120, 0.13)                         # 2º
        return vhs(im, f, 1.0)
    P.plano(a_rep - 0.4, cena_corrente); P.fita.append((a_rep - 0.4, a_logica))
    FW = [("tia_cris", "FW: FW: FW: REPASSE PRA 10 PESSOAS"), ("joao.p", "FW: FW: nao quebre a corrente!!!"),
          ("sandra.m", "FW: FW: FW: FW: leia ate o fim"), ("desconhecido", "FW: se voce nao repassar..."),
          ("marcos", "FW: FW: isso aconteceu de verdade"), ("elzahir82", "smile")]
    P.plano(a_logica - 0.4, lambda tt, f, a=a_logica: crt(pil2cv(email_janela(None, None, "", lista=FW[:min(6, 1 + int((tt - a) * 1.2))])), f))
    P.plano(a_entendeu - 0.3, lambda tt, f: crt(pil2cv(pasta_a(3)[0]), f))
    t = fim + 2.4
    P.plano(t, lambda tt, f, a=t: crt(pil2cv(cartao_noite(3, tt - a - 0.5)), f)); t += 4.2

    # ---------- VERSOES\ ----------
    ws, fim = voz("versoes", t + 1.0)
    P.plano(t, lambda tt, f, a=t: vigia(tt, "c_falando_olhar_lado", 2, a, f)); P.fita.append((t, t + 6))
    a_porque = achar(ws, "porque o"); a_alg = achar(ws, "algumas mostram"); a_todas = achar(ws, "todas carregam")
    a_texto = achar(ws, "o texto que conta"); a_gente = achar(ws, "foi a gente"); a_voce = achar(ws, "voce nao consegue")
    P.plano(a_porque - 0.4, lambda tt, f, a=a_porque: crt(pil2cv(Image.fromarray((pasta_versoes(tt, a)[..., ::-1] * 255).astype(np.uint8))), f))
    P.sfx.append((a_todas - 1.5, "modem_que_ri", 0.45, 0.35))
    TXT = ('"...dog-like creature, usually described as appearing similar to a Siberian husky..."\n\n'
           "uma criatura.\nparecida com um husky.\n\nautor: desconhecido\n2008")
    P.plano(a_texto - 0.4, lambda tt, f, a=a_texto: crt(pil2cv(bloco_notas("ORIGEM.TXT", TXT, (tt - a) * 22)), f))
    P.plano(a_gente - 0.4, lambda tt, f, a=a_gente: crt(pasta_versoes(tt, a - 30, zoom_out=suave((tt - a) / 10)), f))
    P.trilha.append(("coracao", a_voce, None))
    t = fim + 1.2

    # ---------- ATAQUE.HTM ----------
    ws, fim = voz("ataque", t + 0.8)
    a_diz = achar(ws, "e diz logo embaixo")
    P.plano(t, lambda tt, f: crt(navegador(tt, a_diz - 0.3), f))
    P.sfx.append((a_diz, "sorriso_no_espectrograma", 0.4, 0.0))
    P.trilha[-1] = ("coracao", P.trilha[-1][1], a_diz)
    a_assim = achar(ws, "e e exatamente")
    P.plano(a_assim - 0.3, lambda tt, f, a=a_assim: crt(zoom(navegador(tt, 0), 1 + 1.4 * suave((tt - a) / 12), 0.77, 0.38), f))
    t = fim + 1.4
    P.plano(t, lambda tt, f: crt(pil2cv(pasta_a(4)[0]), f)); t += 4.0
    P.plano(t, lambda tt, f, a=t: crt(pil2cv(cartao_noite(4, tt - a - 0.5)), f)); t += 4.2

    # ---------- NOITE 4 ----------
    ws, fim = voz("noite4", t + 1.0)
    P.plano(t, lambda tt, f, a=t: vigia(tt, "c_sussurrando", 3, a, f)); P.fita.append((t, t + 9))
    a_toda = achar(ws, "e toda vez"); a_forte = achar(ws, "eu nao sei se"); a_esc4 = achar(ws, "o escritor que")
    a_ass = achar(ws, "o assunto era"); a_eu = achar(ws, "eu vi"); a_anexo = achar(ws, "e um anexo"); a_term = achar(ws, "ele termina")
    def cena_canto(tt, f, a=a_toda):
        im = sala(tt, luz=0.3); im = zoom(im, 1.0 + 0.12 * suave((tt - a) / 25), 0.25, 0.5)
        im = rosto_escondido(im, 150, 300, 230, 0.10 + 0.08 * suave((tt - a - 6) / 10))   # 3º, no canto esquerdo
        return vhs(im, f, 1.3)
    P.plano(a_toda - 0.5, cena_canto); P.fita.append((a_toda - 0.5, a_esc4))
    P.sfx.append((a_toda + 2.0, "o_canto_do_quarto", 0.5, -0.85))
    P.trilha.append(("cordas", a_forte - 0.5, a_ass))
    CX = [("tia_cris", "FW: FW: FW: REPASSE PRA 10 PESSOAS"), ("revista.lendas", "sua entrevista"), ("elzahir82", "smile")]
    CORPO2 = ("hello\n\nachei seu email numa lista seu perfil diz que voce se interessa por smiledog. eu vi nao e tao ruim "
              "quanto todo mundo diz eu mandei pra voce aqui\n\nso espalhando a palavra.\n(:")
    P.plano(a_esc4 - 0.4, lambda tt, f, a=a_esc4: crt(pil2cv(email_janela(None, None, "", lista=CX, sel=2 if tt > a + 3 else None)), f))
    P.plano(a_ass - 0.4, lambda tt, f, a=a_ass: crt(pil2cv(email_janela("elzahir82", "smile", CORPO2, (tt - a) * 13, anexo=tt > a_anexo, lista=CX, sel=2)), f))
    P.plano(a_term - 0.3, lambda tt, f, a=a_term: crt(zoom(pil2cv(email_janela("elzahir82", "smile", CORPO2, 999, True, CX, 2)), 1 + 0.9 * suave((tt - a) / 10), 0.2, 0.86), f))
    t = fim + 1.6

    # ---------- SMILE.JPG ----------
    P.plano(t, lambda tt, f, a=t: crt(pil2cv(pasta_a(4, selecionado=tt > a + 3.4, cursor=(70 + 280 * suave((tt - a - 0.4) / 2.8), 200 + 166 * suave((tt - a - 0.4) / 2.8))) [0]), f))
    ws, fim = voz("smile", t + 4.0)
    P.sfx.append((t + 3.35, "clique_duplo", 0.6, 0.0))
    t_ab = fim + 0.8; CARGA = 7.0
    P.plano(t_ab, lambda tt, f, a=t_ab: crt(visualizador(tt, a + 0.8, CARGA), f))
    P.trilha.append(("shepard", t_ab, t_ab + 0.8 + CARGA))
    P.sfx.append((t_ab + 0.8 + CARGA * 0.55, "dentes", 0.5, -0.7))
    t_cheia = t_ab + 0.8 + CARGA
    P.mudos.append((t_cheia + 2.6, 0.6, "tudo"))
    t = t_cheia + 3.2
    P.plano(t, lambda tt, f: crt(pil2cv(pasta_a(4)[0]), f))
    P.sfx.append((t + 1.6, "ejetar", 0.8, 0.0)); t += 4.0

    # ---------- FECHO ----------
    ws, fim = voz("fecho", t + 1.4)
    P.plano(t, lambda tt, f, a=t: vigia(tt, "s_encarando", 0, a, f)); P.fita.append((t, fim + 1))
    P.trilha.append(("fecho", t + 0.5, fim + 2.5))
    t_fim = fim + 2.0
    P.plano(t_fim, lambda tt, f, a=t_fim: (rosto_escondido(np.zeros((H, W, 3), np.float32), 130, 360, 220, 0.5)
                                         if a + 0.9 < tt < a + 0.9 + 1 / FPS else np.zeros((H, W, 3), np.float32)))
    P.sfx.append((t_fim + 1.0, "chiado_cortado", 0.5, 0.0))
    return t_fim + 2.6


# ============================== IMAGEM ==============================
def quadro(t, f):
    if t < ABERTURA:
        return E.quadro(t, f)
    ps = P.planos; i = max(k for k, (a, _) in enumerate(ps) if a <= t) if t >= ps[0][0] else 0
    im = ps[i][1](t, f)
    if i > 0 and t < ps[i][0] + FUSAO:
        k = suave((t - ps[i][0]) / FUSAO); im = ps[i - 1][1](t, f) * (1 - k) + im * k
    if ps[0][0] <= t < ps[0][0] + FUSAO:                                     # sai do preto da abertura
        im = im * suave((t - ps[0][0]) / FUSAO)
    return np.clip(im, 0, 1)


def render_trecho(args):
    i0, i1, arq = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-vf", "scale=1440:1080:flags=lanczos,pad=1920:1080:240:0", "-c:v", "libx264",
                          "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(arq)], stdin=subprocess.PIPE)
    for f in range(i0, i1):
        p.stdin.write((quadro(f / FPS, f) * 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return arq


# ============================== SOM ==============================
def pan_st(x, pan):
    if x.ndim == 2: return x
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    return np.stack([x * l * 1.41, x * r * 1.41], 1)


def sfx_audio(nome):
    if nome == "modem":
        n = int(3.5 * SR); tt = np.arange(n) / SR
        dtmf = sum(np.sin(2 * np.pi * fq * tt) for fq in (697, 1209)) * (tt < 0.9) * ((tt * 8) % 1 < 0.6) * 0.15
        hs = (np.sin(2 * np.pi * (1800 + 500 * np.sign(np.sin(2 * np.pi * 11 * tt))) * tt) * 0.12 + SP.bp(rng.normal(0, 1, n).astype(np.float32), 900, 3200) * 0.12) * (tt > 1.0)
        return SP.bp((dtmf + hs).astype(np.float32), 300, 3400) * SP.env(n, 0.02, 0.4)
    if nome == "clique_duplo": return ler(SD / "sons" / "sd-mouse-dupla.wav")
    if nome == "ejetar":
        n = int(0.6 * SR); x = np.zeros(n, np.float32); x[:600] = rng.normal(0, 1, 600) * np.exp(-np.arange(600) / 80)
        d = E.drive_passos(0.6)[:n]; d = np.pad(d, (0, n - len(d))); return SP.pico(x, 1200, 2) + d * 0.6
    if nome == "chiado_cortado":
        x = ler(SPT / "chiado_que_vira_ganido.wav")[:int(1.7 * SR)].copy(); x[-200:] *= np.linspace(1, 0, 200); return x
    return ler(SPT / f"{nome}.wav")


def trilha(dur):
    import orquestra as OQ
    o = OQ.Orquestra(dur + 12); s = OQ.SR
    tema = [("E5", 0.0), ("G5", 0.55), ("B5", 1.1), ("A#5", 1.65)]            # a caixinha de 4 notas (o cachorro)
    for nome, a, b in P.trilha:
        b = b or a + 30
        if nome == "mary15":
            o.cresc("vc", "E2", a, b - a + 1, 0.05, 0.4); o.cresc("cb", "E2", a + 2, b - a, 0.05, 0.3)
            k = a + 2.0
            while k < b - 3:
                for n, d in tema[:3] + [("A5", 1.65)]: o.toque("glock", n, k + d, 0.25, pan=0.1)
                k += 8.0
        elif nome == "coracao":
            k = a
            while k < b:
                o.golpe("bumbo", k, 0.12 + 0.18 * (k - a) / max(1, b - a)); o.golpe("bumbo", k + 0.28, 0.07 + 0.1 * (k - a) / max(1, b - a))
                k += 1.2
        elif nome == "cordas":
            o.cresc("vlns", "F4", a, b - a + 1, 0.02, 0.22, pan=-0.8); o.cresc("vlns", "F#4", a + 0.7, b - a + 0.3, 0.02, 0.18, pan=-0.6)
            o.cresc("cb", "C2", a, b - a + 1, 0.02, 0.25, pan=-0.5)
        elif nome == "fecho":
            k = a + 1.0
            for n, d in tema[:3] + [("A5", 1.65)]: o.toque("glock", n, k + d * 1.6, 0.22)
            o.cresc("vc", "E3", a, b - a, 0.02, 0.12)
    y = o.buf if False else None
    arq = SD / "_trilha_orq.wav"; o.salvar(str(arq), rev=0.38, corte=dur)
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ar", str(SR), "-f", "f32le", "-ac", "2", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(x, np.float32).reshape(-1, 2).copy(); out = np.zeros((int(dur * SR), 2), np.float32); out[:min(len(x), len(out))] = x[:len(out)]
    # o tom de Shepard (sintetizado) no SMILE.JPG carregando
    for nome, a, b in P.trilha:
        if nome != "shepard": continue
        n = int((b - a) * SR); tt = np.arange(n) / SR; y = np.zeros(n, np.float32)
        for oit in range(8):
            fase_oit = (oit + tt / (b - a) * 1.5) % 8                           # sobe 1,5 oitava ao longo da carga
            fq = 40 * 2 ** fase_oit; amp = np.exp(-((fase_oit - 4) / 1.6) ** 2)
            y += np.sin(2 * np.pi * np.cumsum(fq) / SR) * amp
        y = y / np.abs(y).max() * 0.22 * SP.env(n, 1.5, 0.02)
        i = int(a * SR); out[i:i + n] += np.stack([y, y], 1)
    return out


SFX_GANHO = 0.55
FUNDO_GANHO = 0.9


def som(dur):
    n = int(dur * SR); mix = np.zeros((n, 2), np.float32)
    ab = ler(SD / "exemplo_gancho.wav")                                         # a abertura aprovada (com a narração)
    mix[:len(ab), 0] += ab[:n]; mix[:len(ab), 1] += ab[:n]
    # o zumbido da máquina, do fim da abertura até o fim (nunca silêncio)
    z = E.zumbido_crt(n - int(ABERTURA * SR)) * 1.0
    # 29/11 (usuário: "os sons de efeito, discagem, chiado… estão muito altos… cobrem a narração"): zumbido, fita e
    # efeitos vão para um barramento de FUNDO que abaixa ~14 dB sempre que o Vigia fala e volta devagar nas pausas;
    # os efeitos entram a SFX_GANHO do valor antigo.
    fundo = np.zeros((n, 2), np.float32)
    z = z * SP.env(len(z), 1.0, 1.0); fundo[int(ABERTURA * SR):, 0] += z; fundo[int(ABERTURA * SR):, 1] += z
    def faixa(x, a, b, g):
        i, j = int(a * SR), min(n, int(b * SR)); k = j - i
        if k <= 0: return
        y = np.resize(x, k) * SP.env(k, min(1.0, k / SR / 3), min(1.0, k / SR / 3)) * g; fundo[i:j] += y[:, None]
    for a, b in P.fita: faixa(E.fita(int(20 * SR)), a, b, 0.6)
    # sons perturbadores e de cena
    for a, nome, g, pan in P.sfx:
        x = pan_st(sfx_audio(nome) * g * SFX_GANHO, pan); i = int(a * SR); k = min(len(x), n - i)
        if k > 0: fundo[i:i + k] += x[:k]
    # trilha (abaixa um pouco embaixo da voz)
    tr = trilha(dur)
    voz = np.zeros(n, np.float32)
    for a, y in P.voz:
        i = int(a * SR); k = min(len(y), n - i); voz[i:i + k] += y[:k]
    voz = voz / (np.abs(voz).max() + 1e-9) * 0.72
    env = np.abs(voz); env = np.convolve(env, np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    duck = 1 - 0.8 * np.clip(env / 0.05, 0, 1)   # 29/11: a trilha também cobria a voz (era 0,45)
    # fundo: sobe rápido para baixo (0,05 s) e volta devagar (0,6 s), para não "bombear" entre as palavras
    alvo = 1 - 0.8 * np.clip(env / 0.05, 0, 1); dk = np.empty_like(alvo); g_ = 1.0
    a_at, a_rel = np.exp(-1 / (0.05 * SR)), np.exp(-1 / (1.2 * SR))
    for i in range(0, n, 64):
        v = alvo[i:i + 64].min(); c = a_at if v < g_ else a_rel; g_ = v + (g_ - v) * c ** 64; dk[i:i + 64] = g_
    if ABERTURA: dk[:int(ABERTURA * SR)] = 1.0
    # a trilha usa o mesmo abaixamento suave (ataque rápido, volta lenta)
    dk_tr = np.empty_like(duck); g_ = 1.0
    for i in range(0, n, 64):
        v = duck[i:i + 64].min(); c = a_at if v < g_ else a_rel; g_ = v + (g_ - v) * c ** 64; dk_tr[i:i + 64] = g_
    mix += fundo * dk[:, None]
    for a_, d_ in P.fades:   # a trilha desce devagar até sumir
        i, j = int(a_ * SR), int((a_ + d_) * SR); k = min(len(tr), j) - i
        if k > 0:
            tr[i:i + k] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k)))[:, None]; tr[i + k:] *= 0.0 if False else 1.0
            tr[j:j + int(1.0 * SR)] *= 0.0
    if getattr(P, "secoes", None):   # 29/11: o fundo sinistro contínuo (fundo_sinistro.py), por baixo de tudo
        import fundo_sinistro as FS
        tr = tr + FS.compor(dur, P.secoes, ABERTURA, SD)[:len(tr)] * FUNDO_GANHO
    mix += tr * dk_tr[:, None] * 0.45
    mix += voz[:, None]
    if os.environ.get("STEMS"):   # para medir: voz × resto
        import soundfile as _sf; _sf.write(str(SD / "_tr.wav"), (tr * dk_tr[:, None] * 0.45).mean(1), SR); _sf.write(str(SD / "_fundo.wav"), (fundo * dk[:, None]).mean(1), SR); _sf.write(str(SD / "_voz.wav"), voz, SR); _sf.write(str(SD / "_resto.wav"), (mix - voz[:, None]).mean(1), SR)
    # os silêncios (só o zumbido, ou nada)
    for m in P.mudos:
        a, d = m[0], m[1]; i, j = int(a * SR), int((a + d) * SR); f = int(min(0.5, d / 2) * SR)
        alvo = z[i - int(ABERTURA * SR):j - int(ABERTURA * SR)] if m[2:] != ("tudo",) else np.zeros(j - i, np.float32)
        keep = mix[i:j].copy(); mix[i:j] = alvo[:, None] if len(alvo) == j - i else 0
        mix[i:i + f] = keep[:f] * np.linspace(1, 0, f)[:, None] + mix[i:i + f] * np.linspace(0, 1, f)[:, None]
        mix[j - f:j] = mix[j - f:j] * np.linspace(1, 0, f)[:, None] + keep[-f:] * np.linspace(0, 1, f)[:, None]
    mix *= SP.env(n, 0.0, 1.5)[:, None]
    mix = np.clip(mix / max(1.0, np.abs(mix).max() / 0.95), -1, 1)
    arq = SD / "rascunho_som.wav"
    with wave.open(str(arq), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return arq


if __name__ == "__main__":
    DUR = montar_plano()
    print(f"duração {DUR:.1f}s ({int(DUR // 60)}:{int(DUR % 60):02d}), {len(P.planos)} planos", flush=True)
    if "--quadros" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--quadros") + 1].split(",")]
        ims = [cv2.resize((quadro(tt, int(tt * FPS)) * 255).astype(np.uint8), (480, 360)) for tt in ts]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(str(SD / "folha.jpg"), np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); sys.exit()
    json.dump([(a, getattr(fn, "__name__", "")) for a, fn in P.planos], open(SD / "planos.json", "w"))
    wav = som(DUR); print("som ok", flush=True)
    if "--so-som" in sys.argv: sys.exit()
    nq = int(DUR * FPS); partes = 4; passo = nq // partes + 1
    args = [(k * passo, min(nq, (k + 1) * passo), SD / f"_parte{k}.mp4") for k in range(partes)]
    with Pool(partes) as pool:
        feitos = pool.map(render_trecho, args)
    (SD / "_partes.txt").write_text("".join(f"file '{a}'\n" for a in feitos))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(SD / "_partes.txt"), "-i", str(wav),
                    "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", str(SD / "SmileDog_rascunho1.mp4")], check=True)
    print("FIM", SD / "SmileDog_rascunho1.mp4")
