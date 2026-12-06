# Arquivos do SNA — prompts de IA (criaturas + ambientes) · rascunho 1, 06/12/2026

A ideia nova: **a cena inteira sai pronta da IA**, com a criatura já dentro do ambiente, na luz e no grão daquela
mídia. Eu não recorto mais nada; só faço o acabamento (fita, faixa, carimbo de data, legenda, zoom, som).

Ferramenta: **ChatGPT** (ou Gemini/Nano Banana). Formato **horizontal 3:2 (1536×1024)**; eu corto para 4:3.

---

## 0. Como gerar (importante para ficar coeso)

1. **Primeiro a FICHA de cada criatura** (prompt "F" de cada uma). Gere 3–4, escolha a melhor. Essa vira o
   **modelo oficial** da criatura.
2. **Nas cenas, anexe a ficha aprovada** na conversa e comece o prompt com:
   `Use the attached photo only as the reference for the figure's anatomy. New photograph:` — assim a criatura
   sai igual em todas as cenas.
3. **Uma conversa nova por episódio**, para o estilo de um não vazar no outro.
4. Cada prompt = **cena + descrição fixa da criatura (copiar igual, palavra por palavra) + bloco da mídia + final**.
5. Gere 2–3 de cada e mande todas no Drive com o nome do código (`A04_radio.png` etc.).

**Por que os prompts são assim:** a IA faz "monstro de filme" quando lê *monster, creature, horror, scary, demon,
fantasy*. Por isso nenhum prompt usa essas palavras. A criatura é descrita **como anatomia** (medidas, quantos
olhos, onde dobra), dentro de uma **foto de documento** feita por alguém com medo: flash duro, enquadramento torto,
parte dela fora do quadro ou borrada. O "errado" vem de **uma coisa humana com proporção trocada**, não de efeito.

**Se o ChatGPT recusar:** tire as palavras de corpo (stitches, ribs) e troque por "scar", "very thin". Nada aqui é
sangue; se recusar mesmo assim, me diga qual e eu reescrevo.

### Final de TODO prompt (colar sempre)
`Realistic photograph, not CGI, not a 3D render, not concept art, not a movie still, no cinematic lighting, no dramatic color grading, no fantasy style, no glowing effects, ordinary and imperfect, as if taken quickly by a frightened person. No text, no letters, no numbers, no watermark, no border.`

### Blocos de mídia (cada episódio usa o seu)

| Código | Mídia | Bloco (colar) |
|---|---|---|
| **M-CFTV** | Câmera de segurança 1985 | `Still frame from a 1985 black and white security camera, mounted high in a corner looking down with a wide lens, very low resolution, harsh flickering fluorescent tube light, crushed blacks, blooming highlights, horizontal scan lines, soft focus, heavy video noise.` |
| **M-ARQ** | Foto de arquivo do SNA 1970s | `1970s institutional archive photograph, black and white, hard on-camera flash, deep black shadow falling behind the subject, dust and scratches on the negative, plain unartistic evidence-photo framing, slightly overexposed foreground.` |
| **M-ALBUM** | Álbum de família anos 80 | `1980s amateur color snapshot from a family photo album, Kodak film faded to orange and cyan, washed out, hard direct flash, soft focus, film grain, dust specks, crooked framing, ordinary and unremarkable moment.` |
| **M-HI8** | Filmadora 1990 | `Still frame from a 1990 Hi8 camcorder tape, smeared colors, chroma bleeding at the edges, low resolution, auto-exposure struggling in the dark, warm tungsten light, video noise, slight motion blur.` |
| **M-JORNAL** | Jornal 1975 | `1975 Brazilian newspaper photograph printed in coarse halftone dots on cheap newsprint, black and white, low contrast, ink smudges, grainy, poorly printed.` |
| **M-16MM** | Filme 16 mm 1974 | `Frame from 1974 16mm color reversal film, faded Ektachrome colors, harsh midday sun, blown-out white sky, heavy grain, dust and hairs on the frame, slightly soft old lens.` |
| **M-GRAVURA** | Livro de 1576 | `16th-century European woodcut illustration, crude black ink lines and hatching on aged yellowed paper, naive perspective, like a page from an old Portuguese travel chronicle.` (aqui **não** usar o final de foto) |

---

## 1. As criaturas — descrição fixa (copiar igual em toda cena)

### C1 · Encourado (Projeto Encourado / Corpo-Seco) — ep. 2
**O errado:** é um soldado em posição de sentido que **secou inteiro e continua de pé**. A farda cai como num
cabide. A terra em volta das botas está rachada e seca, mesmo com o resto molhado: o chão não aceita ele.
> `a soldier in a faded olive-drab 1970s Brazilian army field uniform, his body completely dried out like a mummy, dark brown skin hard like old leather pulled tight over the skull, lips shrunk back showing all the teeth in a fixed grin, eyes sunken deep and dull, cheeks hollow, neck as thin as a broomstick inside a collar that is far too big, bony hands with long yellow fingernails held stiff at his sides, standing perfectly upright at attention, a fine layer of red dust on him, the ground around his boots cracked and bone dry`

### C2 · Capelobo — ep. 3
**O errado:** corpo de velho magro, **cabeça de tamanduá** com focinho do tamanho de um braço, os olhos pequenos
muito para trás. Ainda veste o avental do asilo.
> `a very tall hunched figure about 2.4 meters tall with the thin body of an old man covered in coarse matted black fur, wearing the torn remains of a pale hospital gown, its head is not human: a long narrow tube-shaped snout like a giant anteater's, as long as an arm, wet and leathery at the tip, two tiny black eyes set far back on the sides of the head, arms hanging below the knees, wrinkled old human hands with swollen knuckles and three huge curved claws on each hand`

### C3 · A Perna — ep. 4
**O errado:** uma perna humana enorme, peluda, **de pé sozinha**, apoiando peso como se estivesse viva. No alto
da coxa, uma costura grossa de laboratório.
> `a single enormous adult human leg about 1.6 meters tall, covered in thick black hair, standing upright by itself on its bare foot with no body attached, the top of the thigh closed with a crude row of thick black surgical stitches and pale scar tissue, long yellow toenails, the foot planted flat and bearing weight as if alive`

### C4 · Pisadeira (Projeto Vigília) — ep. 5
**O errado:** velha magra demais, braços e pernas **compridos demais para o corpo**, agachada de joelhos na
altura dos ombros como um gafanhoto, em cima do peito de quem dorme. Os olhos refletem o flash em vermelho.
> `an extremely thin old woman, grey skin stretched over a visible spine and ribs, long tangled dirty grey hair hanging over her face, arms and legs far too long for her small body, fingers twice the normal length with long curved filthy fingernails, crouching with her knees pulled up to her shoulders like a grasshopper, mouth open in a toothless grin, wearing a stained shapeless nightgown, two small eyes reflecting the camera flash red`

### C5 · Labatut — ep. 6 *(conferir detalhes da lenda antes)*
**O errado:** gigante de 4 m coberto de cabelo até o chão, **um olho só** no meio da testa, presas, pés redondos
como pilões. Quase sempre visto **longe**, para dar escala.
> `a giant about four meters tall, shaped roughly like a hunched man, the whole body covered in long matted reddish-brown hair hanging to the ground, one single large eye in the center of the forehead and no other eyes, a wide mouth with two long tusk-like teeth, arms reaching below the knees, round flat feet like stone pillars with no toes`

### C6 · Ipupiara (Espécime nº 1) — ep. 7
**O errado:** meio homem, meio leão-marinho, **conservado em sal desde 1564**. Mãos humanas com membrana. Os olhos
humanos meio abertos.
> `the salted preserved body of an unknown marine humanoid about three meters long, its shape between a man and a sea lion, wrinkled grey-brown skin crusted with salt, coarse bristles on the face like a seal's whiskers, a human-like chest, long arms ending in human hands with webbing between the fingers and black nails, the lower body tapering into a thick seal-like tail, a flat face with a wide lipless mouth and small human eyes half open`

### C7 · O Inquilino (Projeto Inquilino) — ep. 8
**O errado:** alto demais para a casa, **a cabeça deitada de lado contra o teto**, veste a roupa de alguém da
família (curta demais), braços até abaixo dos joelhos, um olho só.
> `a very tall thin man-shaped figure about 2.5 meters tall, too tall for the room so its head is bent sideways against the ceiling, wearing a borrowed striped cotton pajama shirt with the sleeves far too short, arms extremely long and thin reaching below its knees, fingers twice the normal length, a long thin neck, a pale waxy expressionless face with smooth skin where the eyes should be and one single eye in the middle of the forehead`

---

## 2. Episódio 1 — **Abrigo 7** (lista completa)

**Ambiente fixo:** base subterrânea de concreto cru, 1973–1985. Corredores compridos, portas de aço grossas com
visor pequeno e trava de alavanca, lâmpadas fluorescentes em grade, canos no teto, piso de cimento com faixa
amarela gasta, umidade escorrendo. Cores (quando tem cor): verde-hospital desbotado e cinza.
> Trecho fixo do ambiente: `underground concrete facility built in the 1970s, long raw concrete corridors, heavy steel cell doors with a small viewing slot and a lever lock, caged fluorescent tube lights, pipes along the ceiling, worn yellow stripe painted on the cement floor, water stains running down the walls`

| Código | Mídia | Cena (colar + trecho do ambiente quando tiver + bloco + final) |
|---|---|---|
| A01 | M-16MM | Aerial view at dusk of a huge flat-topped mountain range rising over dry savanna in central Brazil, steep red cliffs, a thin dirt road reaching the foot of the cliffs where a small square concrete entrance is cut into the rock, no people |
| A02 | M-ARQ | 1973 inauguration in front of a concrete tunnel entrance cut into a red cliff, a row of men in dark suits and military officers seen from behind, faces not visible, a ribbon across the entrance, the tunnel completely dark inside |
| A03 | M-CFTV | *(ambiente)* An empty long corridor of the facility seen from the camera at one end, the far end disappearing into darkness, a row of identical steel doors on the left |
| A04 | M-ARQ | A small guard room deep underground: a metal desk with a 1980s military radio transmitter, a reel-to-reel tape recorder with the reels turning, an ashtray full of cigarette butts, a thermos and a tin cup of coffee, a clipboard, concrete walls, one bare bulb |
| A05 | M-CFTV | *(ambiente)* A steep concrete stairwell descending into the dark, four floors of landings visible below, a metal railing, the lowest landing completely black |
| A06 | M-CFTV | The same corridor as A03 during a power cut: only red emergency lights on, most of the corridor black, and one steel door halfway down is standing open |
| A07 | M-CFTV | Far at the end of the dark corridor, partly hidden behind the edge of an open door, + **C2 Capelobo** standing in profile so the long snout is visible, very small in the frame and blurred |
| A08 | M-CFTV | Close to the camera, at the bottom of the frame, the edge of a steel door and a + **mão da C7** (`an extremely long thin hand with fingers twice the normal length`) curling around the edge of the door from the dark side, the rest of the body not visible |
| A09 | M-ARQ | Inside a cell: a large rectangular open tank of cloudy salt water, salt crusted on its edges, the water disturbed, wet drag marks on the floor leading out of the open cell door *(sem criatura)* |
| A10 | M-ARQ | Inside a cell with a packed earth floor: the earth in a perfect human-shaped outline is cracked and dry while the rest is dark and wet, as if someone stood there for years, the door open *(sem criatura)* |
| A11 | M-ALBUM | 1986, a team in yellow raincoats and helmets with flashlights wading through a flooded corridor of the facility, seen from behind, flashlight beams in the dark, rows of open cell doors |
| A12 | M-ARQ | A long wall of steel cell doors photographed straight on, most of them standing open and dark inside, a few still closed, puddles on the floor |
| A13 | M-CFTV | **(final)** A cell seen through its small viewing slot from outside, the slot frames darkness, and in the darkness only + **olho único da C7** (`one single human eye in the middle of a pale forehead, very close`) catching the light, nothing else visible |

---

## 3. Episódios 2 a 8 — cenas-chave (a lista completa de cada um vem junto com o roteiro)

### Ep. 2 · Encourados — BR-364, Rondônia, 1986 · mídia **M-ALBUM**
**Ambiente:** estrada de terra vermelha, casa de madeira de colono, varanda, floresta derrubada e queimada ao fundo,
chuva. `red dirt road in the Amazon frontier, a simple wooden settler's house on short stilts with a porch, burnt cleared forest behind, rainy season, red mud everywhere`
| Código | Cena |
|---|---|
| E01 | Six figures in a straight line on the red dirt road in the rain at dusk, far from the camera, + **C1** (all six identical), the road muddy and wet everywhere except a dry patch under each of them |
| E02 | Family birthday table on a wooden porch, a cake, children's hands at the edge of the frame, and in the background at the edge of the yard + **C1** standing at attention, slightly out of focus |
| E03 | Close flash photo at night through a window screen: + **C1**, face and chest, standing a meter outside the window, perfectly still |
| E04 | Morning, the empty road, six dry man-shaped patches in the red mud, rain falling around them *(sem criatura)* |

### Ep. 3 · A Casa de Repouso — São Luís, 1990 · mídia **M-HI8**
**Ambiente:** casarão colonial de azulejos portugueses virado asilo, pátio interno com mangueira, corredores com
camas de ferro, ventilador de teto, umidade. `old colonial mansion in São Luís covered in blue and white Portuguese tiles turned into a nursing home, inner courtyard with a mango tree, long ward with iron hospital beds, ceiling fans, peeling paint, humid tropical night`
| Código | Cena |
|---|---|
| K01 | Night, the long ward of iron beds, one bed at the end empty with the sheets pulled toward the open window *(sem criatura)* |
| K02 | The inner courtyard at night from a second-floor balcony, under the mango tree + **C2** standing still, its snout pointed up at the camera |
| K03 | Hallway with tiled walls, + **C2** walking away from the camera, bent under the ceiling, the hospital gown hanging off its back |
| K04 | Dawn at the edge of the forest behind the building, a pair of hospital slippers neatly placed side by side on the grass, long claw scratches on the tree trunk above *(sem criatura)* |

### Ep. 4 · A Perna — Recife, 1975 · mídias **M-JORNAL** e **M-ARQ**
**Ambiente:** ruas de pedra do Recife Antigo à noite, sobrados coloniais, lampião de rua, canal. `cobblestone street in old Recife at night, colonial townhouses with balconies, a single old street lamp, a canal at the end of the street`
| Código | Cena |
|---|---|
| P01 | (M-JORNAL) A narrow cobblestone street at night under a street lamp, + **C3** standing in the middle of the street, small in the frame, blurred as if moving |
| P02 | (M-ARQ) Laboratory photo 1974: + **C3** lying on a steel autopsy table, held down by three leather straps, a ruler beside it for scale |
| P03 | (M-ARQ) A wooden front door kicked in from outside, the panel cracked in the shape of a huge bare footprint *(sem criatura)* |
| P04 | (M-ARQ) An empty steel table with three broken leather straps hanging off it, the room dark *(sem criatura)* |

### Ep. 5 · Vigília — 1972 · mídia **M-ARQ** (e **M-ALBUM** em 1985)
**Ambiente:** cela pequena de interrogatório, parede de azulejo branco até a metade, cama de ferro, lâmpada nua.
`small windowless cell with white tiles halfway up the wall, an iron cot with a thin mattress, a single bare bulb, a drain in the floor`
| Código | Cena |
|---|---|
| V01 | Iron cot with a sleeping man under a thin blanket seen from the door, his face turned away, + **C4** crouched on top of his chest, looking at the camera |
| V02 | Close-up from the cot's side: + **C4** only the long fingers resting on the sleeper's throat, nails curved |
| V03 | (M-ALBUM, 1985) A middle-class bedroom with flowered wallpaper, a man asleep in a double bed, + **C4** crouched on the headboard above him, half in shadow |
| V04 | The same 1985 bedroom in the morning, the bed empty, long scratches across the headboard *(sem criatura)* |

### Ep. 6 · Apodi — Chapada do Apodi, 1974 · mídia **M-16MM**
**Ambiente:** caatinga seca, chapada plana sem fim, mandacaru, céu branco, expedição com jipe e barracas.
`dry caatinga scrubland on an endless flat plateau in northeast Brazil, mandacaru cactus, grey thorny bushes, white burning sky, an expedition camp with a 1970s jeep and canvas tents`
| Código | Cena |
|---|---|
| L01 | Expedition camp at noon, men in khaki seen from behind looking at the horizon *(sem criatura)* |
| L02 | On the far edge of the plateau, tiny against the white sky, + **C5** standing still, taller than the trees around it, shimmering in the heat |
| L03 | A man's boot beside a huge round footprint in the dry ground, as wide as a car tire *(sem criatura)* |
| L04 | Night, the camp lit only by a lamp, at the edge of the light + **C5** only its legs and hair visible, the rest above the frame |

### Ep. 7 · Espécime nº 1 — 1564 / 1985 · mídias **M-GRAVURA** e **M-ARQ**
| Código | Cena |
|---|---|
| I01 | (M-GRAVURA) A 1564 beach scene: a Portuguese man with a sword facing + **C6 (vivo, de pé na areia)**, an Indigenous man in the background pointing, waves |
| I02 | (M-ARQ) + **C6** lying in a long steel tank of cloudy salt water in a concrete room, a scientist's gloved hand holding a measuring tape at the edge of the frame |
| I03 | (M-ARQ) Close-up of + **C6** webbed human hand gripping the edge of the steel tank |
| I04 | (M-CFTV) The tank room in red emergency light, the tank empty, a wet trail on the floor *(sem criatura)* |

### Ep. 8 · O Inquilino — casas de família, anos 70 · mídia **M-ALBUM** (versão 1970s)
**Ambiente:** casa simples de família brasileira dos anos 70: sala com sofá de napa, cortina de crochê, quadro de
santo, TV de madeira. `simple 1970s Brazilian family home, living room with a vinyl sofa, crochet curtains, a framed saint picture, a wooden television set, ceiling light with a glass shade`
| Código | Cena |
|---|---|
| N01 | Family Christmas photo on the sofa, five people seen with faces turned or out of focus, and standing behind the sofa + **C7**, the top of the head cut off by the frame |
| N02 | Dark hallway at night lit only by the TV glow from another room, + **C7** standing at the end, head bent against the ceiling |
| N03 | Child's bedroom at night, a small bed, + **C7** bent over it, only its long arms and hands reaching into the light |
| N04 | The same family photo as N01 years later, same sofa, one person fewer, and an empty space where someone used to sit *(sem criatura)* |

---

## 4. Ordem sugerida
1. As 7 fichas (prompt "F": use a descrição fixa + `standing in a plain empty concrete room, full body visible, photographed straight on for an institutional record` + **M-ARQ** + final).
2. Ep. 1 completo (A01–A13), porque abre a série e serve de trailer.
3. As cenas-chave dos outros, conforme os roteiros forem saindo.
