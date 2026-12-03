"""CONTOS DO ABRIGO #1 — montagem (02/12). Vídeo calmo, para ouvir no escuro: as gravuras (ukiyo-e) do usuário em tela
cheia, câmera quase parada (zoom lentíssimo, ~6% por cena), cruzamento longo (2,5 s) entre elas, e a gravura "respira":
chuva fina, neve caindo ou névoa passando por cima, conforme a cena. Nada pisca, nada corta seco.

Cada cena entra na frase do roteiro que ela ilustra (a frase do PEDIDO_IMAGENS.md, achada nas palavras da narração).
Se existir um clipe animado da cena (drive/<nome>.mp4, ex.: Hailuo nos ★), ele entra no lugar da imagem parada.
Títulos: "Contos do Abrigo" no começo; o nome de cada conto (com o kanji) no canto, ao entrar o conto.
Áudio: voz_final.wav (voz.py) + trilha (trilha_kaidan.py plano). Legenda PT em .srt, fora da imagem (quem dorme não lê).

Uso: python3 montar.py            → /tmp/claude-0/kaidan/ContosDoAbrigo01.mp4 (+ .srt)
     ATE=330 python3 montar.py    → só os primeiros 330 s (prévia)"""
import json, os, re, subprocess, sys, unicodedata, difflib
from multiprocessing import Pool
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent; K = Path("/tmp/claude-0/kaidan"); DRV = K / "drive"; TMP = K / "render"
FERR = AQUI.parents[1] / "painel" / "ferramentas"; MINCHO = str(AQUI.parents[1] / "painel" / "fontes" / "ShipporiMincho-800.ttf")
W, H, FPS = 1920, 1080, 24
XF = 2.5                       # cruzamento entre cenas (s)
SAIDA = K / "ContosDoAbrigo01.mp4"

WS = json.load(open(K / "voz_final.json")); MARCAS = json.load(open(K / "marcas.json"))
FIM_VOZ = MARCAS["fim_voz"]; TOTAL = FIM_VOZ + 60.0

# (imagem, bloco, frase âncora, efeito) — efeitos: chuva, neve, nevoa, brasa (chama/luz respirando), None
CENAS = [
    ("k00a_varanda_chuva", "b1_mujina", None, "chuva"),                         # abre a 0 s
    ("k00b_cem_velas", "b1_mujina", "Contos que as pessoas contavam à luz de vela", "brasa"),
    ("k01_ladeira_akasaka", "b1_mujina", "Em Tóquio, quando eu era moço", "nevoa"),
    ("k02_moca_chorando", "b1_mujina", "na beira do fosso havia uma moça", "nevoa"),
    ("k03_sem_rosto", "b1_mujina", "E não havia rosto", "nevoa"),
    ("k04_mercador_correndo", "b1_mujina", "Eu corri. Subi a ladeira correndo", None),
    ("k05_barraca_soba", "b1_mujina", "Era um vendedor de macarrão", "brasa"),
    ("k06_vendedor_sem_rosto", "b1_mujina", "E o rosto dele ficou liso", "brasa"),
    ("k07_floresta_neve", "b2_yukionna", "Eu tinha dezoito anos quando aconteceu", "neve"),
    ("k08_cabana_nevasca", "b2_yukionna", "a gente se abrigou na cabana do barqueiro", "neve"),
    ("k09_yukionna_soprando", "b2_yukionna", "soprando nele", "neve"),
    ("k10_yukionna_rosto", "b2_yukionna", "Ela era muito bonita", "neve"),
    ("k11_yukionna_saindo", "b2_yukionna", "Ela saiu pela porta", "neve"),
    ("k12_estrada_oyuki", "b2_yukionna", "encontrei uma moça na estrada", "neve"),
    ("k13_lamparina_costura", "b2_yukionna", "ela costurava à luz da lamparina", "brasa"),
    ("k14_oyuki_se_revela", "b2_yukionna", "Era eu", "brasa"),
    ("k15_nevoa_telhado", "b2_yukionna", "saiu pela fresta da fumaça", "neve"),
    ("k16_monge_montanha", "b3_rokurokubi", "Antes de ser monge, eu fui samurai", "nevoa"),
    ("k17_lenhador_lanterna", "b3_rokurokubi", "Um lenhador passou e me acordou", "nevoa"),
    ("k18a_corpos_dormindo", "b3_rokurokubi", "cinco pessoas dormindo", None),
    ("k18_corpos_sem_cabeca", "b3_rokurokubi", "nenhum deles tinha cabeça", None),
    ("k19_monge_carrega_corpo", "b3_rokurokubi", "o empurrei pela janela", None),
    ("k20_cabecas_no_bosque", "b3_rokurokubi", "vi as cinco cabeças, voando entre as árvores", "nevoa"),
    ("k21_cabeca_ataca", "b3_rokurokubi", "Voou direto pra mim", "nevoa"),
    ("k22_cabeca_na_manga", "b3_rokurokubi", "uma cabeça pendurada no manto", None),
    ("k23_mar_danoura", "b4_hoichi", "Há setecentos anos, no estreito de Shimonoseki", "nevoa"),
    ("k24_hoichi_varanda", "b4_hoichi", "Eu sou cego desde menino", None),
    ("k25_samurai_jardim", "b4_hoichi", "Passos de armadura, atravessando o jardim", "nevoa"),
    ("k26_salao_fantasma", "b4_hoichi", "Ouvi muitas pessoas, o farfalhar de sedas", "brasa"),
    ("k27_cemiterio_chuva", "b4_hoichi", "me encontraram sozinho, no cemitério dos Heike", "chuva"),
    ("k28_sutra_no_corpo", "b4_hoichi", "pintaram o sutra em todo o meu corpo", "brasa"),
    ("k29_orelhas", "b4_hoichi", "só vejo duas orelhas", "brasa"),
    ("k30_amanhecer_templo", "b4_hoichi", "De manhã, o sacerdote me encontrou", None),
    ("k31_poco_castelo", "b5_okiku", "No pátio do velho castelo há um poço", "nevoa"),
    ("k32_okiku_prato", "b5_okiku", "O nome dela era Okiku", None),
    ("k33_nevoa_do_poco", "b5_okiku", "toda noite, ela sobe do poço", "nevoa"),
    ("k34_monge_no_poco", "b5_okiku", "Eu me sentei na beira do poço, com a minha lanterna", "brasa"),
    ("k35_okiku_e_monge", "b5_okiku", "Eu disse, bem baixinho: Dez.", "nevoa"),
    ("k36_poco_amanhecer", "b5_okiku", "Desde aquela noite, o poço está quieto", "nevoa"),
    ("k37_ultima_vela", "b5_okiku", "Essas eram as histórias", "brasa"),
    ("k38_chuva_final", "b5_okiku", "@fim", "chuva"),                          # depois da última palavra
]
TITULOS = {  # cena que abre o conto → (número, nome, kanji)
    "k01_ladeira_akasaka": ("I", "O Rosto Liso", "貉"), "k07_floresta_neve": ("II", "A Mulher da Neve", "雪女"),
    "k16_monge_montanha": ("III", "As Cabeças que Voam", "轆轤首"), "k23_mar_danoura": ("IV", "O Tocador sem Orelhas", "耳なし芳一"),
    "k31_poco_castelo": ("V", "Os Nove Pratos", "皿屋敷"),
}


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^\w]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def achar(bloco, frase):
    """início (s) da frase dentro do bloco: a janela de palavras mais parecida (a fala reconhecida difere do texto)"""
    alvo = [norm(x) for x in frase.split()]; ws = [w for w in WS if w[3] == bloco]; L = len(alvo)
    if not ws: raise KeyError(f"{bloco} ainda não narrado")
    best = (0, 0)
    for i in range(len(ws)):
        jan = [norm(w[0]) for w in ws[i:i + L + 1]]
        r = max(difflib.SequenceMatcher(None, alvo, jan[:L + d]).ratio() for d in (-1, 0, 1) if L + d > 0)
        r += 0.15 * (jan[:1] == alvo[:1]); best = max(best, (r, -i))
    if best[0] < 0.62: raise KeyError(f"{bloco}: '{frase}' não achada (melhor {best[0]:.2f})")
    return ws[-best[1]][1]


def linha_tempo():
    """[(nome, ini, fim, efeito)] — a cena entra ~0,6 s antes da frase (o cruzamento termina na palavra)"""
    tl = []
    for nome, bloco, frase, fx in CENAS:
        try:
            t = 0.0 if frase is None else FIM_VOZ + 2.0 if frase == "@fim" else achar(bloco, frase) - XF / 2 - 0.6
        except KeyError as e:
            print("  pula", nome, "—", e); continue
        if tl and t <= tl[-1][1] + 3: print(f"  ! {nome} cai {t:.1f}s, cedo demais (anterior {tl[-1][1]:.1f}s)")
        tl.append([nome, max(0.0, t), None, fx])
    for i, c in enumerate(tl): c[2] = tl[i + 1][1] if i + 1 < len(tl) else TOTAL
    return [tuple(c) for c in tl]


# ---------- a imagem que respira ----------
_cache = {}


def fonte_img(nome):
    if nome not in _cache:
        im = cv2.imread(str(DRV / f"{nome}.png"), cv2.IMREAD_COLOR)
        e = max(W / im.shape[1], H / im.shape[0]) * 1.12            # guardada maior: o zoom não perde nitidez
        _cache[nome] = cv2.resize(im, (int(im.shape[1] * e), int(im.shape[0] * e)), interpolation=cv2.INTER_LANCZOS4)
    return _cache[nome]


def camera(nome, k, u):
    """u em [0,1] ao longo da cena: zoom 1.0->1.06 (ou o inverso, alternando), deriva lateral leve. A base já corta 4%
    (a borda do papel), a fonte é guardada maior para o zoom não perder nitidez."""
    src = fonte_img(nome); sh, sw = src.shape[:2]
    s = u * u * (3 - 2 * u)
    z = (1.0 + 0.06 * s) if k % 2 == 0 else (1.06 - 0.06 * s)
    f = max(W / sw, H / sh) * 1.04 * z                             # px de saída por px da fonte
    folga = (sw - W / f) / 2                                       # quanto dá para andar sem sair da imagem
    cx = sw / 2 + (0.5 - s) * 0.9 * folga * (1 if k % 3 else -1); cy = sh / 2
    M = np.array([[f, 0, W / 2 - f * cx], [0, f, H / 2 - f * cy]], np.float32)
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA if f < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


RNG = np.random.default_rng(7)
GOTAS = np.stack([RNG.uniform(0, W + 300, 260), RNG.uniform(0, 1, 260), RNG.uniform(900, 1400, 260), RNG.uniform(18, 40, 260)], 1)
FLOCOS = np.stack([RNG.uniform(0, W, 220), RNG.uniform(0, 1, 220), RNG.uniform(25, 70, 220), RNG.uniform(1.0, 3.2, 220),
                   RNG.uniform(0, 6.3, 220)], 1)
_nev = cv2.GaussianBlur(RNG.random((H // 8, W // 4)).astype(np.float32), (0, 0), 9)
_nev = cv2.resize((_nev - _nev.min()) / (np.ptp(_nev) + 1e-6), (W * 2, H), interpolation=cv2.INTER_CUBIC)


def efeito(img, fx, t):
    if fx == "chuva":
        cam = np.zeros((H, W), np.uint8)
        for x0, ph, v, L in GOTAS:
            y = (ph * (H + 200) + t * v) % (H + 200) - 100; x = x0 - (y + 100) * 0.18
            cv2.line(cam, (int(x), int(y)), (int(x - L * 0.18), int(y - L)), 255, 1, cv2.LINE_AA)
        a = cam.astype(np.float32)[..., None] / 255 * 0.22
        return (img * (1 - a) + np.array([215, 222, 230], np.float32) * a).astype(np.uint8)
    if fx == "neve":
        cam = np.zeros((H, W), np.uint8)
        for x0, ph, v, r, fase in FLOCOS:
            y = (ph * (H + 40) + t * v) % (H + 40) - 20; x = x0 + 18 * np.sin(t * 0.5 + fase)
            cv2.circle(cam, (int(x), int(y)), int(r), 255, -1, cv2.LINE_AA)
        a = cv2.GaussianBlur(cam, (0, 0), 0.8).astype(np.float32)[..., None] / 255 * 0.75
        return (img * (1 - a) + np.array([238, 240, 242], np.float32) * a).astype(np.uint8)
    if fx == "nevoa":
        off = int((t * 14) % W); n = _nev[:, off:off + W]
        a = (n ** 2 * 0.16)[..., None]
        return (img * (1 - a) + np.array([200, 205, 210], np.float32) * a).astype(np.uint8)
    if fx == "brasa":                                               # a luz quente respira (lamparina, vela)
        b = 1.0 + 0.025 * np.sin(t * 1.7) + 0.012 * np.sin(t * 4.3 + 1.0)
        return np.clip(img.astype(np.float32) * np.array([1.0, b, b ** 1.6], np.float32), 0, 255).astype(np.uint8)
    return img


def titulo_rgba(linhas, tam):
    """camada de texto (PIL → BGRA), sombra macia"""
    cam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cam)
    for txt, x, y, t, cor in linhas:
        f = ImageFont.truetype(MINCHO, t)
        d.text((x, y), txt, font=f, fill=cor + (255,))
    a = np.asarray(cam).astype(np.float32)
    sombra = cv2.GaussianBlur(a[..., 3], (0, 0), 6) * 0.8
    return a, sombra


def preparar_titulos():
    T = {}
    T["_abertura"] = titulo_rgba([("怪談", 120, 760, 64, (236, 226, 204)), ("CONTOS DO ABRIGO", 120, 850, 60, (236, 226, 204)),
                                  ("Primeira noite · Cinco fantasmas do Japão antigo", 124, 930, 34, (214, 196, 160))], 0)
    for nome, (num, tit, kanji) in TITULOS.items():
        T[nome] = titulo_rgba([(kanji, 110, 820, 54, (236, 226, 204)), (f"{num} · {tit}", 112, 900, 46, (236, 226, 204))], 0)
    return T


def por_titulo(img, tt, alpha):
    if alpha <= 0: return img
    a, sombra = tt; s = (sombra / 255 * alpha)[..., None]
    img = img.astype(np.float32) * (1 - s * 0.85)
    m = (a[..., 3] / 255 * alpha)[..., None]
    rgb = a[..., [2, 1, 0]]
    return (img * (1 - m) + rgb * m).astype(np.uint8)


def quadro(tl, T, t):
    i = max(k for k, c in enumerate(tl) if c[1] <= t + 1e-6)
    def cena(k):
        nome, a, b, fx = tl[k]; u = min(1, max(0, (t - a) / max(1, b - a + XF)))
        return efeito(camera(nome, k, u), fx, t)
    img = cena(i)
    if i + 1 < len(tl) and t > tl[i + 1][1] - XF:                    # cruzamento suave para a próxima
        p = (t - (tl[i + 1][1] - XF)) / XF; p = p * p * (3 - 2 * p)
        img = cv2.addWeighted(img, 1 - p, cena(i + 1), p, 0)
    # títulos: abertura 2–9 s; conto: 1,5 s depois da entrada da cena, por 7 s
    def env(t0, dur): x = t - t0; return 0 if x < 0 or x > dur else min(1, x / 1.5, (dur - x) / 1.5)
    img = por_titulo(img, T["_abertura"], env(1.5, 8.0))
    for nome, a, b, fx in tl:
        if nome in T: img = por_titulo(img, T[nome], env(a + XF + 0.5, 7.0))
    if t < 3: img = (img * (t / 3)).astype(np.uint8)                   # abre do escuro
    if t > TOTAL - 6: img = (img * max(0, (TOTAL - t) / 6)).astype(np.uint8)
    return img


def render_trecho(args):
    k, a, b, tl = args; out = TMP / f"p{k:03d}.mp4"
    if out.exists() and out.stat().st_size > 1000: return str(out)
    T = preparar_titulos()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", str(out) + ".tmp.mp4"],
                         stdin=subprocess.PIPE)
    for f in range(int(round(a * FPS)), int(round(b * FPS))):
        p.stdin.write(quadro(tl, T, f / FPS).tobytes())
    p.stdin.close(); p.wait(); os.replace(str(out) + ".tmp.mp4", out); return str(out)


def trilha(tl, dur):
    """seções da trilha: abertura até o 1º conto, cada conto até o próximo (cruzando no meio do intervalo), fecho"""
    lug = {"b1_mujina": "mujina", "b2_yukionna": "yukionna", "b3_rokurokubi": "rokurokubi", "b4_hoichi": "hoichi", "b5_okiku": "okiku"}
    pts = [("abertura", 0.0)]
    try: pts.append(("mujina", achar("b1_mujina", "Em Tóquio, quando eu era moço") - 3))
    except KeyError: pass
    for b in ["b2_yukionna", "b3_rokurokubi", "b4_hoichi", "b5_okiku"]:
        if b in MARCAS: pts.append((lug[b], MARCAS[b] - 3.5))
    try: pts.append(("fecho", achar("b5_okiku", "Essas eram as histórias") - 3))
    except KeyError: pass
    secoes = [(n, round(a, 2), round(pts[i + 1][1] if i + 1 < len(pts) else dur, 2)) for i, (n, a) in enumerate(pts)]
    plano = K / "plano_final.json"; json.dump({"secoes": secoes, "fim": dur}, open(plano, "w"), indent=1)
    mp3 = K / "trilha_final.mp3"
    if not mp3.exists() or os.environ.get("REFAZ_TRILHA"):
        subprocess.run([sys.executable, str(AQUI / "trilha_kaidan.py"), "plano", str(plano), str(mp3)], check=True)
    return mp3


def legenda(dur):
    sys.path.insert(0, str(FERR)); import gerar_srt as G
    out = SAIDA.with_suffix(".srt"); n = 0; linhas = []
    for bl in G.blocos([(w, a, e) for w, a, e, b in WS if a < dur]):
        n += 1; a, e = bl[0][1], bl[-1][2] + 0.4
        linhas.append(f"{n}\n{G.hms(a)} --> {G.hms(e)}\n{' '.join(x[0] for x in bl)}\n")
    out.write_text("\n".join(linhas), encoding="utf-8"); print("ok", out, n, "legendas")


def main():
    global TOTAL
    ate = float(os.environ.get("ATE", 0)) or None
    if ate: TOTAL = min(TOTAL, ate)
    tl = linha_tempo()
    for nome, a, b, fx in tl: print(f"  {a:7.1f}–{b:7.1f}  {nome:26s} {fx or ''}")
    TMP.mkdir(parents=True, exist_ok=True)
    for f in TMP.glob("p*.mp4"): f.unlink()
    passo = 60.0; tr = [(k, a, min(TOTAL, a + passo), tl) for k, a in enumerate(np.arange(0, TOTAL, passo))]
    with Pool(max(1, (os.cpu_count() or 2))) as pool:
        partes = pool.map(render_trecho, tr)
    (TMP / "lista.txt").write_text("".join(f"file '{p}'\n" for p in partes))
    mp3 = trilha(tl, TOTAL)
    # voz em -18 LUFS (calma, clara) + trilha já em -24; soma e limita
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(TMP / "lista.txt"),
                    "-i", str(K / "voz_final.wav"), "-i", str(mp3), "-filter_complex",
                    f"[1:a]atrim=0:{TOTAL:.2f},loudnorm=I=-18:TP=-3:LRA=7,aresample=48000[v];"
                    f"[2:a]atrim=0:{TOTAL:.2f},aresample=48000,volume=1.0[m];"
                    "[v][m]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.2f}",
                    str(SAIDA)], check=True)
    legenda(TOTAL); print("ok", SAIDA, f"{TOTAL:.0f}s")


if __name__ == "__main__":
    main()
