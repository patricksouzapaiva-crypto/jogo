"""Gera PROMPTS_Bicicleta_Vovo.md: história sem narração, no mesmo formato da Raposa e a Lanterna e do Bentô do Papai.
Cada caixa traz o prompt inteiro (estilo, personagens e 'Avoid' já dentro), para copiar e colar."""
from pathlib import Path

ESTILO = ("Style: classic hand-drawn 2D Japanese cel animation film still, flat cel colors with simple one-tone shadows, "
          "thin soft dark-brown outlines, hand-painted gouache background with visible brush texture, bright warm summer "
          "palette with clear blue sky and tall white cumulus clouds, small Japanese seaside town on a hill, soft natural "
          "sunlight, simple clean shapes, nostalgic heartwarming storybook mood, high-quality traditional animation, vertical 9:16.")
EVITAR = ("Avoid: 3D render, CGI, photorealistic, realistic photo, glossy plastic look, over-saturated, neon colors, heavy "
          "gradients, bloom, lens flare, digital painting, watercolor bleed, blurry, low detail, deformed hands, extra fingers, "
          "extra arms, extra legs, deformed face, deformed bicycle, extra wheels, broken bicycle frame, floating bicycle, blood, "
          "injury, chibi, cartoonish big-eyed mascot, text, watermark, logo, signature")
EVITAR_VIDEO = ("Avoid: morphing, melting, shape-shifting, face changing, character changing age or clothes, bicycle "
                "changing shape, extra wheels, wheels not turning, extra legs, extra fingers, deformed hands, camera shake, "
                "flicker, color shift, style change, 3D render, realistic photo, glossy, text, watermark, logo.")
VID = "Classic hand-drawn 2D cel animation, gentle natural motion, keep the exact flat-color style, outlines, characters and colors of the image. "

HANA = ("a cheerful 8-year-old Japanese girl with a short black bob haircut and a small red hair clip, big bright dark eyes, "
        "wearing a yellow t-shirt, navy blue shorts and white sneakers")
HANA16 = ("the same girl now 16 years old, slim, short black bob haircut with the same small red hair clip, wearing a "
          "navy and white Japanese summer school sailor uniform with a red neckerchief, white sneakers")
VOVO = ("a kind tall thin Japanese grandfather with short white hair, round wire glasses and a gentle wrinkled smile, wearing "
        "an open light-blue short-sleeve shirt over a white undershirt, beige trousers and a woven straw hat")
VOVO_VELHO = ("the same grandfather eight years older, a little hunched, short white hair, round wire glasses, gentle "
              "wrinkled smile, open light-blue short-sleeve shirt, beige trousers, holding his woven straw hat")
BICI = ("an old black Japanese city bicycle with a front basket, a silver bell, a metal rear carrier rack and a small red "
        "ribbon tied on the handlebar")
BICI0 = "an old dusty black Japanese city bicycle with a front basket, a silver bell and a metal rear carrier rack"


def img(t):
    return f"{t} {ESTILO} {EVITAR}"


def vid(t):
    return f"{t} {VID}{EVITAR_VIDEO}"


FICHAS = [
    ("00A", "FICHA da Hana criança (gere primeiro e use como referência)",
     f"character reference sheet of {HANA}, shown three times on a plain warm cream background: standing front view smiling, "
     "side view walking, sitting on the grass. Same character in every pose. Plain background."),
    ("00B", "FICHA do vovô",
     f"character reference sheet of {VOVO}, shown three times on a plain warm cream background: standing front view, "
     "side view walking, kneeling. Same character in every pose. Plain background."),
    ("00C", "FICHA da Hana adolescente (para as cenas 11 a 14)",
     f"character reference sheet of {HANA16}, shown three times on a plain warm cream background: standing front view "
     "smiling, side view, riding a bicycle side view. Same character in every pose. Plain background."),
    ("00D", "FICHA da bicicleta",
     f"object reference sheet of {BICI}, shown twice on a plain warm cream background: side view and three-quarter front "
     "view. Exactly two wheels, simple correct bicycle frame. Plain background."),
]

CENAS = [
    ("01", "Abertura: a cidadezinha à beira-mar no verão", "",
     "wide establishing shot of a small Japanese seaside town on a hill in summer, a narrow road going down the slope "
     "between old wooden houses with tiled roofs, utility poles, the bright blue sea and a lighthouse at the bottom, "
     "tall white cumulus clouds, seagulls in the sky.",
     "Clouds drift slowly, seagulls glide, sunlight sparkles on the sea, a light breeze moves the trees. Very slow gentle tilt down from the sky to the road."),
    ("02", "A bicicleta velha no galpão", "",
     f"inside an old wooden shed with sunlight coming through the open door, {VOVO} wiping dust off {BICI0} with a cloth, "
     f"while {HANA} peeks from behind the door with excited sparkling eyes.",
     "The grandfather wipes the bicycle with the cloth, dust floats in the sunbeam, the girl smiles and leans in closer. Static camera."),
    ("03", "Primeira tentativa: o vovô segura o banco", "⭐",
     f"on a quiet sunny road in the seaside town, {HANA} sitting on {BICI}, the bicycle a little too big for her, toes "
     f"barely touching the ground, nervous but determined; behind her {VOVO} bending down and holding the back of the seat "
     "with one hand, smiling encouragingly.",
     "The girl grips the handlebar and takes a deep breath, the grandfather nods and steadies the seat, the red ribbon flutters in the breeze. Static camera."),
    ("04", "O tombo na grama", "",
     f"{HANA} sitting on the green grass at the side of the road after a small fall, rubbing her knee, lips trembling, "
     f"about to cry, {BICI} lying on its side on the grass next to her, summer flowers around.",
     "The girl sniffles and rubs her knee, the front wheel of the fallen bicycle slowly stops spinning, grass sways in the wind. Static camera."),
    ("05", "O vovô amarra a fita vermelha", "",
     f"close-up of {VOVO} kneeling and gently tying a small red ribbon on the handlebar of {BICI0}, while {HANA} with a "
     "small bandage on her knee watches him, her teary eyes turning into a small brave smile.",
     "The grandfather's hands finish tying the red ribbon in a bow, he looks at the girl and smiles, she wipes her eyes and smiles back. Static camera."),
    ("06", "De novo: ele corre segurando o banco", "",
     f"side view on the road at the top of the hill, {HANA} pedaling {BICI} while {VOVO} runs beside her holding the back "
     "of the seat, both laughing, the sea visible far below, straw hat bouncing.",
     "The girl pedals, the wheels turn, the grandfather jogs beside her holding the seat, both laugh, the background slides past. Smooth tracking camera following them."),
    ("07", "A mão solta o banco", "⭐",
     f"close-up shot from behind of the grandfather's wrinkled hand slowly opening and letting go of the seat of {BICI}, "
     f"{HANA} pedaling forward not noticing, sunlight, the road going down toward the sea.",
     "The old hand slowly opens and lets go of the seat, the bicycle keeps rolling forward away from the hand, the red ribbon flutters. Slow motion feeling, static camera."),
    ("08", "Ela pedala sozinha (sem saber)", "",
     f"{HANA} riding {BICI} alone, big happy smile, hair and red ribbon blowing in the wind, front view, the road behind her "
     "climbing up the hill, bright summer sky.",
     "The girl pedals happily, her hair and the red ribbon blow in the wind, the wheels turn, the background moves. Smooth camera moving backward in front of her."),
    ("09", "Ela olha para trás: o vovô ficou lá em cima", "",
     f"view over the shoulder of {HANA} riding {BICI}, looking back in surprise; far behind at the top of the road "
     f"{VOVO} stands alone, waving his straw hat high in the air, proud.",
     "The girl turns her head back in surprise and then her face lights up, far away the grandfather waves his straw hat, the bicycle keeps rolling. Static camera."),
    ("10", "Descendo o morro até o mar", "⭐",
     f"wide shot of {HANA} riding {BICI} down the long hill road toward the bright blue sea, arms steady, red ribbon flying, "
     "seagulls flying beside her, sparkling water, tall white clouds, a feeling of flying.",
     "The girl rides down the hill toward the sea, the ribbon flies, seagulls fly alongside, sunlight sparkles on the water. Smooth camera following from behind and slightly above."),
    ("11", "Oito anos depois: a mesma bicicleta", "",
     f"the same seaside road years later in summer, {HANA16} standing next to {BICI}, the red ribbon now faded, she checks "
     "the silver bell and smiles, the sea below.",
     "The teenage girl rings the silver bell with her thumb and smiles, the faded ribbon flutters, clouds drift. Static camera."),
    ("12", "Agora é ela que leva o vovô", "",
     f"{VOVO_VELHO} carefully sitting sideways on the rear carrier rack of {BICI}, holding on, {HANA16} on the saddle "
     "turning back to him with a warm smile, ready to go, at the top of the hill.",
     "The grandfather settles on the rear rack and puts on his straw hat, the girl smiles back at him and pushes the pedal to start. Static camera."),
    ("13", "Os dois descendo o morro juntos", "⭐",
     f"wide shot of {HANA16} pedaling {BICI} down the hill road toward the sea with {VOVO_VELHO} sitting sideways on the "
     "rear carrier rack, he raises his straw hat in the wind, both laughing, seagulls, sparkling sea, big summer clouds.",
     "The bicycle rolls down the hill, the grandfather lifts his straw hat high and laughs, the girl laughs too, the ribbon flies, seagulls glide. Smooth camera following them from the side."),
    ("14", "Final: no muro do mar, ao pôr do sol", "",
     f"from behind, {HANA16} and {VOVO_VELHO} sitting side by side on the low seawall looking at the sunset over the sea, "
     f"{BICI} parked next to them, golden orange sky, calm waves, the faded red ribbon on the handlebar.",
     "Gentle waves roll in, the sunset light shimmers on the sea, the faded ribbon moves softly in the breeze, the grandfather rests his hand on her head. Very slow gentle pull-back."),
]

CAB = """# A Bicicleta do Vovô (おじいちゃんの自転車) — história sem narração (Ame no Daidokoro)

Feita para a música **koto no estilo do violão** (`previas/outros/musica-violao-japones/`, ~100 BPM, alegre e emotiva).
Mesmo estilo das outras histórias: desenho animado japonês clássico, cor chapada, contorno fino marrom, fundo pintado a pincel.
É uma história que emociona de alegria, não de tristeza.

**Como usar**
1. Gere primeiro as **fichas 00A, 00B, 00C e 00D** e escolha a melhor de cada.
2. Em todas as cenas, suba as fichas dos personagens que aparecem como **referência** (Firefly: *Referência de composição/estilo*), para ninguém mudar de cara.
3. Cada cena tem duas caixas, cada uma com o **prompt inteiro** (estilo, personagens e o que evitar já dentro). É só copiar e colar.
4. Vídeo: suba a imagem do mesmo número, 5 s. ⭐ = gere 2 versões (cenas difíceis).
5. Ponha tudo no Drive numa pasta **"bicicleta"**, com o número da cena no nome (01, 02…).

**Roteiro** (≈ 3,2 s por cena, total ≈ 45 s):
01 a cidade à beira-mar → 02 o vovô limpa a bicicleta velha → 03 primeira tentativa, ele segura o banco →
04 o tombo → 05 ele amarra uma fita vermelha no guidão → 06 de novo, ele corre segurando o banco →
07 **a mão solta o banco** → 08 ela pedala sozinha sem saber → 09 olha para trás: ele acena lá de cima →
10 desce o morro até o mar (o refrão) → 11 oito anos depois, a mesma bicicleta e a fita desbotada →
12 agora é ela que leva o vovô na garupa → 13 os dois descendo o morro juntos (último refrão, com taiko) →
14 sentados no muro do mar, ao pôr do sol.

**Música (eu encaixo depois no corte):** koto sozinho no começo, verso leve no galpão e nas tentativas,
subida na corrida, refrão explodindo quando ela pedala sozinha, respiro nos "oito anos depois" e o último refrão com
taiko nos dois descendo juntos.
"""


def main():
    out = [CAB]
    for n, tit, t in FICHAS:
        out.append(f"---\n\n## {n}. {tit}\n\n**IMAGEM**\n```\n{img(t)}\n```\n")
    for n, tit, est, i, v in CENAS:
        out.append(f"---\n\n## {n}. {tit}{(' ' + est) if est else ''}\n\n**IMAGEM**\n```\n{img(i)}\n```\n"
                   f"**VÍDEO**\n```\n{vid(v)}\n```\n")
    Path(__file__).with_name("PROMPTS_Bicicleta_Vovo.md").write_text("\n".join(out))


if __name__ == "__main__":
    main()
