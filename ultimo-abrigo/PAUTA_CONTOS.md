# Contos do Abrigo — pauta aprovada (15/12/2026)

Formato (usuário): **5 contos por episódio**, narração bem calma e relaxante, gravuras ukiyo-e bonitas,
câmera 2.5D calma (molde: `contos-02/`). Sai aos domingos, junto com o Registros do Abrigo.

## #3 — Contos de Inverno · DOM 20/12 → EM PRODUÇÃO (`contos-03/`)
1. O Futon de Tottori · 2. A Mulher do Pingente de Gelo (Tsurara-onna) · 3. A Cascata do Fantasma (Yūrei-daki)
· 4. Os Seis Jizō de Chapéu de Palha (Kasa-jizō) · 5. A Mãe que Comprava Doces (Kosodate-yūrei / Ame-kai yūrei)

## #4 — A Última Noite do Ano · DOM 27/12 (guardado)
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

## REGRA DA TRILHA (usuário, 15/12: "esses episódios a trilha deve ser com instrumentos japoneses sempre")
- Só instrumentos JAPONESES gravados de verdade: koto, shakuhachi, shamisen, bonshō (sino de templo), rin.
  Nada de piano, harpa, cordas ocidentais, sintetizador ou amostra "processada/esticada".
- Composição de verdade (melodia nas escalas miyako-bushi / yo, baixo que se move, frases que respondem),
  nunca só um som contínuo. Sinos só pontuais.
- Gerador: `contos-03/trilha_c3.py` (v2). Fontes conferidas: koto RutgerMuller (Freesound 364807/365215/365242),
  shakuhachi 159550, shamisen 365262, bonshō 397352, rin 885478 — todos CC0.

## REGRA DAS VELAS (usuário, 15/12: "é exatamente isso que eu quero")
A contagem aparece na NARRAÇÃO e no VÍDEO, sempre.
- Abertura: a sala das cem velas (`contos-02/abertura/velas.py`, EP = número do episódio) parada, com 100 − 5·(EP−1)
  acesas e as apagadas frias na frente; o Vigia diz quantas histórias já foram contadas e quantas velas restam.
- Fecho: as 5 do episódio se apagam uma a uma e aparece "百物語 · 第N夜 / Restam X velas."; o Vigia diz o número.
- #3: 90 → 85 · #4: 85 → 80 · #5: 80 → 75.
