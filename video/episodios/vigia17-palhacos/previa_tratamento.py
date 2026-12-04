"""Palhaços — PRÉVIA DO TRATAMENTO (04/12), ~50 s, sem narração: a linguagem do episódio para o usuário aprovar.
Linguagem: "a festa que nunca acabou" — cada época tem a sua película, e o palhaço atravessa todas:
  1823 filme mudo (sépia, cintilação, riscos, projetor, íris) → 1928 a tela do cinema → 1978 fita caseira de Natal
  (cores quentes, data laranja, caixinha de música que desafina, desacelera e PARA) → festa de aniversário (órgão de
  parque derretendo) → 2016 câmera de segurança (cinza, 8 quadros por segundo, ele mais perto a cada salto).
Regra: o rosto do palhaço nunca fica nítido nem mais que meio segundo; o que assusta é o que MUDOU no quadro.
Uso: python3 previa_tratamento.py → /tmp/claude-0/pa/previa_tratamento.mp4"""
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


# ---------------------------------------------------------------- planos: (dur, fn(tl, f, t))
def p_intertitulo(tl, f, t):
    if "int" not in C: C["int"] = cartela(["LONDRES,", "INVERNO DE 1823."], SERIF, (96, 96), ((230, 230, 230),) * 2, True)
    a = min(1, tl / 0.4); return T.mudo(C["int"] * a, f, t)


def p_camarim(tl, f, t):
    return T.mudo(T.camera(img("P10.png"), tl / 4.5, 1.02, 1.14, (0.45, 0.5), (0.6, 0.45)), f, t)


def p_maquiagem(tl, f, t):          # o sorriso pintado, empurrando até só sobrar a boca; íris fecha
    im = T.mudo(T.camera(img("P02.png"), tl / 4.2, 1.0, 1.45, (0.5, 0.5), (0.47, 0.48)), f, t)
    return T.iris(im, max(0, (tl - 3.2) / 1.0))


def p_cinema(tl, f, t):             # 1928: a plateia olha; a tela sorri
    im = T.camera(img("X_sorriso_tela_1928.png"), tl / 4, 1.0, 1.35, (0.5, 0.5), (0.62, 0.3))
    return T.mudo(im * (0.8 + 0.4 * (np.sin(t * 31) > 0.6)), f, t, 1.4)


def p_fita(tl, f, t):               # entrada da fita: chiado + azul de VHS
    if tl < 0.5: return T.vhs(np.ones((H, W, 3), np.float32) * np.float32([0.6, 0.15, 0.05]), f, t, 1.5)
    return T.vhs(T.grao(np.zeros((H, W, 3), np.float32), f, 0.25), f, t, 2.0, tracking=int(tl * 500) % H)


def p_cafe(tl, f, t):               # Natal de 1978. Duas canecas comuns… num corte de 3 quadros elas já sorriem
    troca = 2.6 < tl < 2.6 + 3 / FPS or tl > 4.4
    nome = "X_cafe_natal_canecas.png" if troca else "P27.png"
    im = T.camera(img(nome), tl / 5.2, 1.04, 1.12, (0.42, 0.62), (0.4, 0.66), treme=2.0, t=t)
    return T.caseiro(im, f, t, "DEC 22 1978", "19:06")


def p_ventilacao(tl, f, t):         # a grade do aquecedor no banheiro: o ar quente sopra… de dentro
    im = T.camera(img("P26.png"), tl / 4.6, 1.05, 1.42, (0.66, 0.38), (0.7, 0.36), treme=1.0, t=t)
    return T.caseiro(T.vinheta(im, 0.7), f, t, "DEC 22 1978", "23:51")


def p_silencio(tl, f, t): return T.grao(np.zeros((H, W, 3), np.float32), f, 0.03)


def p_alcapao(tl, f, t):
    im = T.camera(img("P28.png"), tl / 4, 1.0, 1.18, (0.55, 0.6), (0.6, 0.72))
    luz = 0.55 + 0.45 * (np.sin(t * 9) > -0.8)                       # lanterna falhando
    return T.caseiro(T.vinheta(im * luz, 0.8), f, t, "DEC 23 1978", "03:12")


def p_festa(tl, f, t):              # aniversário: as crianças olham pra porta; a fita derrete
    im = T.camera(img("X_palhaco_desfocado_festa.png"), tl / 4.4, 1.0, 1.22, (0.5, 0.55), (0.56, 0.42))
    if 2.2 < tl < 2.2 + 2 / FPS:   # subliminar: 2 quadros do sorriso
        return T.caseiro(borrar_rosto(T.camera(img("X_sorriso_penumbra.png"), 0, 1.15, 1.15, (0.5, 0.55)), 2.5), f, t, "JUN 03 1979")
    out = T.caseiro(im, f, t, "JUN 03 1979", "16:20")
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
    im = borrar_rosto(T.camera(img("X_palhaco_vao_porta.png"), 0, 1.25, 1.25, (0.55, 0.42)), 3.0)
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
    for s, _, _ in SALTOS[1:]: F.append((t0["p_cctv"] + s, T.clique_camera(0.6), 1.0))
    F.append((t0["p_cctv"], T.subida(t0["p_porta"] - t0["p_cctv"], 1.0), 1.0))
    F.append((t0["p_porta"], T.stinger(1.3), 1.0))
    F.append((t0["p_titulo"], T.caixinha(1.4, 150, 0.0, 0.0, None, ["E5", "D#5", "E5"], 0.8), 1.0))  # três notas e acabou
    x = T.misturar(total, F)
    a, b = int(sil * T.SR), int((sil + 1.6) * T.SR); x[a:b] *= np.linspace(0.04, 0.0, b - a)        # silêncio de verdade
    return x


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
