"""Skinwalker — PRÉVIA DO TRATAMENTO (04/12), ~50 s, sem narração: a linguagem do episódio para o usuário aprovar.
Linguagem: "o arquivo do rancho, 1996" — tudo é material ENCONTRADO: câmera de caça infravermelha (fotos em rajada,
cadência travada, flash estourado, carimbo), câmera térmica dos caçadores, fita VHS caseira, câmera de painel.
A criatura NUNCA anda na tela: ela aparece ENTRE uma foto e outra (o quadro vazio, o clique, ela está lá).
Som: o silêncio do deserto é o instrumento — vento, grilos que PARAM de repente, batidas na madeira, o uivo que vira voz.
Uso: python3 previa_tratamento.py → /tmp/claude-0/sk/previa_tratamento.mp4"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parents[2] / "painel" / "ferramentas"))
import terror as T  # noqa

IMG = Path("/tmp/claude-0/sk/imgs"); OUT = Path("/tmp/claude-0/sk"); W, H, FPS = T.W, T.H, T.FPS
ANTON = str(Path(__file__).parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
C = {}


def img(n):
    if n not in C: C[n] = T.carregar(IMG / n)
    return C[n]


def cartela(linhas, fonte=ANTON, tam=(90,), cores=((235, 235, 235),), y0=None):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); fs = [ImageFont.truetype(fonte, t) for t in tam]
    alt = sum(t * 1.15 for t in tam); y = (H - alt) / 2 if y0 is None else y0
    for l, f, c, t in zip(linhas, fs, cores, tam):
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=c); y += t * 1.15
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR).astype(np.float32) / 255


def maquina(s, p):
    """texto de máquina de escrever (monoespaçado), revelado até p"""
    im = np.zeros((H, W, 3), np.float32); n = int(len(s) * min(1, p))
    T.texto(im, s[:n] + ("_" if int(p * 8) % 2 else ""), 160, H // 2, 1.4, (0.85, 0.85, 0.85), 2, False); return im


# ---------------------------------------------------------------- roteiro de planos: (dur, fn(tl, f, t))
def p_abertura(tl, f, t): return T.grao(maquina("ARQUIVO PARTICULAR  /  BACIA DE UINTAH, UTAH  /  OUTUBRO DE 1996", tl / 3.2), f, 0.03)


def p_rancho(tl, f, t):
    im = T.camera(img("S17_rancho_uintah.png"), tl / 5, 1.05, 1.12, (0.5, 0.5), (0.56, 0.5), treme=1.5, t=t)
    return T.caseiro(im, f, t, "OCT 12 1996", "17:42")


def p_luz(tl, f, t):
    im = T.camera(img("S18_luz_sobre_pasto.png"), tl / 4.5, 1.0, 1.25, (0.5, 0.42), (0.49, 0.4))
    return T.vhs(T.vinheta(im * 1.6, 0.5), f, t, 0.8)


QUINTAL = [("S19_vozes_acima.png", (0.48, 0.5)), ("S19_vozes_acima.png", (0.52, 0.52)), ("S19_vozes_acima.png", (0.55, 0.5))]


def rajada(nome, c, tl, f, t, hora, tom="verde"):
    im = T.camera(img(nome), 0, 1.12, 1.12, c)
    return T.trailcam(im, f, t, tom, 1.0, f"10/14/1996 {hora}")


def p_rajada1(tl, f, t):            # 3 fotos, uma por segundo, com um quadro branco do flash entre elas
    k = min(2, int(tl / 1.3)); dentro = tl - k * 1.3
    if dentro < 1 / FPS: return np.ones((H, W, 3), np.float32) * 0.9
    nome, c = QUINTAL[k]; return rajada(nome, c, tl, f, t, f"03:11:{40 + k * 3:02d}")


def p_vazio(tl, f, t):              # a 1ª foto da rajada sai quase preta (flash falhou)… ela JÁ estava lá
    im = T.camera(img("X_criatura_quintal.png"), 0, 1.0, 1.0, (0.5, 0.5))
    luz = np.zeros((H, W), np.float32); cv2.circle(luz, (int(0.18 * W), int(0.07 * H)), 260, 1.0, -1); luz = cv2.GaussianBlur(luz, (0, 0), 120)
    return T.trailcam(im * (0.17 + 0.83 * luz[..., None]), f, t, "verde", 0.0, "10/14/1996 03:12:06")


def p_ela(tl, f, t):                # clique → ela está lá (com quadro de flash)
    if tl < 2 / FPS: return np.ones((H, W, 3), np.float32)
    im = T.camera(img("X_criatura_quintal.png"), 0, 1.0, 1.0, (0.5, 0.5))
    out = T.trailcam(im, f, t, "verde", 1.0, "10/14/1996 03:12:09")
    return T.tremor(out, 3) if tl < 0.4 else out


def p_preto(tl, f, t): return T.grao(np.zeros((H, W, 3), np.float32), f, 0.02)


def p_cozinha(tl, f, t):
    im = T.camera(img("X_cozinha_passagem.png"), tl / 4, 1.0, 1.1, (0.42, 0.45), (0.45, 0.42))
    pisca = 0.75 + 0.25 * (np.sin(t * 13) > -0.7)
    return T.vhs(T.vinheta(im * 0.8 * pisca, 0.6), f, t, 0.9)


def p_cao(tl, f, t):
    im = T.camera(img("X_cao_sob_mesa.png"), tl / 3, 1.15, 1.3, (0.32, 0.6), (0.33, 0.62))
    return T.vhs(T.vinheta(im * 0.85, 0.6), f, t, 0.9)


OLHOS = None


def p_janela(tl, f, t):             # quase preto: só os olhos… e um relâmpago de 3 quadros mostra tudo
    global OLHOS
    fonte = img("X_criatura_palida_janela.png")
    if OLHOS is None:
        e = fonte.shape[1] / 1672; OLHOS = np.zeros(fonte.shape[:2], np.float32)
        for x, y in ((1215, 352), (1012, 448)): cv2.circle(OLHOS, (int(x * e), int(y * e)), int(9 * e), 1.0, -1, cv2.LINE_AA)
        OLHOS = (cv2.GaussianBlur(OLHOS, (0, 0), 6) + cv2.GaussianBlur(OLHOS, (0, 0), 30) * 0.8)[..., None] * np.ones(3, np.float32)
    args = (tl / 4.5, 1.0, 1.12, (0.66, 0.45))
    base = T.camera(fonte, *args)
    if 2.9 < tl < 2.9 + 3 / FPS: out = T.flash_branco(base * 1.3, 0.15)
    else:
        brilho = 0.55 + 0.45 * np.sin(tl * 1.4) if tl < 2.9 else 0.0       # depois do relâmpago os olhos somem
        out = base * 0.06 + T.camera(OLHOS, *args) * np.float32([0.55, 0.85, 1.0]) * brilho
    return T.grao(T.vinheta(out, 0.6), f, 0.05)


def p_termica(tl, f, t):
    im = T.camera(img("S23_criatura_arvore.png"), tl / 5, 1.05, 1.2, (0.62, 0.35), (0.66, 0.3))
    alvo = np.zeros((H, W), np.float32)
    cv2.ellipse(alvo, (int(W * 0.66), int(H * 0.36)), (360, 240), 0, 0, 360, 0.55, -1); alvo = cv2.GaussianBlur(alvo, (0, 0), 50)
    return T.termica(im, f, t, alvo, f"{101.2 + tl * 0.7:.1f}F")


def p_estrada(tl, f, t):
    im = T.camera(img("X_criatura_frente_carro.png"), tl / 3, 1.0, 1.18, (0.45, 0.5), (0.42, 0.45), treme=4, t=t)
    out = T.vhs(im * 1.1, f, t, 1.3)
    T.texto(out, "US-40  02:47 AM", 40, 70, 1.2, (1, 1, 1), 3)
    return T.tremor(out, 5 if tl < 0.6 else 1.5)


def p_titulo(tl, f, t):
    if "tit" not in C: C["tit"] = cartela(["NÃO DIGA", "O NOME."], ANTON, (130, 150), ((235, 235, 235), (200, 20, 20)))
    a = min(1, tl / 0.15) * (1 if tl < 3.2 else max(0, 1 - (tl - 3.2) / 0.8))
    return T.grao(C["tit"] * a, f, 0.03)


PLANOS = [(3.6, p_abertura), (4.6, p_rancho), (4.2, p_luz), (3.9, p_rajada1), (2.6, p_vazio), (2.0, p_ela),
          (2.4, p_preto), (3.4, p_cozinha), (2.6, p_cao), (4.6, p_janela), (5.0, p_termica), (3.0, p_estrada),
          (1.4, p_preto), (4.2, p_titulo)]


def inicios():
    s, out = 0.0, []
    for d, fn in PLANOS: out.append((s, d, fn)); s += d
    return out, s


def som(total, ini):
    t0 = {fn.__name__: s for s, d, fn in ini}
    ela = t0["p_ela"]; F = []
    F.append((0, T.vento(total, 0.9), 0.9))
    F.append((0, T.grilos(ela, para_em=ela - 0.01, densidade=1.2), 1.0))                    # os grilos PARAM no clique
    F.append((0, T.chiado_fita(total, 0.8), 1.0))
    F.append((t0["p_luz"], T.drone(t0["p_titulo"] - t0["p_luz"] + 3, 38, 1.0, 0.25), 1.0))
    for k in range(3): F.append((t0["p_rajada1"] + k * 1.3, T.clique_camera(), 1.0))
    F.append((ela, T.clique_camera(1.3), 1.0)); F.append((ela + 0.05, T.stinger(1.0), 1.0))
    F.append((ela + 2.9, T.batida_madeira(3, 0.6, 1.2), 1.0))
    F.append((t0["p_cao"], T.batimento(7, 62, 0.9), 1.0))
    F.append((t0["p_janela"] + 1.0, T.subida(1.9, 0.9), 1.0)); F.append((t0["p_janela"] + 2.9, T.stinger(0.9), 1.0))
    F.append((t0["p_termica"] + 0.5, T.uivo(4.2, 480, 0.75), 1.0))
    F.append((t0["p_estrada"], T.stinger(1.1), 1.0))
    F.append((t0["p_titulo"], T.batida_madeira(1, 0.6, 1.5), 1.0))
    return T.misturar(total, F)


def main():
    ini, total = inicios(); OUT.mkdir(parents=True, exist_ok=True)
    wav = OUT / "previa_tratamento.wav"; T.salvar_wav(wav, som(total, ini))
    r = T.Render(OUT / "previa_tratamento.mp4", wav); f = 0
    for s, d, fn in ini:
        for k in range(int(round(d * FPS))):
            tl = k / FPS; r.quadro(fn(tl, f, s + tl)); f += 1
    r.fechar(); print("ok", OUT / "previa_tratamento.mp4", round(total, 1), "s")


if __name__ == "__main__":
    main()
