"""Reels de yokai (06/12): 7 cortes verticais do Ep. 12 ("Oni vs Humanos"), no molde do Reel da mulher do mar.
Cena primeiro, perigo no meio, regra curta no fim; legenda PT queimada; card "Episódio completo no canal".

Os tempos saem de ../publicacao/legendas_pt-BR.srt (a mesma narração do vídeo final). Cada corte é uma lista de
trechos (frase inicial, frase final) procurados nos blocos da legenda.

Uso: python3 montar_reels.py FONTE.mp4 SAIDA_DIR [c1 c2 ...]
FONTE é o O_Vigia_Ep12_completo.mp4 (Drive) ou uma URL que o ffmpeg consiga ler com busca por tempo.
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
SRT = AQUI.parent / "publicacao" / "legendas_pt-BR.srt"
FONTES = AQUI.parents[2] / "painel" / "fontes"
ANTON = str(FONTES / "Anton-400-latin.ttf")
KANJI = str(FONTES / "YujiSyuku-400.ttf")
W, H, FPS = 1080, 1920, 30
VERMELHO = (196, 22, 28)

CORTES = {
    "c1_ponte": dict(trechos=[("numa ponte de Kyoto,", "volta pra casa dos pais.")],
                     gancho="A PONTE DA VOLTA · KYOTO", kanji="戻橋", fecho="Não atravesse com ela.", foco=0.5),
    "c2_cabeca": dict(trechos=[("O Shuten-dōji bebeu,", "por cima do dele."), ("O túmulo existe até hoje,", "do pescoço pra cima.")],
                      gancho="O ONI QUE COMIA MOÇAS", kanji="酒呑童子", fecho="O túmulo existe.", foco=0.5),
    "c3_desfile": dict(trechos=[("Em novecentos e cinquenta e seis,", "Eu não estou aqui.")],
                       gancho="NOITE DO DESFILE DOS CEM DEMÔNIOS", kanji="百鬼夜行", fecho="Finja que não está aqui.", foco=0.5),
    "c4_banheiro": dict(trechos=[("E o Palácio Imperial", "onde entrar."), ("E em mil novecentos e trinta e", "país.")],
                        gancho="A PORTA DO DEMÔNIO", kanji="鬼門", fecho="Não construa no nordeste.", foco=0.5, tirar_inicio=1),
    "c5_aranhas": dict(trechos=[("E a jorōgumo", "e não acordou mais."), ("Tem a tsuchigumo,", "noventa crânios humanos.")],
                       gancho="女郎蜘蛛 · JORŌGUMO", kanji=None, fecho="Nunca conte o que viu.", foco=0.5, tirar_inicio=1),
    "c6_parede": dict(trechos=[("O nurikabe é uma parede invisível.", "pode assustar ele.")],
                      gancho="2 REGRAS PRA SAIR VIVO DA MONTANHA", kanji="塗壁", fecho="Não pense.", foco=0.5),
    "c7_objetos": dict(trechos=[("No Japão, diz a tradição,", "com as coisas.")],
                       gancho="付喪神 · TSUKUMOGAMI", kanji=None, fecho="Cuidado com o que você joga fora.", foco=0.5),
}
DESTAQUES = ["oni", "Kyoto", "ponte", "demônio", "demônios", "Shuten-dōji", "cabeça", "Kubizuka", "desfile", "mortos",
             "nordeste", "banheiro", "jorōgumo", "tsuchigumo", "crânios", "nurikabe", "satori", "regra:", "alma.", "cem anos",
             "Modoribashi", "Morosuke", "superstição", "Japão,", "Japão"]


def ts(s):
    h, m, r = s.split(":"); s_, ms = r.split(","); return int(h) * 3600 + int(m) * 60 + int(s_) + int(ms) / 1000


def blocos():
    out = []
    for b in SRT.read_text().strip().split("\n\n"):
        l = b.split("\n")
        if len(l) >= 3:
            a, z = l[1].split(" --> "); out.append([ts(a), ts(z), " ".join(l[2:]).strip()])
    return out


B = blocos()


def achar(ini, fim):
    i = next(k for k, b in enumerate(B) if b[2].startswith(ini))
    j = next(k for k in range(i, len(B)) if B[k][2].endswith(fim))
    return i, j


def sh(*a):
    subprocess.run(a, check=True)


def inicio_sem_palavras(wav, n):
    """tempo (s) em que começa a palavra n (0 = primeira) segundo o faster-whisper"""
    from faster_whisper import WhisperModel
    m = WhisperModel("small", device="cpu", compute_type="int8")
    au, _ = sf.read(str(wav), dtype="float32")
    segs, _ = m.transcribe(au, language="pt", word_timestamps=True)
    ws = [w for s in segs for w in s.words]
    if len(ws) <= n:
        return 0.0
    return max(0.0, ws[n].start - 0.06)


def texto_img(txt, tam, cor=(255, 255, 255), fonte=ANTON, larg=W - 140, sombra=True):
    f = ImageFont.truetype(fonte, tam)
    palavras, linhas, cur = txt.split(), [], ""
    for p in palavras:
        t = (cur + " " + p).strip()
        if f.getlength(t) > larg and cur:
            linhas.append(cur); cur = p
        else:
            cur = t
    linhas.append(cur)
    lh = int(tam * 1.15)
    im = Image.new("RGBA", (W, lh * len(linhas) + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, l in enumerate(linhas):
        x = (W - f.getlength(l)) / 2; y = 30 + k * lh
        d.text((x, y), l, font=f, fill=cor + (255,), stroke_width=max(3, tam // 18), stroke_fill=(0, 0, 0, 255))
    if sombra:
        s = im.copy().split()[3].filter(ImageFilter.GaussianBlur(14))
        base = Image.new("RGBA", im.size, (0, 0, 0, 0)); base.putalpha(s.point(lambda v: int(v * 0.8)))
        base.alpha_composite(im); im = base
    return im


def cartaz(nome, cfg, pasta):
    """PNGs 1080x1920: gancho (alto), kanji, fecho (meio) e o card final"""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    faixa = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); fd = ImageDraw.Draw(faixa)
    for y in range(330):
        fd.line([(0, y), (W, y)], fill=(0, 0, 0, int(170 * (1 - y / 330))))
    g.alpha_composite(faixa, (0, 0))
    eh_jp = bool(re.search(r"[぀-鿿]", cfg["gancho"]))
    if eh_jp:
        jp, lat = [x.strip() for x in cfg["gancho"].split("·")]
        k = texto_img(jp, 120, VERMELHO, KANJI); g.alpha_composite(k, (0, 120))
        t = texto_img(lat, 86); g.alpha_composite(t, (0, 120 + k.height - 40))
    else:
        t = texto_img(cfg["gancho"], 92); g.alpha_composite(t, (0, 170))
        if cfg.get("kanji"):
            k = texto_img(cfg["kanji"], 110, VERMELHO, KANJI); g.alpha_composite(k, (0, 170 + t.height - 30))
    g.save(pasta / f"{nome}_gancho.png")

    f = Image.new("RGBA", (W, H), (0, 0, 0, 120))
    t = texto_img(cfg["fecho"], 120, (255, 255, 255), larg=W - 160)
    f.alpha_composite(t, (0, (H - t.height) // 2 - 80))
    f.save(pasta / f"{nome}_fecho.png")

    c = Image.new("RGBA", (W, H), (6, 5, 6, 255)); cd = ImageDraw.Draw(c)
    for r in range(0, 900, 6):
        cd.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], outline=(0, 0, 0, 0))
    t1 = texto_img("EPISÓDIO COMPLETO", 110); t2 = texto_img("NO CANAL", 140, VERMELHO)
    t3 = texto_img("O VIGIA · ÚLTIMO ABRIGO", 54, (200, 200, 200), sombra=False)
    k = texto_img("鬼", 330, (120, 14, 18), KANJI, sombra=False)
    y = 430
    for im, gap in ((k, -20), (t1, -50), (t2, -10), (t3, 0)):
        c.alpha_composite(im, (0, y)); y += im.height + gap
    c.save(pasta / f"{nome}_card.png")


def ass_legendas(itens, arq):
    """itens: [(t0, t1, texto)] no tempo do Reel → ASS (meio-baixo, branco com contorno, destaques em vermelho)"""
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Anton,122,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,3,2,80,80,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def tt(x):
        x = max(0, x); return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
    ev = []
    for a, z, txt in itens:
        palavras = []
        for p in txt.split():
            limpa = p.strip(",.…:;!?\"")
            if any(limpa.lower() == d.strip(",.:").lower() for d in DESTAQUES):
                palavras.append(r"{\c&H1C16C4&}" + p + r"{\c&HFFFFFF&}")
            else:
                palavras.append(p)
        ev.append(f"Dialogue: 0,{tt(a)},{tt(z)},L,,0,0,0,,{{\\fad(60,40)}}{' '.join(palavras).upper()}")
    Path(arq).write_text(cab + "\n".join(ev) + "\n")


def drone(d, arq):
    """cauda sem susto: acorde de shō suave, entra e sai respirando"""
    sys.path.insert(0, str(AQUI.parents[3] / "ultimo-abrigo" / "contos-02" / "fecho"))
    try:
        import trilha_fecho as TF
        y = TF.sho(TF.SHO_A[0], d, vel=0.04); sr = TF.SR
    except Exception:
        sr = 48000; t = np.arange(int(d * sr)) / sr
        y = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((293.7, .5), (440, .35), (587.3, .25), (311.1, .12)))
    y = np.asarray(y, dtype=float)
    if y.ndim > 1: y = y.mean(axis=1)
    n = len(y); env = np.ones(n); a = int(0.8 * sr); r = int(1.6 * sr)
    env[:a] = np.linspace(0, 1, a); env[-r:] = np.linspace(1, 0, r)
    y = y * env; y = y / (np.abs(y).max() + 1e-9) * 0.18
    sf.write(arq, np.stack([y, y], 1), sr)


def montar(fonte, nome, cfg, saida):
    tmp = saida / "tmp" / nome; tmp.mkdir(parents=True, exist_ok=True)
    partes, legs, t_reel = [], [], 0.0
    for k, (ini, fim) in enumerate(cfg["trechos"]):
        i, j = achar(ini, fim)
        a, z = B[i][0] - 0.10, B[j][1] + 0.35
        if j + 1 < len(B): z = min(z, B[j + 1][0] - 0.05)
        bruto = tmp / f"p{k}.mkv"
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{a - 1:.3f}", "-i", fonte, "-ss", "1", "-t", f"{z - a:.3f}",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-r", str(FPS), "-c:a", "pcm_s16le", "-ar", "48000", str(bruto))
        corte = 0.0
        if k == 0 and cfg.get("tirar_inicio"):
            wav = tmp / "p0.wav"; sh("ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-t", "4", "-ar", "16000", "-ac", "1", str(wav))
            corte = inicio_sem_palavras(wav, cfg["tirar_inicio"])
        dur = z - a - corte
        partes.append((bruto, corte, dur))
        for b in B[i:j + 1]:
            txt = b[2]
            if b is B[i] and k == 0:
                if cfg.get("tirar_inicio"): txt = " ".join(txt.split()[cfg["tirar_inicio"]:])
                txt = txt[0].upper() + txt[1:]
            legs.append((t_reel + b[0] - a - corte, t_reel + b[1] - a - corte, txt))
        t_reel += dur
    voz_fim = t_reel
    FECHO, CARD = 2.4, 2.6
    total = voz_fim + FECHO + CARD

    # vídeo: trechos emendados (fade curto no áudio de cada junta), vertical
    filt, ins = [], []
    for k, (arq, corte, dur) in enumerate(partes):
        ins += ["-ss", f"{corte:.3f}", "-t", f"{dur:.3f}", "-i", str(arq)]
        filt.append(f"[{k}:a]afade=t=in:d=0.03,afade=t=out:st={dur - 0.12:.3f}:d=0.12[a{k}]")
    n = len(partes)
    filt.append("".join(f"[{k}:v][a{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=1[v0][a0]")
    fx = cfg.get("foco", 0.5)
    # 07/12: a fonte tem a legenda do episódio queimada embaixo; o crop tira os 18% de baixo antes de verticalizar
    filt.append(f"[v0]tpad=stop_mode=clone:stop_duration={FECHO + CARD:.2f},crop=iw:ih*0.80:0:ih*0.02,scale=-2:{H},"
                f"crop={W}:{H}:'max(0,min(iw-{W},iw*{fx}-{W}/2))':0,setsar=1,eq=contrast=1.04:saturation=0.95[vc]")
    ass = tmp / "leg.ass"; ass_legendas(legs, ass)
    cartaz(nome, cfg, tmp)
    k0 = n
    ins += ["-loop", "1", "-t", f"{total:.2f}", "-i", str(tmp / f"{nome}_gancho.png"),
            "-loop", "1", "-t", f"{total:.2f}", "-i", str(tmp / f"{nome}_fecho.png"),
            "-loop", "1", "-t", f"{total:.2f}", "-i", str(tmp / f"{nome}_card.png")]
    dr = tmp / "drone.wav"; drone(FECHO + CARD + 1.0, dr)
    ins += ["-i", str(dr)]
    fontesdir = str(FONTES).replace(":", r"\:")
    filt.append(f"[vc]ass={ass}:fontsdir={fontesdir}[vl]")
    filt.append(f"[{k0}:v]format=rgba,fade=t=out:st=3.6:d=0.6:alpha=1[g]")
    filt.append(f"[{k0 + 1}:v]format=rgba,fade=t=in:st={voz_fim + 0.1:.2f}:d=0.4:alpha=1[f]")
    filt.append(f"[{k0 + 2}:v]format=rgba,fade=t=in:st={voz_fim + FECHO:.2f}:d=0.5:alpha=1[c]")
    filt.append("[vl][g]overlay=0:0[v1];[v1][f]overlay=0:0[v2];[v2][c]overlay=0:0,format=yuv420p[v]")
    filt.append(f"[a0]apad=whole_dur={total:.2f},afade=t=out:st={voz_fim + 0.2:.2f}:d=0.9[aa]")
    filt.append(f"[{k0 + 3}:a]adelay={int((voz_fim - 0.6) * 1000)}|{int((voz_fim - 0.6) * 1000)},apad=whole_dur={total:.2f}[ad]")
    filt.append(f"[aa][ad]amix=inputs=2:normalize=0,atrim=0:{total:.2f},loudnorm=I=-14:TP=-1.5:LRA=9[a]")
    out = saida / f"{nome}.mp4"
    sh("ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(filt), "-map", "[v]", "-map", "[a]",
       "-t", f"{total:.2f}", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out))
    json.dump({"voz": round(voz_fim, 2), "total": round(total, 2), "legendas": legs}, open(tmp / "info.json", "w"),
              ensure_ascii=False, indent=1)
    print(f"{nome}: {total:.1f}s (voz {voz_fim:.1f}s) → {out}")


if __name__ == "__main__":
    fonte, saida = sys.argv[1], Path(sys.argv[2]); saida.mkdir(parents=True, exist_ok=True)
    for nome in (sys.argv[3:] or list(CORTES)):
        montar(fonte, nome, CORTES[nome], saida)
