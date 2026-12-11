"""Papel cortado (11/12). Usuário: "subir o nível… no estilo de papel cortado, onde eu gero a cena toda de fundo, e os
personagens e alguns objetos, e você cria a animação… bem feito e bem fluido, não quero mãos aparecendo, quero que
pareça mesmo um filme nesse estilo" (referência: colagem/papel recortado em camadas, stop-motion).

Peças:
  recortar(img)            → RGBA (rembg/bria; o fundo do personagem pode ser qualquer cor lisa)
  peca(rgba, ...)          → a figura vira papel: cores impressas (posterizadas), fibra do papel, BORDA BRANCA recortada
                             à tesoura (irregular, cada peça com a sua), sem tocar o desenho
  fundo_papel(img)         → o cenário também é papel impresso (fibra, um pouco de cor chapada, vinheta)
  folha_neblina / chuva    → camadas de papel de seda e tiras finas que correm na frente
  Palco                    → compõe camadas com SOMBRA PROJETADA (a distância da folha ao fundo), câmera que anda
                             em degraus e o "boil" (cada quadro a peça treme meio pixel, como na mesa de animação)
Tempo: tudo é calculado a 12 qps (animação "em 2") e cada quadro é repetido para dar 24 qps."""
import numpy as np, cv2
from PIL import Image

FPS_ANIM = 12


def _ruido(h, w, escala, seed):
    r = np.random.default_rng(seed); g = r.standard_normal((max(2, h // escala + 2), max(2, w // escala + 2))).astype(np.float32)
    return cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)


def textura(h, w, seed=0):
    """fibra de papel: manchas largas + grão fino + fibras compridas, em torno de 1.0 (multiplica a cor)"""
    r = np.random.default_rng(seed)
    t = _ruido(h, w, 180, seed) * 0.035 + _ruido(h, w, 40, seed + 1) * 0.025 + r.standard_normal((h, w)).astype(np.float32) * 0.018
    fib = np.zeros((h, w), np.float32)
    for _ in range(int(h * w / 2500)):
        x, y = r.integers(0, w), r.integers(0, h); a = r.uniform(0, np.pi); L = r.uniform(8, 40)
        cv2.line(fib, (int(x), int(y)), (int(x + L * np.cos(a)), int(y + L * np.sin(a))), float(r.uniform(0.3, 1)), 1, cv2.LINE_AA)
    t += cv2.GaussianBlur(fib, (0, 0), 0.6) * 0.05
    return 1.0 + t


def impresso(rgb, niveis=18, forca=0.55):
    """cor de papel impresso: um pouco chapada (posterização suave), sem detalhe de foto miúdo"""
    x = rgb.astype(np.float32)
    lisa = cv2.bilateralFilter(rgb, 9, 40, 7).astype(np.float32)
    post = np.round(lisa / 255 * niveis) / niveis * 255
    return np.clip(x * (1 - forca) + (lisa * 0.4 + post * 0.6) * forca, 0, 255)


def recortar(img_rgb, modelo="bria-rmbg"):
    from rembg import remove, new_session
    return np.array(remove(Image.fromarray(img_rgb), session=new_session(modelo)))


def borda_tesoura(alpha, largura, seed):
    """a silhueta cortada com tesoura: o alfa engordado 'largura' px, contorno levemente irregular, com quinas"""
    a = (alpha > 127).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * largura + 1, 2 * largura + 1))
    g = cv2.dilate(a, k).astype(np.float32) / 255
    # simplifica o contorno (a tesoura não segue cada fio de cabelo) e dá a irregularidade
    g = cv2.GaussianBlur(g, (0, 0), largura * 0.6)
    n = _ruido(*alpha.shape, max(6, largura * 2), seed) * 0.12
    m = ((g + n) > 0.5).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 0.7)


def peca(rgba, borda=7, cor_borda=(236, 228, 210), seed=0, niveis=18, luz=(1.0, 1.0, 1.0)):
    """figura recortada → peça de papel RGBA float (0–1): desenho impresso + borda branca + fibra; 'luz' tinge a peça
    inteira (a borda branca também) para ela morar na cena (noite azulada, vela alaranjada)"""
    rgb, al = rgba[..., :3], rgba[..., 3]
    pad = borda * 3; rgb = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_REPLICATE); al = cv2.copyMakeBorder(al, pad, pad, pad, pad, cv2.BORDER_CONSTANT, 0)
    corpo = cv2.GaussianBlur((al > 127).astype(np.float32), (0, 0), 0.6)
    fora = borda_tesoura(al, borda, seed)
    h, w = al.shape; tx = textura(h, w, seed + 7)
    cor = impresso(rgb, niveis) / 255
    papel = np.ones_like(cor) * np.array(cor_borda, np.float32) / 255
    out = cor * corpo[..., None] + papel * (1 - corpo[..., None])
    out = out * tx[..., None] * np.array(luz, np.float32)
    # a borda do papel pega um pouco de sombra própria (espessura da folha)
    aresta = np.clip(fora - cv2.erode(fora, np.ones((3, 3), np.uint8)), 0, 1)
    out *= (1 - aresta[..., None] * 0.35)
    return np.dstack([np.clip(out, 0, 1), np.clip(np.maximum(fora, corpo), 0, 1)]).astype(np.float32)


def fundo_papel(rgb, seed=0, niveis=22, vinheta=0.35):
    h, w = rgb.shape[:2]; cor = impresso(rgb, niveis, 0.5) / 255 * textura(h, w, seed)[..., None]
    yy, xx = np.mgrid[0:h, 0:w]; d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    return np.clip(cor * (1 - vinheta * np.clip(d - 0.55, 0, 1))[..., None], 0, 1).astype(np.float32)


def folha_neblina(w, h, seed, cor=(0.62, 0.66, 0.72), opac=0.22):
    """papel de seda rasgado: uma faixa larga com borda rasgada em cima, translúcida, com fibra"""
    r = np.random.default_rng(seed); out = np.zeros((h, w, 4), np.float32)
    xs = np.arange(w); topo = h * 0.35 + _ruido(1, w, 90, seed)[0] * h * 0.08 + _ruido(1, w, 12, seed + 3)[0] * 6
    yy = np.arange(h)[:, None]; m = (yy > topo[None, :]).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 1.2) * (0.75 + 0.25 * _ruido(h, w, 60, seed + 5).clip(-1, 1))
    out[..., :3] = np.array(cor, np.float32) * textura(h, w, seed + 9)[..., None]; out[..., 3] = np.clip(m * opac, 0, 1)
    return out


def chuva(w, h, seed, n=420, cor=0.85, opac=0.22, ang=0.18, comp=(18, 42)):
    """tiras finas de papel vegetal (um quadro de chuva; troque o seed a cada quadro de 12 qps)"""
    r = np.random.default_rng(seed); a = np.zeros((h, w), np.float32)
    for _ in range(n):
        x, y = r.uniform(-50, w), r.uniform(-50, h); L = r.uniform(*comp)
        cv2.line(a, (int(x), int(y)), (int(x + L * ang), int(y + L)), float(r.uniform(0.4, 1)), 1, cv2.LINE_AA)
    out = np.zeros((h, w, 4), np.float32); out[..., :3] = cor; out[..., 3] = a * opac
    return out


def transformar(img, escala, ang, cx, cy, W, H):
    """coloca a peça (RGBA float) com o ponto (0.5, 1.0) da peça — o pé — em (cx, cy), escala e rotação em graus"""
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h), ang, escala); M[0, 2] += cx - w / 2; M[1, 2] += cy - h
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def sobre(base, cam, sombra=None):
    """compõe a camada RGBA sobre a base RGB; sombra = (dx, dy, desfoque, força) projetada antes"""
    if sombra:
        dx, dy, bl, k = sombra
        s = cv2.GaussianBlur(cam[..., 3], (0, 0), bl); s = np.roll(np.roll(s, int(dy), 0), int(dx), 1)
        base = base * (1 - s[..., None] * k)
    a = cam[..., 3:4]
    return base * (1 - a) + cam[..., :3] * a


def boil(t_anim, seed, amp=0.6):
    """o tremor de mesa de animação: muda só a cada quadro de 12 qps"""
    r = np.random.default_rng(seed * 100003 + int(t_anim)); return r.uniform(-amp, amp, 2)


# ───────────── variante TERROR (11/12): "não quero perder o ar de terror… usar só o estilo, adaptar" ─────────────
# Em vez da colagem alegre (borda branca, letras coloridas): teatro de sombras de papel. Figuras quase pretas recortadas
# em cartão escuro, só uma linha de luz quente do lado do lampião; borda RASGADA (fibra clara de 1 px onde o papel
# rasgou, não contorno branco); cenário em papel velho manchado, frio e escuro; luz que treme e projeta a sombra das
# figuras na parede; poeira e risco de película; ritmo de quadros irregular (às vezes segura um quadro a mais).

def borda_rasgada(alpha, seed, largura=3):
    """contorno de papel rasgado: alfa recortado com dente irregular fino + a franja de fibra (máscara da franja)"""
    a = cv2.GaussianBlur((alpha > 127).astype(np.float32), (0, 0), 2.2)
    faixa = ((a > 0.04) & (a < 0.96)).astype(np.float32)               # o dente só existe na beirada, nunca no meio
    n = (_ruido(*alpha.shape, 6, seed) * 0.16 + _ruido(*alpha.shape, 3, seed + 1) * 0.08) * faixa
    corte = ((a + n) > 0.5).astype(np.float32)
    corte = cv2.morphologyEx(corte, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    k = np.ones((2 * largura + 1, 2 * largura + 1), np.uint8)
    franja = np.clip(corte - cv2.erode(corte, k), 0, 1) * (_ruido(*alpha.shape, 4, seed + 2) > 0.1)
    return cv2.GaussianBlur(corte, (0, 0), 0.5), cv2.GaussianBlur(franja.astype(np.float32), (0, 0), 0.6)


def tapar_furos(al, area_max=0.004):
    """um recorte de cartão não tem fiapos por dentro: fecha frestas finas e furos pequenos (sobram os vãos grandes)"""
    m = cv2.morphologyEx((al > 127).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    cont, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    lim = area_max * m.size
    for i, c in enumerate(cont):
        if hier is not None and hier[0][i][3] >= 0 and cv2.contourArea(c) < lim: cv2.drawContours(m, [c], -1, 1, -1)
    return (m * 255).astype(np.uint8)


def peca_sombra(rgba, seed=0, luz_dir=(-1.0, -0.6), cor_luz=(1.0, 0.62, 0.30), escuro=0.035, detalhe=0.07, frio=(0.70, 0.78, 1.0)):
    """figura → recorte de cartão escuro (quase silhueta): guarda um fio do desenho, uma linha de luz quente no lado
    virado para a luz (luz_dir = direção de onde a luz vem, em x,y) e a franja do rasgo"""
    rgb, al = rgba[..., :3], rgba[..., 3]
    pad = 12; rgb = cv2.copyMakeBorder(rgb, pad, pad, pad, pad, cv2.BORDER_REPLICATE); al = cv2.copyMakeBorder(al, pad, pad, pad, pad, cv2.BORDER_CONSTANT, 0)
    al = tapar_furos(al)
    corte, franja = borda_rasgada(al, seed)
    h, w = al.shape; tx = textura(h, w, seed + 7)
    lum = cv2.cvtColor(impresso(rgb, 10, 0.7).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    base = (escuro + detalhe * lum)[..., None] * np.array(frio, np.float32)
    # linha de luz: o alfa deslocado contra a luz; o que sobra na borda do lado da luz acende
    dx, dy = luz_dir; dsl = np.float32([[1, 0, -dx * 6], [0, 1, -dy * 6]])
    sombra_int = cv2.warpAffine(corte, dsl, (w, h))
    rim = np.clip(corte - sombra_int, 0, 1); rim = cv2.GaussianBlur(rim, (0, 0), 1.6) * corte
    out = base + rim[..., None] * np.array(cor_luz, np.float32) * (0.35 + 0.65 * lum[..., None])
    out = out * tx[..., None] + franja[..., None] * 0.025         # fibra clara onde o papel rasgou
    return np.dstack([np.clip(out, 0, 1), corte]).astype(np.float32)


def fundo_velho(rgb, seed=0, frio=(0.62, 0.72, 0.92), sat=0.35, escuro=0.62, vinheta=0.85):
    """cenário em papel velho: cor quase apagada e fria (o quente do lampião sobrevive), manchas de umidade (foxing),
    vinheta pesada"""
    h, w = rgb.shape[:2]; c = impresso(rgb, 14, 0.6) / 255
    g = c.mean(2, keepdims=True); quente = np.clip((c[..., :1] - c[..., 2:3]) * 3, 0, 1)   # onde o lampião pinta
    s = sat + 0.55 * quente
    c = g * (1 - s) + c * s
    c = c * (np.array(frio, np.float32) * (1 - quente) + quente) * escuro
    c *= textura(h, w, seed)[..., None]
    r = np.random.default_rng(seed); mancha = np.zeros((h, w), np.float32)
    for _ in range(26):                                                # manchas de umidade, mais nas beiradas
        x, y = r.uniform(0, w), r.uniform(0, h); rr = r.uniform(8, 60)
        if abs(x - w / 2) < w * 0.25 and r.random() < 0.7: continue
        cv2.circle(mancha, (int(x), int(y)), int(rr), float(r.uniform(0.3, 1)), -1)
    mancha = cv2.GaussianBlur(mancha, (0, 0), 14) * (0.6 + 0.4 * _ruido(h, w, 20, seed + 4))
    c = c * (1 - 0.35 * mancha[..., None]) + np.array([0.20, 0.15, 0.08], np.float32) * 0.25 * mancha[..., None]
    yy, xx = np.mgrid[0:h, 0:w]; d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    return np.clip(c * (1 - vinheta * np.clip(d - 0.35, 0, 1) ** 1.3)[..., None], 0, 1).astype(np.float32)


def fumaça(w, h, seed, cor=(0.10, 0.11, 0.13), opac=0.55):
    """neblina escura de papel de seda (cinza-chumbo, não branca): faixa rasgada em cima"""
    f = folha_neblina(w, h, seed, cor=cor, opac=opac)
    f[..., 3] = cv2.GaussianBlur(f[..., 3], (0, 0), 30) * np.linspace(0.3, 1, h, dtype=np.float32)[:, None]   # sem "serra"
    return f


def pelicula(h, w, n, seed=0):
    """poeira e risco de película de um quadro (somar/multiplicar): retorna (claro, escuro) em 0–1"""
    r = np.random.default_rng(seed * 7919 + n); cl = np.zeros((h, w), np.float32); es = np.zeros((h, w), np.float32)
    for _ in range(int(r.integers(2, 9))):
        cv2.circle(es if r.random() < 0.6 else cl, (int(r.uniform(0, w)), int(r.uniform(0, h))), int(r.uniform(1, 4)), float(r.uniform(0.3, 0.9)), -1)
    if r.random() < 0.18:                                               # risco vertical que dura um quadro
        x = int(r.uniform(0, w)); cv2.line(cl, (x, 0), (x + int(r.uniform(-20, 20)), h), 0.35, 1, cv2.LINE_AA)
    return cv2.GaussianBlur(cl, (0, 0), 0.8), cv2.GaussianBlur(es, (0, 0), 0.8)


def lampiao(t, seed=0):
    """brilho do lampião: respiração lenta + engasgos raros (a chama quase apaga e volta)"""
    r = np.random.default_rng(seed * 31 + int(t * FPS_ANIM))
    v = 1.0 + 0.06 * np.sin(t * 7.3) + 0.05 * np.sin(t * 13.1 + 1) + 0.05 * r.standard_normal()
    return float(v)
