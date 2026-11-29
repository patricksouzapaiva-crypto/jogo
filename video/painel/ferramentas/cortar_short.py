"""Corta um Short (9:16, 1080×1920) de um episódio longo já pronto (30/11; pedido do usuário: Shorts do Smile Dog, do Juiz
Holden e do Obsessão).
Layout: fundo = o próprio quadro ampliado, desfocado e escurecido; no meio, o quadro 16:9 recortado num 4:3 (o miolo,
centro ajustável com --cx) em largura total; em cima, o título (Anton, branco + amarelo, 2–3 linhas); embaixo, a legenda
grande (as legendas do .srt do episódio que caem no trecho, Anton com contorno); nos últimos 3,5 s, a chamada
"EPISÓDIO COMPLETO NO CANAL". O áudio é o do episódio, com entrada e saída suaves (nunca corte seco).
Uso: cortar_short.py VIDEO SRT INICIO FIM SAIDA.mp4 --titulo "LINHA 1|LINHA 2" [--cx 0.5] [--amarela 2]"""
import argparse, re, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONTES = Path(__file__).resolve().parents[1] / "fontes"; ANTON = str(FONTES / "Anton-400-latin.ttf")
W, H = 1080, 1920; AMAR = (255, 205, 40); BRANCO = (255, 255, 255)


def seg(t):
    h, m, s = t.replace(",", ".").split(":"); return int(h) * 3600 + int(m) * 60 + float(s)


def ass_ts(x):
    x = max(0.0, x); cs = int(round(x * 100)); return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def legendas(srt, a, b):
    out = []
    for bl in Path(srt).read_text(encoding="utf-8").strip().split("\n\n"):
        l = bl.strip().split("\n")
        if len(l) < 3 or "-->" not in l[1]: continue
        t0, t1 = [seg(x.strip()) for x in l[1].split("-->")]
        if t1 <= a + 0.1 or t0 >= b - 0.1: continue
        out.append((max(t0, a) - a, min(t1, b) - a, " ".join(l[2:])))
    return out


def png_titulo(linhas, amarela, arq):
    im = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tam = 118 if len(linhas) <= 2 else 100; y = 20
    for i, t in enumerate(linhas):
        f = ImageFont.truetype(ANTON, tam)
        while d.textlength(t, font=f) > W - 90: tam -= 4; f = ImageFont.truetype(ANTON, tam)
        x = (W - d.textlength(t, font=f)) / 2
        d.text((x + 5, y + 7), t, font=f, fill=(0, 0, 0, 220))
        d.text((x, y), t, font=f, fill=(AMAR if i + 1 == amarela else BRANCO) + (255,), stroke_width=6, stroke_fill=(0, 0, 0, 255))
        y += int(tam * 1.06)
    im.save(arq)


def png_chamada(arq):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (t, c, tam) in enumerate((("EPISÓDIO COMPLETO", BRANCO, 96), ("NO CANAL", AMAR, 110))):
        f = ImageFont.truetype(ANTON, tam); x = (W - d.textlength(t, font=f)) / 2; y = 1430 + i * 112
        d.text((x, y), t, font=f, fill=c + (255,), stroke_width=7, stroke_fill=(0, 0, 0, 255))
    im.save(arq)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("srt"); ap.add_argument("ini", type=float); ap.add_argument("fim", type=float)
    ap.add_argument("saida"); ap.add_argument("--titulo", required=True); ap.add_argument("--cx", type=float, default=0.5)
    ap.add_argument("--amarela", type=int, default=2)
    ap.add_argument("--sem-baixo", type=float, default=0.0,
                    help="fração de baixo do quadro a descartar (legenda já queimada no episódio, ex.: 0.18)")
    a = ap.parse_args(); dur = a.fim - a.ini
    tmp = Path(tempfile.mkdtemp())
    png_titulo(a.titulo.split("|"), a.amarela, tmp / "titulo.png"); png_chamada(tmp / "chamada.png")
    ev = []
    for t0, t1, txt in legendas(a.srt, a.ini, a.fim):
        if t0 > dur - 3.6: continue                        # a chamada final tem o espaço só pra ela
        ev.append(f"Dialogue: 0,{ass_ts(t0)},{ass_ts(min(t1, dur - 3.6))},L,,0,0,0,,{txt.replace(chr(10), ' ')}")
    (tmp / "leg.ass").write_text(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Anton,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,6,3,8,70,70,1420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n", encoding="utf-8")
    # o miolo: 4:3 do quadro 16:9 (75% da largura), centro em cx
    ch = int(1080 * (1 - a.sem_baixo)) // 2 * 2; cw = ch * 4 // 3 // 2 * 2   # o episódio é 1920×1080
    cx = int(min(max(0, 1920 * a.cx - cw / 2), 1920 - cw))
    fg_y = 560
    filt = (f"[0:v]split=2[a][b];"
            f"[a]scale=-2:{H},crop={W}:{H},gblur=sigma=28,eq=brightness=-0.28:saturation=0.8,"
            f"drawbox=x=0:y=0:w={W}:h={fg_y}:color=black@0.62:t=fill,drawbox=x=0:y={fg_y + 810}:w={W}:h={H - fg_y - 810}:color=black@0.62:t=fill[bg];"
            f"[b]crop={cw}:{ch}:{cx}:0,scale={W}:810[fg];"
            f"[bg][fg]overlay=0:{fg_y}[v1];"
            f"[v1]drawbox=x=0:y={fg_y - 6}:w={W}:h=6:color=black@0.9:t=fill,drawbox=x=0:y={fg_y + 810}:w={W}:h=6:color=black@0.9:t=fill[v2];"
            f"[v2][1:v]overlay=0:90[v3];"
            f"[v3]subtitles={tmp / 'leg.ass'}:fontsdir={FONTES}[v4];"
            f"[2:v]format=rgba,fade=t=in:st={dur - 3.5:.2f}:d=0.4:alpha=1[ch];"
            f"[v4][ch]overlay=0:0:enable='gte(t,{dur - 3.5:.2f})',fade=t=in:st=0:d=0.25,fade=t=out:st={dur - 0.5:.2f}:d=0.5[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a.ini:.3f}", "-t", f"{dur:.3f}", "-i", a.video,
                    "-loop", "1", "-i", str(tmp / "titulo.png"), "-loop", "1", "-i", str(tmp / "chamada.png"),
                    "-filter_complex", filt, "-map", "[v]", "-map", "0:a",
                    "-af", f"afade=t=in:st=0:d=0.3,afade=t=out:st={dur - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-t", f"{dur:.3f}", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", a.saida], check=True)
    # a legenda do Short (.srt) para enviar junto
    lin = []
    for k, (t0, t1, txt) in enumerate(legendas(a.srt, a.ini, a.fim), 1):
        def ts(x):
            ms = int(round(x * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
        lin.append(f"{k}\n{ts(t0)} --> {ts(t1)}\n{txt}\n")
    Path(a.saida).with_suffix(".srt").write_text("\n".join(lin), encoding="utf-8")
    print("ok", a.saida, f"{dur:.1f}s")


if __name__ == "__main__":
    main()
