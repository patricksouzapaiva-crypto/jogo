# Piloto "Animais Com Superpoderes Que Parecem Mentira" — abertura + tamarutaca

Ordem para refazer (tudo sai em `/dev/shm/pil/`, nada de mídia no git):

1. `gerar_narracao.py voz.wav Achird` (uma chamada). O modelo costuma ler a instrução em voz alta antes do texto: cortar no silêncio antes de "Em abril". Voz definitiva guardada em `/tmp/claude-0/outros/piloto-superpoderes/voz-definitiva.wav`. `tempos.py` gera `voz.json` com o tempo de cada palavra.
2. Animação: `recife169.py placas`, `ator.py CENA`, `recife169.py soco 105 199 1`. O mascote (boneco de palito de bigodão com a lâmpada flutuando numa cavidade em forma de lâmpada, na diagonal da cabeça) é desenhado em `graficos/cenas.js`: `ideia`, `susto`, `corre`, `feliz`.
3. `sons_piloto.py` (gravações Sonniss) e música local ACE-Step (`capMusica.txt`, `letraMusica.txt`).
4. `montar_video.py voz.json video.mp4` — a decupagem está em `roteiro_corte.py`: cada plano começa numa **palavra** da narração, então trocar a voz reposiciona tudo. `--planos` gera folhas de conferência.
5. `mixar.py voz.wav musica.wav trilha.wav`.

## Se a máquina reiniciou
`bash preparar.sh` (baixa tudo e devolve a animação guardada em `/tmp/claude-0/outros/piloto-superpoderes/`). Se faltar animação: `refazer.sh`; depois `guardar.py guardar`. Música atual: uma por capítulo, `trilha.py trilha/tamarutaca.json` + `TRILHA=1 NIVEL_MUSICA=-29.5 mixar.py` (estudo e crédito obrigatório em `../canal-curiosidades/ESTUDO_TRILHA.md`; faixas em `/tmp/claude-0/outros/piloto-superpoderes/kml/`). Recusadas: `capMusica.txt` (batidinhas agudas) e `capMusicaA.txt` (lo-fi). Narrações dos outros casos: `narrar_caso.py`, brutas em `bruto-c{5,4,3,2,F}.flac` na mesma pasta (cortar a instrução lida antes de cada texto; no caso 2, conferir a última frase, que sai repetida).

## Caso 5: coruja
`corte_coruja.py` (decupagem) + `graficos/cenas_coruja.js` (sítio, jantar, mapas, asa, pantógrafo, túnel) + `ator_coruja.py` (10 cenas da suindara e do camundongo) + `cenario_sala.py`.
Montar: `CORTE=corte_coruja python3 montar_video.py voz-c5.json saida.mp4`; som: `trilha.py trilha/coruja.json` + `TRILHA=1 NIVEL_MUSICA=-29.5 mixar.py`.
Filme: House on Haunted Hill, 1959 (domínio público nos EUA, archive.org `house_on_haunted_hill_ipod`), em `/dev/shm/cin/hh/hh.mp4`; trechos em `cin/t_hh_*.mp4`.

## Caso 4: falcoa
`corte_falcao.py` (decupagem) + `graficos/cenas_falcao.js` (cabine, queda, chão do alto, sala, janela, freezer) + `ator_falcao.py` (13 cenas da falcoa; `montar_video.py` agora move, escala, gira e espelha o ator pelo 4º item de `at()`).
Montar: `CORTE=corte_falcao python3 montar_video.py v4.json saida.mp4`; som: `trilha.py trilha/falcao.json` + `TRILHA=1 NIVEL_MUSICA=-29.5 mixar.py voz-c4.wav`.

## Caso 2: poraquê
`corte_poraque.py` + `graficos/cenas_poraque.js` (lagoa de 1800, rio barrento, barriga do cavalo, laboratório, salto, medição, bateria, tomadas) + `ator_poraque.py` (7 cenas) + `sons_poraque.py` (choque e zumbido graves, sem chiado). Gravura: `gravura.sh`. Som: `trilha/poraque.json`, voz `voz-c2.wav`.

## Encerramento e vídeo inteiro
`corte_encerramento.py` + `graficos/cenas_encerramento.js`; `trilha/encerramento.json`, voz `voz-cF.wav`. `juntar.py saida.mp4` monta o episódio completo na ordem 5, 4, 3, 2, 1.

## Créditos
- Vídeos reais (Pixabay): Jackdrafahl (tamarutaca), NickyPe (coruja), scualomundo (falcão), Vimeo-Free-Videos (polvo, raio), Kanenori (trem), Turkuphoto (cavalos), caelan (aquário), aerofotografialincoln (carnaval), oadtz (tubarão), fspikcat (gatinhos), castellinicola (olho). Caso da coruja: NickyPe (pombos e suindara no escuro), Dx21 (pombo), federicomaderno e danydory (camundongos), mhardy62 e 魔理沙のズボラ飯 (trem-bala), mda621326 (coruja do binóculo), vídeo 138891 (bando). Caso da falcoa: scualomundo (peregrino), BeautifulHD (falcão peneirando), RoyBuri (aviãozinho), Trek_Jason (asa e nuvem), ucuzucuyorum (criança com avião de brinquedo), Lolame (pintinhos), Nova2000 (morangos).
- Filmes em domínio público, só imagem: *Viagem à Lua* (1902), *The Champion* (1915), *Nosferatu* (1922), *Safety Last!* (1923), *Steamboat Bill, Jr.* (1928), *The Electric Eel* (anos 1950), *A General* (1926), *High Altitude Balloon / Projeto Excelsior* (Força Aérea dos EUA, 1960).
- Caso do poraquê (Pixabay): vídeos 386858, 83830, 223666, 223667 (cavalos), 28067 (raios), 215919 (rio no Amapá). Gravura de 1843: *The Naturalist's Library*, vol. XL, R. H. Schomburgk (domínio público, archive.org `fishesofbritishg02scho`).
- Mapa: Natural Earth (domínio público). Fontes OFL: Erica One, Bricolage Grotesque, Big Shoulders. Sons: Sonniss GDC.

## Bônus: besouro-bombardeiro (para passar de 10 minutos) e capa nova
`corte_besouro.py` + `graficos/cenas_besouro.js` (besouro por dentro, Darwin, sapo, relógio de 88 min, dez sapos) + `trilha/besouro.json`, voz `voz-cB.wav`. Entra entre o poraquê (nº 2) e a tamarutaca (nº 1). Material real: `baixar_besouro.sh`.
- Vídeo real do sapo e do jato: Sugiura e Sato, 2018, Biology Letters (CC BY 4.0), figshare 5844900 e 5844915.
- Fotos iNaturalist: 346377772 e 346377773 (CC0); 73267799, Robert Taylor (CC BY); 293180200, Justin Williams (CC BY).
- Capa: `capa_foto.py a saida.png`: rã de Jack Hamilton (Unsplash) com a boca aberta por deformação da foto + besouro de Justin Williams.
- Capa da tamarutaca boxeadora: `capa_soco.py saida.png` (recortes: `recorta_soco.py`). Fotos em `/dev/shm/capa3`: `o/091.jpg` tamarutaca, Borja Fierro-Leva, iNaturalist 568120403 (CC BY); `luva.jpg` e `luva2.jpg`, Stefan Vibes (Unsplash photo-1792775786712-75c722cb073b e photo-1792775786684-ba48bdca7387), só as luvas; `trinca.jpg`, Leftfield Corn (Unsplash photo-1767044202331-c3a0a7cbdf43); `furo.jpg`, Pierre Bamin (Unsplash photo-1759153024412-3a8bbbc7a446); `cacos.jpg`, 412designs (Pixabay 3061610).

## Capa da tamarutaca, versão 2 (dedo x vidro)
`bash baixar_capa3.sh && python3 capa_dedo.py /dev/shm/k/A.png` (gera também `A_p.jpg`, 1280x720). Substitui `capa_soco.py` (luvas), recusada.
Fotos: tamarutaca de William Warby (Unsplash), vidro da Unsplash, dedo e cacos da Pixabay; licenças livres, sem crédito obrigatório. Montagem: o dedo e o vidro não estavam na foto original.

## Capas em desenho (versão 3)
A capa com foto e dedo (`capa_dedo.py`) também foi recusada. A capa do Fala Sério para este tema é desenho de contorno grosso em dois painéis; seguimos a receita, com personagens nossos.
`python3 capa_desenho.py A|B /dev/shm/q/A.png` (gera também `_p.jpg`, 1280x720; ~3 s). A: tamarutaca fofinha | furiosa atravessando o vidro. B: "SEU SOCO" (boneco) | "O SOCO DELA". Tudo desenhado por código; nenhuma foto, nenhum crédito.

## Capa "Poderes reais" (versão 4, trio de heróis)
Análise de 36 vídeos longos do tema por views/inscritos: os canais pequenos que estouraram em 2026 usam fundo branco, trio de bichos em desenho detalhado, pose de herói e texto curto preto e vermelho. `bash baixar_capa4.sh`, `python3 hq.py cor1` e `python3 hq.py pol1` (foto vira traço de HQ), `python3 capa_herois.py saida.png` (~10 s; gera `_p.jpg`).
Fotos: cabeça da tamarutaca, Borja Fierro-Leva, iNaturalist 568120403 (CC BY, **exige crédito na descrição**); coruja, James Lee, e polvo, Serena Repice Lentini (Unsplash); corpo, OpenClipart-Vectors (Pixabay).

## Capa ilustrada (versão 5, sem montagem)
A pedido do dono ("refaça sem montagem, crie uma imagem mesmo do bicho como um super herói"). Ilustração criada inteira pelo gerador local (`outros/estudio/imagem`): `pedidos/c1.txt` semente 3 com `rh.png` (recorte da foto 568120403) de guia = capa 1; `pedidos/p4.txt` semente 1 com `rt.png` = capa 2. Depois `amplia.py` e `capa_letreiro.py`:
- 1: `capa_letreiro.py b1x.png saida.jpg 205 312 .95 188 "415,140;945,248;590,262"`
- 2: `capa_letreiro.py a4x.png saida.jpg 215 312 .95 188 "868,230;614,220;602,230"`

Letreiro na fonte Bangers (OFL, repositório google/fonts, em `/dev/shm/g/f`). Artes sem letreiro: `/tmp/claude-0/outros/piloto-superpoderes/ilustracao-*-base.png`.

**Capa oficial escolhida pelo dono (24/12/2026): a 2** (`CAPA-OFICIAL.jpg`). Episódio fechado: vídeo e capa aprovados.
