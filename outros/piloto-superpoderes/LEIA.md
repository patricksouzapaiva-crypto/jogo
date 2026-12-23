# Piloto "Animais Com Superpoderes Que Parecem Mentira" — abertura + tamarutaca

Ordem para refazer (tudo sai em `/dev/shm/pil/`, nada de mídia no git):

1. `gerar_narracao.py voz.wav Achird` (uma chamada). O modelo costuma ler a instrução em voz alta antes do texto: cortar no silêncio antes de "Em abril". Voz definitiva guardada em `/tmp/claude-0/outros/piloto-superpoderes/voz-definitiva.wav`. `tempos.py` gera `voz.json` com o tempo de cada palavra.
2. Animação: `recife169.py placas`, `ator.py CENA`, `recife169.py soco 105 199 1`. O mascote (boneco de palito de bigodão com a lâmpada flutuando numa cavidade em forma de lâmpada, na diagonal da cabeça) é desenhado em `graficos/cenas.js`: `ideia`, `susto`, `corre`, `feliz`.
3. `sons_piloto.py` (gravações Sonniss) e música local ACE-Step (`capMusica.txt`, `letraMusica.txt`).
4. `montar_video.py voz.json video.mp4` — a decupagem está em `roteiro_corte.py`: cada plano começa numa **palavra** da narração, então trocar a voz reposiciona tudo. `--planos` gera folhas de conferência.
5. `mixar.py voz.wav musica.wav trilha.wav`.

## Se a máquina reiniciou
`bash preparar.sh` (baixa tudo e devolve a animação guardada em `/tmp/claude-0/outros/piloto-superpoderes/`). Se faltar animação: `refazer.sh`; depois `guardar.py guardar`. Música escolhida: `/tmp/claude-0/outros/musica-elegia/pilotob_s31.wav`, com `INICIO_MUSICA=1.3` na mixagem.

## Créditos
- Vídeos reais (Pixabay): Jackdrafahl (tamarutaca), NickyPe (coruja), scualomundo (falcão), Vimeo-Free-Videos (polvo, raio), Kanenori (trem), Turkuphoto (cavalos), caelan (aquário), aerofotografialincoln (carnaval), oadtz (tubarão), fspikcat (gatinhos), castellinicola (olho).
- Filmes em domínio público, só imagem: *Viagem à Lua* (1902), *The Champion* (1915), *Nosferatu* (1922), *Safety Last!* (1923), *Steamboat Bill, Jr.* (1928), *The Electric Eel* (anos 1950).
- Mapa: Natural Earth (domínio público). Fontes OFL: Erica One, Bricolage Grotesque, Big Shoulders. Sons: Sonniss GDC.
