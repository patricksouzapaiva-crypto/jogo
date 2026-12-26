"""Acha a chuva PINTADA numa gravura e separa em duas camadas: a imagem limpa (sem os traços) e os traços.
Assim o motor anima a própria chuva do desenho, com o mesmo ângulo, cor, espessura e comprimento.
  angulo(img) -> graus, positivo = topo do traço para a direita ("/")
  separa(img) -> (limpa, camada BGR dos traços, densidade 0..1, angulo)"""
import cv2, numpy as np, math


def _tophat(g):
    return np.maximum(g - cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((1, 5))), 0)       # traços claros e finos


def angulo(img):
    g = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    th = _tophat(g)
    gx, gy = cv2.Sobel(th, cv2.CV_32F, 1, 0), cv2.Sobel(th, cv2.CV_32F, 0, 1)
    J = lambda a: cv2.GaussianBlur(a, (0, 0), 6)
    jxx, jyy, jxy = J(gx * gx), J(gy * gy), J(gx * gy)
    ori = 0.5 * np.degrees(np.arctan2(2 * jxy, jxx - jyy))
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-3)
    a = ((ori + 180) % 180) - 90
    incl = np.where(a > 0, 90 - a, -90 - a)
    h, e = np.histogram(incl[(coh > 0.6) & (th > 4)], bins=np.arange(-35.5, 36, 1))
    c = (e[:-1] + 0.5).astype(int)
    h[np.abs(c) <= 5] = 0                          # o pico vertical é a arquitetura (postes, ripas), não chuva
    if h.max() < 2000: return None                 # não tem chuva pintada
    return -float(c[h.argmax()])


def _linha(theta, L):
    k = np.zeros((L, L), np.float32); c = L // 2
    dx, dy = math.sin(math.radians(theta)) * c, math.cos(math.radians(theta)) * c
    cv2.line(k, (int(round(c + dx)), int(round(c - dy))), (int(round(c - dx)), int(round(c + dy))), 1, 1, cv2.LINE_AA)
    return k / k.sum()


def separa(img, theta=None):
    theta = angulo(img) if theta is None else theta
    if theta is None: return img.astype(np.float32), None, None, None
    g = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    th = _tophat(g)
    ao = cv2.filter2D(th, -1, _linha(theta, 25))                    # forte só em traço no ângulo da chuva
    outros = np.max([cv2.filter2D(th, -1, _linha(theta + d, 25)) for d in (-35, 35, 90)], axis=0)
    traco = (th > 3) & (ao > 2.2) & (ao > 1.6 * outros)
    fraco = (th > 1.5) & (ao > 1.4) & (ao > 1.4 * outros)          # apaga também as bordas dos traços
    m = cv2.dilate((traco | fraco).astype(np.uint8), np.ones((3, 3)))
    limpa = cv2.inpaint(img.astype(np.uint8), m, 3, cv2.INPAINT_TELEA).astype(np.float32)
    # devolve o grão do papel onde a chuva foi apagada (o inpaint alisa)
    f = img.astype(np.float32); hp = f - cv2.GaussianBlur(f, (0, 0), 1.5)
    sd = hp[m == 0].std(0) if (m == 0).any() else np.array([4, 4, 4])
    gr = np.random.default_rng(1).standard_normal(f.shape).astype(np.float32) * sd * 0.9
    gr = gr - cv2.GaussianBlur(gr, (0, 0), 1.5)
    limpa = limpa + gr * cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1)[..., None]
    camada = np.clip(img.astype(np.float32) - limpa, 0, None) * cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)[..., None]
    dens = cv2.GaussianBlur(traco.astype(np.float32), (0, 0), 45)
    dens = np.clip(dens / (np.percentile(dens, 99) + 1e-6), 0, 1)
    return limpa, camada, dens, theta


def medidas(img, theta=None):
    """estatísticas dos traços pintados: quantos, comprimento, quanto clareiam (BGR), densidade por lugar"""
    limpa, camada, dens, theta = separa(img, theta)
    if theta is None: return None
    g = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    th = _tophat(g)
    ao = cv2.filter2D(th, -1, _linha(theta, 25))
    outros = np.max([cv2.filter2D(th, -1, _linha(theta + d, 25)) for d in (-35, 35, 90)], axis=0)
    traco = ((th > 3) & (ao > 2.2) & (ao > 1.6 * outros)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(traco, 8)
    alt = st[1:, cv2.CC_STAT_HEIGHT].astype(np.float32); area = st[1:, cv2.CC_STAT_AREA]
    ok = (alt >= 8) & (area >= 6)
    comp = alt[ok] / math.cos(math.radians(theta))
    delta = camada[traco > 0].reshape(-1, 3)
    delta = delta[delta.sum(1) > 6]
    return dict(limpa=limpa, dens=dens, theta=theta, n=int(ok.sum()),
                comp=(float(np.percentile(comp, 25)), float(np.percentile(comp, 75))) if ok.any() else (20, 50),
                delta=np.percentile(delta, 80, axis=0) if len(delta) else np.array([30, 30, 30], np.float32))
