"""Skinwalker — PRÉVIA DO TRATAMENTO v3 (04/12), sem narração.
v2 → v3 (usuário): "as piscadas ficaram rápidas demais, nem assusta, não dá tempo de ver; e está óbvio quando vem.
Criar tensão antes, a pessoa tentar ver, e aí a piscada mostrando a criatura tempo suficiente pra assustar, mas rápido
o suficiente pra não entender 100%." Então:
- ANTES: o escuro fica mais tempo (3–4 s), a câmera empurra devagar pro ponto escuro (o olho procura), o vento some,
  o apito do flash carrega e PARA, e o disparo vem depois de uma espera irregular (nunca no mesmo ritmo);
- O FLASH: 1 quadro de estouro + ela visível ~0,4 s enquanto a luz do flash cai, se mexendo, o borrão crescendo
  (T.revela_longo); depois o escuro e a pós-imagem.
---
v2:
Pedido do usuário: o que mais funcionou foi o escuro em que QUASE dá pra ver algo, o flash que mostra a criatura
por um instante e o escuro de volta. Isso vira o artefato central do episódio:
- a criatura NUNCA fica nítida nem na tela por mais de 3 quadros (estouro → ela borrada e arrastada → ela mais fraca);
- depois do flash fica só a pós-imagem no olho, borrada, sumindo;
- ela se move rápido demais: a cada flash está num lugar diferente, cada vez mais perto; quem procura tem que continuar;
- a térmica (a "luz negativa") agora é borrão: uma mancha quente que dá pra adivinhar, nunca pra identificar.
Som: o apito do flash carregando antes de cada disparo (a tensão), o clique, e passos rápidos de quatro indo embora.
Uso: python3 previa_tratamento_v3.py → /tmp/claude-0/sk/previa_tratamento_v3.mp4"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parents[2] / "painel" / "ferramentas"))
import terror as T  # noqa

IMG = Path("/tmp/claude-0/sk/imgs"); OUT = Path("/tmp/claude-0/sk"); W, H, FPS = T.W, T.H, T.FPS
ANTON = str(Path(__file__).parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
C = {}
Q = 1 / FPS


def img(n):
    if n not in C: C[n] = T.carregar(IMG / n)
    return C[n]


def cartela(linhas, tam, cores):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); fs = [ImageFont.truetype(ANTON, t) for t in tam]
    y = (H - sum(t * 1.15 for t in tam)) / 2
    for l, f, c, t in zip(linhas, fs, cores, tam):
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=c); y += t * 1.15
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR).astype(np.float32) / 255


MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def maquina(s, p, y=H // 2, esc=1.4):
    """máquina de escrever com acento (PIL), centralizada, revelada até p"""
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); fo = ImageFont.truetype(MONO, int(30 * esc))
    n = int(len(s) * min(1, p)); x = (W - d.textlength(s, font=fo)) / 2
    d.text((x, y - 20 * esc), s[:n] + ("_" if int(p * 8) % 2 else ""), font=fo, fill=(215, 215, 215))
    return np.asarray(im)[..., ::-1].astype(np.float32) / 255


def tc(im, f, t, hora, flash=0.0): return T.trailcam(im, f, t, "verde", flash, f"10/14/1996 {hora}")


def susto(nome, c, z, tl, t_flash, f, t, hora, ang=0.0, nivel=0.42, dur=0.42, anda=(0, 0), z1=None):
    """v3: escuro longo com a câmera empurrando pro escuro → flash longo (~dur s) → escuro + pós-imagem"""
    z1 = z1 or z * 1.14
    zz = z + (z1 - z) * T.suave(min(tl, t_flash) / t_flash)               # o olho procura: empurra até o disparo
    base = T.camera(img(nome), 0, zz, zz, c)
    dt = tl - t_flash
    if 0 <= dt < dur: return tc(T.revela_longo(base, dt, dur, 3.0, ang, anda), f, t, hora, 1.0)
    respira = 1 + 0.08 * np.sin(tl * 2.1)                                 # o escuro "respira" (ela está ali?)
    escuro = T.quase(base, 9, nivel * respira if dt < 0 else nivel * 0.4)
    if dt >= 0: escuro = escuro + T.pos_imagem(T.revela_longo(base, dur * 0.3, dur, 3.0, ang, anda), dt - dur, 0.6, 0.12)
    return tc(escuro, f, t, hora)


def susto_v2(nome, c, z, tl, t_flash, f, t, hora, ang=0.0, nivel=0.42):
    """o artefato: escuro quase legível → 3 quadros de flash → pós-imagem → escuro"""
    base = T.camera(img(nome), 0, z, z, c)
    k = int((tl - t_flash) / Q)
    if 0 <= k < 3: return tc(T.revela(base, k, ang=ang), f, t, hora, 1.0)
    escuro = T.quase(base, 9, nivel if tl < t_flash else nivel * 0.4)        # depois do flash: ela não está mais lá
    if tl >= t_flash: escuro = escuro + T.pos_imagem(T.revela(base, 1, ang=ang), tl - t_flash - 3 * Q)
    return tc(escuro, f, t, hora)


# ---------------------------------------------------------------- planos
def p_abertura(tl, f, t): return T.grao(maquina("ARQUIVO PARTICULAR  /  BACIA DE UINTAH, UTAH  /  14 DE OUTUBRO DE 1996", tl / 3.0, esc=1.25), f, 0.03)


def p_rancho(tl, f, t):
    im = T.camera(img("S17_rancho_uintah.png"), tl / 4, 1.05, 1.12, (0.5, 0.5), (0.56, 0.5), treme=1.5, t=t)
    return T.caseiro(im, f, t, "OCT 14 1996", "17:42")


def p_cachorros(tl, f, t): return T.grao(maquina("03:12.  OS CACHORROS PARARAM DE LATIR.", tl / 1.6), f, 0.03)


def p_rajada(tl, f, t):              # o dono do rancho saindo com a lanterna (2 fotos)
    k = min(1, int(tl / 1.3)); dentro = tl - k * 1.3
    if dentro < Q: return np.ones((H, W, 3), np.float32) * 0.9
    c = (0.48, 0.5) if k == 0 else (0.53, 0.52)
    return tc(T.camera(img("S19_vozes_acima.png"), 0, 1.12, 1.12, c), f, t, f"03:12:0{1 + k * 2}", 1.0)


T_Q1, T_Q2 = 4.4, 2.9          # esperas diferentes de propósito: o público não acha o ritmo


def p_quase1(tl, f, t): return susto("X_criatura_quintal.png", (0.55, 0.5), 1.0, tl, T_Q1, f, t, "03:12:06", 0, dur=0.46, anda=(-70, 10))


def p_quase2(tl, f, t): return susto("X_criatura_cerca.png", (0.55, 0.45), 1.05, tl, T_Q2, f, t, "03:12:07", 180, dur=0.40, anda=(90, -10))


def p_segundo(tl, f, t):
    s1 = maquina("ENTRE UMA FOTO E OUTRA: UM SEGUNDO.", tl / 1.4, H // 2 - 40)
    if tl > 1.6: s1 = s1 + maquina("ELA JÁ ESTAVA EM OUTRO LUGAR.", (tl - 1.6) / 1.2, H // 2 + 40)
    return T.grao(s1, f, 0.03)


def p_lanterna(tl, f, t):            # ele procura com a lanterna; ela cruza o facho por 2 quadros; ele continua procurando
    x = 0.5 + 0.30 * np.sin(tl * 0.9) + 0.03 * np.sin(tl * 7.3); y = 0.58 + 0.04 * np.sin(tl * 1.7)
    if tl > 4.05: x += 0.05 * np.sin(tl * 19); y += 0.03 * np.sin(tl * 23)       # depois de vê-la: a mão treme
    base = T.camera(img("S21_pasto_vazio.png"), 0, 1.15, 1.15, (0.5, 0.5), treme=3, t=t)
    base = base * np.float32([1.0, 0.95, 0.85])
    if 3.7 <= tl < 4.05:                                                     # ela no facho ~0,35 s, atravessando
        p = (tl - 3.7) / 0.35
        base = T.camera(img("X_criatura_recua.png"), 0, 1.3, 1.3, (0.42 + 0.16 * p, 0.52))
        base = T.arrasto(cv2.GaussianBlur(base, (0, 0), 2.0), int(10 + 35 * p), 0) * 1.4
        x, y = 0.5 - 0.03 * p, 0.55
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - x * W) / W) ** 2 + ((yy - y * H) / W) ** 2)
    raio = 0.26 if 3.7 <= tl < 4.05 else 0.17                                 # o facho pega ela inteira
    facho = np.clip(1 - d / raio, 0, 1) ** 1.5 * 1.5 + 0.03
    out = base * facho[..., None]
    return T.grao(T.vhs(T.vinheta(out, 0.4), f, t, 0.6), f, 0.04)


def p_termica(tl, f, t):             # a "luz negativa" borrada: uma mancha quente que sai do quadro rápido demais
    cx = 0.64 if tl < 2.3 else 0.64 - (tl - 2.3) * 0.55                          # a câmera tenta seguir… e perde
    im = T.camera(img("S23_criatura_arvore.png"), 0, 1.15, 1.15, (min(0.64, max(0.2, cx)), 0.36), treme=4, t=t)
    if tl > 2.3: im = T.arrasto(im, 50, 0)
    peq = cv2.resize(im, (W // 26, H // 26), interpolation=cv2.INTER_AREA)       # resolução de câmera térmica velha
    im = cv2.GaussianBlur(cv2.resize(peq, (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 18)
    return T.termica(im, f, t, None, f"{101.2 + tl * 1.4:.1f}F")


def p_janela(tl, f, t):              # os olhos no escuro; o relâmpago (2 quadros, borrado) e ela some
    fonte = img("X_criatura_palida_janela.png")
    if "olhos" not in C:
        e = fonte.shape[1] / 1672; o = np.zeros(fonte.shape[:2], np.float32)
        for x, y in ((1215, 352), (1012, 448)): cv2.circle(o, (int(x * e), int(y * e)), int(9 * e), 1.0, -1, cv2.LINE_AA)
        C["olhos"] = (cv2.GaussianBlur(o, (0, 0), 6) + cv2.GaussianBlur(o, (0, 0), 30) * 0.8)[..., None] * np.ones(3, np.float32)
    args = (tl / 4.5, 1.0, 1.12, (0.66, 0.45)); base = T.camera(fonte, *args)
    if 2.9 <= tl < 3.25: out = T.revela_longo(base, tl - 2.9, 0.35, 4.0, 90, (0, 25))
    else:
        brilho = 0.55 + 0.45 * np.sin(tl * 1.4) if tl < 2.9 else 0.0
        out = T.quase(base, 8, 0.16) + T.camera(C["olhos"], *args) * np.float32([0.55, 0.85, 1.0]) * brilho
        if tl >= 2.9: out = T.quase(base, 6, 0.03) + T.pos_imagem(T.revela_longo(base, 0.1, 0.35, 4.0, 90), tl - 3.25)
    return T.grao(T.vinheta(out, 0.6), f, 0.05)


def p_cao(tl, f, t):
    im = T.camera(img("X_cao_sob_mesa.png"), tl / 3, 1.15, 1.3, (0.32, 0.6), (0.33, 0.62))
    return T.vhs(T.vinheta(im * 0.75, 0.6), f, t, 0.9)


ESTROBO = [(1.0, "X_criatura_quintal.png", (0.58, 0.5), 1.0, "03:14:21", 0.36), (2.1, "X_criatura_cerca.png", (0.55, 0.42), 1.25, "03:14:22", 0.36),
           (2.7, "X_criatura_frente_carro.png", (0.42, 0.45), 1.5, "03:14:23", 0.36), (4.6, "X_rosto_criatura_janela.png", (0.7, 0.4), 2.2, "03:14:26", 0.5)]


def p_estrobo(tl, f, t):             # a câmera dispara sozinha, uma vez por segundo: a cada foto ela está mais perto
    for k, (s, nome, c, z, hora, dur) in enumerate(ESTROBO):
        prox = ESTROBO[k + 1][0] if k + 1 < len(ESTROBO) else 99
        if s <= tl < prox:
            base = T.camera(img(nome), 0, z, z, c); dt = tl - s
            if dt < dur: return tc(T.revela_longo(base, dt, dur, 3.0 + k * 0.5, 0, (40 * (-1) ** k, 0)), f, t, hora, 1.0)
            return tc(T.pos_imagem(T.revela_longo(base, dur * 0.3, dur, 3.0), dt - dur, 0.6, 0.12), f, t, hora)
    return tc(np.zeros((H, W, 3), np.float32), f, t, "03:14:20")


def p_preto(tl, f, t): return T.grao(np.zeros((H, W, 3), np.float32), f, 0.02)


def p_titulo(tl, f, t):
    if "tit" not in C: C["tit"] = cartela(["NÃO DIGA", "O NOME."], (130, 150), ((235, 235, 235), (200, 20, 20)))
    a = min(1, tl / 0.15) * (1 if tl < 3.0 else max(0, 1 - (tl - 3.0) / 0.8))
    return T.grao(C["tit"] * a, f, 0.03)


PLANOS = [(3.4, p_abertura), (3.4, p_rancho), (2.6, p_cachorros), (2.6, p_rajada), (6.0, p_quase1), (4.4, p_quase2),
          (3.4, p_segundo), (6.0, p_lanterna), (4.2, p_termica), (4.6, p_janela), (2.4, p_cao), (5.6, p_estrobo),
          (1.4, p_preto), (3.8, p_titulo)]


def inicios():
    s, out = 0.0, []
    for d, fn in PLANOS: out.append((s, d, fn)); s += d
    return out, s


def flash_som(F, t_disparo, forca=1.0, passos=True, espera=1.1):
    """o apito carrega e PARA; depois uma espera em silêncio; só então o disparo"""
    F.append((t_disparo - espera - 0.75, T.carga_flash(0.75, forca), 1.0)); F.append((t_disparo, T.clique_camera(1.2), 1.0))
    F.append((t_disparo + 0.02, T.stinger(0.55 * forca), 1.0))
    if passos: F.append((t_disparo + 0.25, T.passos_rapidos(7, 0.085, 0.9), 1.0))


def som(total, ini):
    t0 = {fn.__name__: s for s, d, fn in ini}; F = []
    F.append((0, T.vento(total, 0.9), 0.9)); F.append((0, T.chiado_fita(total, 0.8), 1.0))
    F.append((0, T.grilos(t0["p_cachorros"] + 0.1, para_em=t0["p_cachorros"], densidade=1.2), 1.0))
    F.append((t0["p_cachorros"], T.drone(total - t0["p_cachorros"], 38, 1.0, 0.3), 1.0))
    for k in range(2): F.append((t0["p_rajada"] + k * 1.3, T.clique_camera(), 1.0))
    flash_som(F, t0["p_quase1"] + T_Q1, espera=1.6); flash_som(F, t0["p_quase2"] + T_Q2, 1.1, espera=0.7)
    F.append((t0["p_quase1"] + 1.2, T.batimento(T_Q1 - 1.2, 64, 0.8), 1.0))
    F.append((t0["p_lanterna"], T.respiracao(6.0, 1.5, 1.2), 1.0))
    F.append((t0["p_lanterna"] + 3.7, T.stinger(0.6), 1.0)); F.append((t0["p_lanterna"] + 3.8, T.passos_rapidos(8, 0.075, 1.1), 1.0))
    F.append((t0["p_lanterna"] + 3.9, T.batimento(6, 96, 0.9), 1.0))
    F.append((t0["p_termica"] + 0.4, T.uivo(3.6, 480, 0.75), 1.0))
    F.append((t0["p_janela"] + 1.0, T.subida(1.9, 0.9), 1.0)); F.append((t0["p_janela"] + 2.9, T.stinger(0.9), 1.0))
    for k, (s, *_r) in enumerate(ESTROBO): flash_som(F, t0["p_estrobo"] + s, 0.8 + 0.25 * k, passos=False, espera=(0.2, 0.15, 0.1, 1.2)[k])
    F.append((t0["p_titulo"], T.batida_madeira(1, 0.6, 1.5), 1.0))
    x = T.misturar(total, F)
    for nome, tf in (("p_quase1", T_Q1), ("p_quase2", T_Q2)):              # o vento some antes do disparo: só o silêncio
        a, b = int((t0[nome] + tf - 1.4) * T.SR), int((t0[nome] + tf) * T.SR)
        x[a:b] *= np.linspace(1.0, 0.25, b - a)
    return x


def main():
    ini, total = inicios(); OUT.mkdir(parents=True, exist_ok=True)
    wav = OUT / "previa_tratamento_v3.wav"; T.salvar_wav(wav, som(total, ini))
    r = T.Render(OUT / "previa_tratamento_v3.mp4", wav); f = 0
    for s, d, fn in ini:
        for k in range(int(round(d * FPS))):
            tl = k / FPS; r.quadro(fn(tl, f, s + tl)); f += 1
    r.fechar(); print("ok", OUT / "previa_tratamento_v3.mp4", round(total, 1), "s")


if __name__ == "__main__":
    main()
