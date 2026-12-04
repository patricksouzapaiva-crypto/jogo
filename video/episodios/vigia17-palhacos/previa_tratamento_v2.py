"""Palhaços — PRÉVIA DO TRATAMENTO v2 (04/12): mais estranho, mais incômodo.
Pedido: "explorar ao máximo a estranheza dos palhaços"; manter a música errada que tenta parecer certa e as falhas.
v1 → v2: o sorriso CRESCE devagar além do possível (P02, a tela de 1928, o subliminar, a porta); rostos escondidos no
escuro de cada cenário (a janela do camarim, a janela da cozinha, o buraco do alçapão) e olhos na grade do aquecedor;
na festa ele INCLINA a cabeça devagar demais; tudo dessaturado e doente, só o vermelho vivo (nariz, boca, balão);
a imagem ENGASGA (volta e repete) junto com a música, que risca no mesmo ponto; buzina de palhaço lenta demais.
---
v1 (04/12), ~50 s, sem narração: a linguagem do episódio para o usuário aprovar.
Linguagem: "a festa que nunca acabou" — cada época tem a sua película, e o palhaço atravessa todas:
  1823 filme mudo (sépia, cintilação, riscos, projetor, íris) → 1928 a tela do cinema → 1978 fita caseira de Natal
  (cores quentes, data laranja, caixinha de música que desafina, desacelera e PARA) → festa de aniversário (órgão de
  parque derretendo) → 2016 câmera de segurança (cinza, 8 quadros por segundo, ele mais perto a cada salto).
Regra: o rosto do palhaço nunca fica nítido nem mais que meio segundo; o que assusta é o que MUDOU no quadro.
Uso: python3 previa_tratamento_v2.py → /tmp/claude-0/pa/previa_tratamento_v2.mp4"""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parents[2] / "painel" / "ferramentas"))
import terror as T  # noqa

IMG = Path("/tmp/claude-0/pa/imgs"); OUT = Path("/tmp/claude-0/pa"); W, H, FPS = T.W, T.H, T.FPS
ANTON = str(Path(__file__).parents[2] / "painel" / "fontes" / "Anton-400-latin.ttf")
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
C = {}


def img(n):
    if n not in C: C[n] = T.carregar(IMG / n)
    return C[n]


def cartela(linhas, fonte=ANTON, tam=(90,), cores=((235, 235, 235),), moldura=False):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); fs = [ImageFont.truetype(fonte, t) for t in tam]
    y = (H - sum(t * 1.2 for t in tam)) / 2
    if moldura:
        for k, m in ((6, 90), (2, 112)): d.rectangle([m * 2, m, W - m * 2, H - m], outline=(215, 215, 215), width=k)
    for l, f, c, t in zip(linhas, fs, cores, tam):
        d.text(((W - d.textlength(l, font=f)) / 2, y), l, font=f, fill=c); y += t * 1.2
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR).astype(np.float32) / 255


def borrar_rosto(im, forca):
    """tratamento de rosto: nunca nítido (desfoque + contraste esmagado)"""
    b = cv2.GaussianBlur(im, (0, 0), forca); return np.clip((b - 0.06) * 1.25, 0, 1)


def vermelho(im, a=1.0): return im * (1 - a) + T.so_vermelho(im) * a


def rosto():
    """o rosto do palhaço da porta, recortado, para esconder no escuro dos cenários"""
    if "rosto" not in C:
        s = img("X_palhaco_vao_porta.png"); h, w = s.shape[:2]; C["rosto"] = s[int(0.04 * h):int(0.34 * h), int(0.66 * w):int(0.82 * w)]
    return C["rosto"]


def corpo():
    if "corpo" not in C:
        s = img("X_palhaco_vao_porta.png"); h, w = s.shape[:2]; C["corpo"] = s[int(0.03 * h):int(0.95 * h), int(0.62 * w):int(0.86 * w)]
    return C["corpo"]


def olhos_em(fonte, pts, raio):
    m = np.zeros(fonte.shape[:2], np.float32); h, w = m.shape
    for x, y in pts: cv2.circle(m, (int(x * w), int(y * h)), int(raio * w), 1.0, -1, cv2.LINE_AA)
    return ((cv2.GaussianBlur(m, (0, 0), raio * w * 0.6) + cv2.GaussianBlur(m, (0, 0), raio * w * 3) * 0.7)[..., None] * np.ones(3, np.float32))


# a imagem engasga nestes pontos (t absoluto, volta, vezes) — a música risca nos MESMOS pontos
FALHAS = [(10.6, 0.25, 3), (14.4, 0.17, 4), (20.8, 0.30, 2), (35.2, 0.21, 4)]


# ---------------------------------------------------------------- planos: (dur, fn(tl, f, t))
def p_intertitulo(tl, f, t):
    if "int" not in C: C["int"] = cartela(["LONDRES,", "INVERNO DE 1823."], SERIF, (96, 96), ((230, 230, 230),) * 2, True)
    a = min(1, tl / 0.4); return T.mudo(C["int"] * a, f, t)


def p_camarim(tl, f, t):
    src = T.colar(img("P10.png"), rosto(), (0.79, 0.2), 0.28, min(0.75, tl / 4), 3.0, modo="normal")   # alguém olha pela janela
    return T.mudo(T.camera(src, tl / 4.5, 1.02, 1.14, (0.45, 0.5), (0.6, 0.45)), f, t)


def p_maquiagem(tl, f, t):          # o sorriso pintado, empurrando até só sobrar a boca; íris fecha
    src = T.sorriso(img("P02.png"), (0.47, 0.42), (0.30, 0.15), 0.55 * T.suave(tl / 4.0))   # o sorriso alarga além do rosto
    im = T.mudo(T.camera(src, tl / 4.2, 1.0, 1.45, (0.5, 0.5), (0.47, 0.48)), f, t)
    return T.iris(im, max(0, (tl - 3.2) / 1.0))


def p_cinema(tl, f, t):             # 1928: a plateia olha; a tela sorri
    src = T.sorriso(img("X_sorriso_tela_1928.png"), (0.575, 0.2), (0.19, 0.11), 0.7 * T.suave(tl / 3.6))
    im = T.camera(src, tl / 4, 1.0, 1.35, (0.5, 0.5), (0.62, 0.3))
    return T.mudo(im * (0.8 + 0.4 * (np.sin(t * 31) > 0.6)), f, t, 1.4)


def p_fita(tl, f, t):               # entrada da fita: chiado + azul de VHS
    if tl < 0.5: return T.vhs(np.ones((H, W, 3), np.float32) * np.float32([0.6, 0.15, 0.05]), f, t, 1.5)
    return T.vhs(T.grao(np.zeros((H, W, 3), np.float32), f, 0.25), f, t, 2.0, tracking=int(tl * 500) % H)


def p_cafe(tl, f, t):               # Natal de 1978. Duas canecas comuns… num corte de 3 quadros elas já sorriem
    troca = 2.6 < tl < 2.6 + 3 / FPS or tl > 4.4
    nome = "X_cafe_natal_canecas.png" if troca else "P27.png"
    src = img(nome)
    if troca: src = T.colar(src, rosto(), (0.2, 0.25), 0.27, min(0.7, max(0, tl - 2.6) / 2.5), 2.5, modo="normal")  # lá fora, na neve
    im = T.camera(src, tl / 5.2, 1.04, 1.12, (0.42, 0.62), (0.4, 0.66), treme=2.0, t=t)
    return T.caseiro(vermelho(im, 0.45), f, t, "DEC 22 1978", "19:06")


def p_ventilacao(tl, f, t):         # a grade do aquecedor no banheiro: o ar quente sopra… de dentro
    src = img("P26.png"); args = (tl / 4.6, 1.05, 1.42, (0.5, 0.5), (0.52, 0.52))
    im = T.camera(src, *args, treme=1.0, t=t) * 0.8
    if "olhos_vent" not in C: C["olhos_vent"] = olhos_em(src, ((0.47, 0.53), (0.565, 0.53)), 0.006)
    acesos = min(1, max(0, (tl - 1.8) / 1.2)) * (0 if 3.4 < tl < 3.55 else 1)            # acendem… e piscam uma vez
    im = im * (1 - 0.35 * acesos) + T.camera(C["olhos_vent"], *args, treme=1.0, t=t) * np.float32([0.35, 0.85, 1.0]) * acesos
    return T.caseiro(T.vinheta(vermelho(im, 0.5), 0.7), f, t, "DEC 22 1978", "23:51")


def p_silencio(tl, f, t): return T.grao(np.zeros((H, W, 3), np.float32), f, 0.03)


def p_alcapao(tl, f, t):
    luz = 0.55 + 0.45 * (np.sin(t * 9) > -0.8)                       # lanterna falhando
    src = T.colar(img("P28.png"), rosto(), (0.63, 0.74), 0.22, 0.3 if luz > 0.9 else 0.75, 2.5)   # no buraco, só quando a luz falha
    im = T.camera(src, tl / 4, 1.0, 1.18, (0.55, 0.6), (0.6, 0.72))
    return T.caseiro(T.vinheta(im * luz, 0.8), f, t, "DEC 23 1978", "03:12")


def p_festa(tl, f, t):              # aniversário: as crianças olham pra porta; a fita derrete
    src = T.inclina(img("X_palhaco_desfocado_festa.png"), (0.71, 0.16), 0.075, -22 * T.suave(tl / 4.0))  # a cabeça tomba devagar
    im = T.camera(src, tl / 4.4, 1.0, 1.22, (0.5, 0.55), (0.62, 0.35))
    if 2.2 < tl < 2.2 + 2 / FPS:   # subliminar: 2 quadros do sorriso, largo demais
        s = T.sorriso(img("X_sorriso_penumbra.png"), (0.55, 0.45), (0.3, 0.15), 0.8)
        return T.caseiro(vermelho(borrar_rosto(T.camera(s, 0, 1.15, 1.15, (0.5, 0.55)), 2.5)), f, t, "JUN 03 1979")
    out = T.caseiro(vermelho(im, 0.7), f, t, "JUN 03 1979", "16:20")
    return T.vhs(out, f, t, 0.4 + 1.6 * max(0, tl - 3.0))


def p_bueiro(tl, f, t):             # na chuva, a mão no bueiro
    im = T.camera(img("P15.png"), tl / 4, 1.05, 1.35, (0.5, 0.55), (0.66, 0.62))
    return T.vhs(T.vinheta(im * 0.9, 0.7), f, t, 0.8)


SALTOS = [(0.0, 1.0, (0.5, 0.5)), (1.1, 1.4, (0.46, 0.56)), (2.0, 2.1, (0.44, 0.58)), (2.7, 3.2, (0.43, 0.47))]


def p_cctv(tl, f, t):               # 2016: a cada falha da câmera ele está mais perto (e não se mexeu)
    k = max(i for i, (s, _, _) in enumerate(SALTOS) if tl >= s); s, z, c = SALTOS[k]
    if tl - s < 2 / FPS and k: return T.grao(np.zeros((H, W, 3), np.float32), f, 0.3)
    tq = int(tl * 8) / 8
    im = T.camera(img("X_palhaco_rua_vazia.png"), 0, z, z, c)
    return T.cctv(im, f, tq, f"CAM 2   11/09/2016   23:48:{int(10 + tq):02d}")


def p_porta(tl, f, t):              # ele no vão da porta: 5 quadros, nunca nítido
    if tl > 5 / FPS: return np.zeros((H, W, 3), np.float32)
    s = T.sorriso(img("X_palhaco_vao_porta.png"), (0.745, 0.225), (0.07, 0.04), 0.9)
    im = borrar_rosto(vermelho(T.camera(s, 0, 1.25, 1.25, (0.55, 0.42))), 3.0)
    return T.tremor(T.vhs(T.flash_branco(im, 0.15) * np.float32([0.7, 0.75, 1.0]), f, t, 2.2), 10)


def p_preto(tl, f, t): return T.grao(np.zeros((H, W, 3), np.float32), f, 0.02)


def p_titulo(tl, f, t):
    if "tit" not in C: C["tit"] = cartela(["ELE ESTÁ", "SORRINDO?"], ANTON, (130, 160), ((235, 235, 235), (200, 20, 20)))
    a = min(1, tl / 0.15) * (1 if tl < 3.4 else max(0, 1 - (tl - 3.4) / 0.8))
    return T.grao(C["tit"] * a, f, 0.03)


PLANOS = [(3.4, p_intertitulo), (4.6, p_camarim), (4.4, p_maquiagem), (3.8, p_cinema), (1.2, p_fita), (5.6, p_cafe),
          (4.8, p_ventilacao), (1.6, p_silencio), (3.6, p_alcapao), (4.4, p_festa), (3.4, p_bueiro), (3.6, p_cctv),
          (0.9, p_porta), (1.2, p_preto), (4.4, p_titulo)]


def inicios():
    s, out = 0.0, []
    for d, fn in PLANOS: out.append((s, d, fn)); s += d
    return out, s


def som(total, ini):
    t0 = {fn.__name__: s for s, d, fn in ini}; F = []
    cin = t0["p_fita"]; nat = t0["p_cafe"]; sil = t0["p_silencio"]
    F.append((0, T.projetor(cin, 1.0), 1.0))                                                       # 1823–1928: o projetor
    F.append((0, T.caixinha(cin, 96, 0.4, 0.2), 0.8))                                              # valsa lenta, já torta
    F.append((t0["p_maquiagem"] + 3.0, T.stinger(0.5), 1.0))
    F.append((cin, T.chiado_fita(1.2, 2.0), 1.0))
    F.append((nat, T.chiado_fita(total - nat, 0.7), 1.0))
    F.append((nat, T.caixinha(sil - nat, 150, 1.0, 1.0), 1.0))                                     # Natal: desafina, desacelera…
    F.append((nat + 2.6, T.clique_camera(0.5), 1.0))
    F.append((t0["p_ventilacao"] + 1.2, T.respiracao(sil - t0["p_ventilacao"] - 1.2, 2.8, 0.9), 1.0))  # …e algo respira na grade
    F.append((t0["p_alcapao"], T.drone(total - t0["p_alcapao"], 36, 1.0, 0.3), 1.0))               # (o silêncio corta TUDO em sil)
    F.append((t0["p_alcapao"] + 2.2, T.batida_madeira(2, 0.7, 0.8), 1.0))
    F.append((t0["p_festa"], T.orgao_parque(t0["p_bueiro"] - t0["p_festa"], 132, 3.0, 0.9), 1.0))
    F.append((t0["p_festa"] + 2.2, T.stinger(0.6), 1.0))
    F.append((t0["p_bueiro"], T.chuva(t0["p_cctv"] - t0["p_bueiro"] + 0.3), 1.0))
    F.append((t0["p_festa"] + 0.3, T.buzina(1.6, 0.9), 1.0)); F.append((t0["p_bueiro"] + 1.2, T.buzina(2.2, 0.6), 1.0))
    for s, _, _ in SALTOS[1:]: F.append((t0["p_cctv"] + s, T.clique_camera(0.6), 1.0))
    F.append((t0["p_cctv"], T.subida(t0["p_porta"] - t0["p_cctv"], 1.0), 1.0))
    F.append((t0["p_porta"], T.stinger(1.3), 1.0))
    F.append((t0["p_titulo"], T.caixinha(1.4, 150, 0.0, 0.0, None, ["E5", "D#5", "E5"], 0.8), 1.0))  # três notas e acabou
    x = T.misturar(total, F)
    a, b = int(sil * T.SR), int((sil + 1.6) * T.SR); x[a:b] *= np.linspace(0.04, 0.0, b - a)        # silêncio de verdade
    for t1, volta, vezes in FALHAS:                                       # a fita risca no mesmo ponto em que a imagem engasga
        i, n = int(t1 * T.SR), int(volta * T.SR); x[i:i + n * vezes] = np.tile(x[i - n:i], vezes)
    return x


def main():
    ini, total = inicios(); OUT.mkdir(parents=True, exist_ok=True)
    wav = OUT / "previa_tratamento_v2.wav"; T.salvar_wav(wav, som(total, ini))
    r = T.Render(OUT / "previa_tratamento_v2.mp4", wav)
    for f in range(int(round(total * FPS))):
        te = T.gagueja(f / FPS, FALHAS)                                   # o tempo da imagem engasga
        s, d, fn = next((s, d, fn) for s, d, fn in ini if s <= te < s + d or (s, d, fn) == ini[-1])
        r.quadro(fn(te - s, f, te))
    r.fechar(); print("ok", OUT / "previa_tratamento_v2.mp4", round(total, 1), "s")


if __name__ == "__main__":
    main()
