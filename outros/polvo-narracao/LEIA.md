# Polvo: como ele some (55,8 s, explicativo, mesmo estilo do farol, falcão e coruja)

- **Imagem:** motor Farol 0.6 em `/tmp/claude-0/outros/motor-polvo` (cópia em `previas/outros/polvo/motor_polvo.zip`). Cenas em
  `src/desenho/60-polvo.js` (personagem, recife) e `65-prancha.js` (5 pranchas técnicas, tubarão, visão do polvo).
- **Voz:** Sadaltager, `gerar_narracao.py` numa chamada só, `recortar_direcao.py` tira a direção lida em voz alta. Nada esticado.
- **Música:** ACE-Step com `capMusica.txt`/`letraMusica.txt`, 88 BPM, Ré maior, seed 2 de 60 s (`nivelar.py` sobe só a introdução).
  Letra só com "[instrumental]" gera música que morre no meio: usar sempre as partes marcadas "continuous".
- **Sons:** `baixar_efeitos.py` (Sonniss), filtrados até 3 kHz para nunca lembrar estática.
- **Montagem:** `montar.py VIDEO_MUDO NARRACAO MUSICA SAIDA`. Resultado: -14,2 LUFS, LRA 3,6.
- **Capa:** `../farol-narracao/capa.py QUADRO BASE "Como o polvo some" "na sua frente?" polvo`.

Fontes: ocean.si.edu, PMC6059360 (papilas, sépia), scientificamerican.com (visão), PMC4448664, eLife 110074 (músculos radiais).
