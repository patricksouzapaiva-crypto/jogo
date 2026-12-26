# Contos do Abrigo — pauta aprovada (15/12/2026)

Formato (usuário): **5 contos por episódio**, narração bem calma e relaxante, gravuras ukiyo-e bonitas,
câmera 2.5D calma (molde: `contos-02/`). Sai aos domingos, junto com o Registros do Abrigo.

## #3 — Contos de Inverno · DOM 20/12 → EM PRODUÇÃO (`contos-03/`)
1. O Futon de Tottori · 2. A Mulher do Pingente de Gelo (Tsurara-onna) · 3. A Cascata do Fantasma (Yūrei-daki)
· 4. Os Seis Jizō de Chapéu de Palha (Kasa-jizō) · 5. A Mãe que Comprava Doces (Kosodate-yūrei / Ame-kai yūrei)

## #4 — A Última Noite do Ano · DOM 27/12 21h → AGENDADO (https://www.youtube.com/watch?v=SQ3uJpo370M; `contos-04/`)
1. Os Namahage e os 999 degraus (Oga, Akita) — os demônios que tinham uma noite para construir a escadaria
2. As raposas de Ōji — os fogos de raposa na noite de Ōmisoka (gravura de Hiroshige, *Cem Vistas de Edo*, 1857)
3. O hóspede da última noite (Ōmisoka no kyaku) — o casal pobre que abre a porta para um viajante sujo
4. O fogo que não podia apagar (Ōmisoka no hi) — a noiva que guarda a brasa e aceita um caixão de um estranho
5. Os Toshidon (Koshikijima, Kagoshima) — os visitantes de nariz comprido que descem do céu

## #5 — As Coisas Esquecidas · DOM 03/01 (guardado)
Gancho: a limpeza de fim de ano (susuharai); as lendas dizem que objetos jogados fora ganham alma.
1. Os Tsukumogami (*Tsukumogami-ki*, a procissão dos objetos abandonados)
2. O quimono amaldiçoado (Hearn, "Furisode", 1894) e o grande incêndio de Meireki, 1657
3. O espelho e o sino (Hearn, "Of a Mirror and a Bell", *Kwaidan*, 1904)
4. A pintura de Kwashin Koji (Hearn, "The Story of Kwashin Koji", *A Japanese Miscellany*, 1901)
5. As sandálias que cantavam (Bake-zōri, conto popular)

Já contados (não repetir): Mujina, Yuki-onna, Rokurokubi, Hōichi, Okiku (#1) · Chawan no naka, Kikuka no chigiri,
Wakai, Hōmurareta himitsu, Akinosuke (#2).

## REGRA DA TRILHA (usuário, 15/12)
- A base é SEMPRE a trilha do Contos #2 (`contos-02/trilha.py`, "quase perfeita"), com melhorias pontuais por episódio.
  A versão só com koto/shakuhachi/shamisen foi recusada ("não gostei").
- #3 APROVADO (15/12: "aprovado"): `contos-03/trilha_c3.py` = trilha do #2 + shakuhachi gravado (Freesound 159550)
  + ambiente da estação (inverno: vento, lareira, pinheiros, nevasca, cascata; sem grilos) + uma cor por conto
  + koto um pouco mais presente nos respiros da voz.
- Próximos episódios: copiar o trilha_c3.py e trocar só CAMAS (ambiente) e COR (cor de cada conto).

## REGRA DAS VELAS (usuário, 15/12: "é exatamente isso que eu quero")
A contagem aparece na NARRAÇÃO e no VÍDEO, sempre.
- Abertura: a sala das cem velas (`contos-02/abertura/velas.py`, EP = número do episódio) parada, com 100 − 5·(EP−1)
  acesas e as apagadas frias na frente; o Vigia diz quantas histórias já foram contadas e quantas velas restam.
- Fecho: as 5 do episódio se apagam uma a uma e aparece "百物語 · 第N夜 / Restam X velas."; o Vigia diz o número.
- #3: 90 → 85 · #4: 85 → 80 · #5: 80 → 75.

## Efeitos do Contos #3 (ElevenLabs, 16/12; ver video/painel/sons/BIBLIOTECA_SFX.md)
Sempre baixos e sem susto, por cima da cama de inverno:
- 5 velas apagando no fecho: `objetos/vela_apagando_sopro` (um por vela, com variações de tom e volume)
- Abertura do livro: `objetos/pagina_livro_antigo` e `livro_antigo_fechando` no fim
- Futon: `contos/porta_shoji_deslizando`, `contos/chaleira_ferro_fogo`
- Pingente de gelo: `contos/gelo_estalando`, `contos/pingente_gelo_caindo`
- Jizō: `contos/passos_neve_lentos`, `contos/pedra_arrastando_leve` (as estátuas andando)
- Mãe: `contos/passos_neve_lentos`, `contos/chaleira_ferro_fogo`

## #5 — As Coisas Esquecidas · DOM 03/01 → EM PRODUÇÃO (`contos-05/`)
- Roteiro aprovado (26/12).
- Trilha e voz aprovadas (26/12: "aprovado trilha e voz, sempre mantendo esse tom calmo"): `trilha_c5.py`, com a chuva gravada do #2 e o braseiro.
- Narração em /tmp/claude-0/contos5/narr. O conto 4 e o fecho foram gravados no flash-lite-tts, porque a cota do flash acabou.
- REGRA DA VOZ: sempre o mesmo tom calmo, baixo e devagar; nunca mexer no tom.
- Falta: as imagens (`PEDIDO_IMAGENS.md`), as animações e a montagem.
- 26/12: as 44 imagens chegaram (Drive 1OdOeLsV5PfCkM36riiVkvi6AX-amoeQq), conferidas sem refazer nenhuma. `PEDIDO_ANIMACOES.md` tem 16 cenas.
- 26/12 (noite): imagens ampliadas; peças prontas (livro, 4 transições, encerramento, sala parada com 80, fecho 80 → 75); 25 cenas na câmera plana; trilha e mix prontos (−20,2 LUFS, sem silêncio). Faltam só os 16 clipes do usuário → `/tmp/claude-0/contos5/anim/<k>.mp4`; depois `montar.py secoes 2` e `juntar`.
