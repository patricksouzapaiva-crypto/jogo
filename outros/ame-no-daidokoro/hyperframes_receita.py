"""Gera o index.html de um projeto HyperFrames para um short de receita do Ame no Daidokoro.

Teste do HyperFrames (github.com/heygen-com/hyperframes) com os clipes do Omurice.
Uso: python3 hyperframes_receita.py PASTA_PROJETO
A pasta precisa ter assets/ com os clipes, cozinha.wav (sons ASMR, sem música),
marca_dagua.png e as fontes. Depois: npx hyperframes check / render.

Regras do canal: sem música, sons de cozinha, marca 雨の台所 @amenodaidokoro sempre,
cortes em ~2 s com dissolve curto (sem corte seco, sem glitch), <= 45 s.
"""
import sys

B = 60 / 96      # mesma grade de tempo do short do omurice
DUR = 31.5
D = 0.12         # dissolve
# (clipe, batidas, entrada no clipe, velocidade, legenda do passo)
PLANOS = [
    ("01", 3, 0.3, 1.0, "玉ねぎ · cebola"),
    ("02", 3, 0.0, 1.0, "鶏肉 · frango na manteiga"),
    ("04", 3, 1.4, 1.0, "ご飯 · arroz"),
    ("03", 3, 0.9, 1.0, "ケチャップ · ketchup"),
    ("05", 3, 0.4, 1.0, None),
    ("06", 2.5, 0.2, 1.0, "卵 · ovos"),
    ("07", 2.5, 0.5, 1.0, None),
    ("08", 3, 0.0, 1.0, None),
    ("09b", 4, 0.5, 1.0, "オムレツ · omelete"),
    ("10", 6, 0.2, 1.0, None),
    ("11b", 3, 0.35, 1.0, None),
    ("12", 6, 0.2, 1.0, "仕上げ · molho e salsinha"),
    ("13", None, 0.0, 0.74, None),
]

pasta = sys.argv[1]
ts, t = [], 0.0
for p in PLANOS:
    ts.append(t)
    if p[1]:
        t += p[1] * B
fins = ts[1:] + [DUR]

clips, anims = [], []
for i, (n, _, ent, vel, leg) in enumerate(PLANOS):
    ini = ts[i]
    dur = fins[i] - ini + (0 if i == len(PLANOS) - 1 else D)
    clips.append(
        f'      <video id="v{i}" class="clip plano" src="assets/{n}.mp4" muted playsinline '
        f'data-start="{ini:.3f}" data-duration="{dur:.3f}" data-media-start="{ent}" '
        f'data-playback-rate="{vel}" style="z-index:{i + 1}"></video>')
    if i:  # dissolve: o plano novo entra por cima do anterior
        anims.append(f'tl.fromTo("#v{i}", {{opacity: 0}}, {{opacity: 1, duration: {D}, ease: "none"}}, {ini:.3f});')
    if leg:
        ld = min(2.2, fins[i] - ini - 0.1)
        clips.append(f'      <div id="l{i}" class="clip legenda" data-start="{ini + 0.15:.3f}" '
                     f'data-duration="{ld:.3f}">{leg}</div>')
        a = ini + 0.15
        anims.append(f'tl.fromTo("#l{i}", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.35, ease: "power2.out"}}, {a:.3f});')
        anims.append(f'tl.to("#l{i}", {{opacity: 0, duration: 0.3, ease: "power1.in"}}, {a + ld - 0.3:.3f});')

html = f'''<!doctype html>
<html lang="ja">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Mincho"; src: url("assets/ShipporiMincho-800.ttf"); }}
      @font-face {{ font-family: "Fell"; src: url("assets/IMFellEnglish-400-italic.ttf"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 1080px; height: 1920px; }}
      .plano {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      .legenda {{
        position: absolute; left: 0; right: 0; top: 1330px; height: auto; z-index: 50; display: flex; justify-content: center;
        text-align: center; color: #fff8ee; font-family: "Mincho", serif; font-size: 54px;
        letter-spacing: 0.04em; padding: 10px 34px; border-radius: 40px;
        background: rgba(20,14,10,.55); width: fit-content; margin: 0 auto; text-shadow: 0 2px 14px rgba(0,0,0,.75), 0 0 3px rgba(0,0,0,.6);
      }}
      #titulo {{
        background: radial-gradient(ellipse at center, rgba(15,10,8,.55) 0%, rgba(15,10,8,0) 70%); padding: 60px 0;
        position: absolute; left: 0; right: 0; top: 700px; height: auto; z-index: 60; text-align: center;
        color: #fff8ee; text-shadow: 0 3px 22px rgba(0,0,0,.8);
      }}
      #titulo .jp {{ font-family: "Mincho", serif; font-size: 112px; letter-spacing: .06em; }}
      #titulo .pt {{ font-family: "Fell", serif; font-size: 64px; margin-top: 10px; }}
      #marca {{ position: absolute; left: 0; top: 190px; width: 1080px; height: 140px; z-index: 90; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
{chr(10).join(clips)}
      <div id="titulo" class="clip" data-start="0" data-duration="2.6"><div class="jp">オムライス</div><div class="pt">omurice</div></div>
      <img id="marca" class="clip" src="assets/marca_dagua.png" data-start="0" data-duration="{DUR}" />
      <audio id="cozinha" class="clip" src="assets/cozinha.wav" data-start="0" data-duration="{DUR}" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#titulo", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.6, ease: "power2.out"}}, 0.1);
      tl.to("#titulo", {{opacity: 0, duration: 0.5, ease: "power1.in"}}, 2.0);
      {(chr(10) + "      ").join(anims)}
      tl.set({{}}, {{}}, {DUR});
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
'''
open(f"{pasta}/index.html", "w").write(html)
print("ok", len(PLANOS), "planos")
