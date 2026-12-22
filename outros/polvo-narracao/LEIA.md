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

## Cenário refeito (v2)
O usuário achou o fundo do mar mal acabado perto da coruja. O que a coruja tem e faltava aqui, agora em `desenho/55-recife.js`:
- **uma luz que manda em tudo** (o clarão do sol na superfície vista de baixo): halo, raios, brilho na areia e contorno claro dos bichos vêm dele;
- **quatro planos com névoa entre eles**, silhueta miúda e densa (no papel dos pinheiros), laterais altas e moldura escura fora de foco;
- **corais com contorno, sombra, base e luz em passadas separadas**; pedras facetadas; areia quente com ondas quebradas (ondas contínuas azuis viram "água");
- animais com luz do cenário (`emCamada` + `iluminar`): tubarão-de-pontas-negras, peixe-palhaço, cirurgião, borboleta e cardume;
- chave de `textura()` e de `camada()` não pode ter o mesmo nome: uma apaga a outra.
O render vai para `/dev/shm` (disco cheio); o som aprovado é copiado sem mexer.

## Correções (v3)
- **Nada de disco de sol/lua no fundo do mar** (o usuário apontou que não faz sentido): superfície ondulada vista de baixo, raios
  descendo e um arco de pedra do recife (`arcoRecife`). Sem pontos dourados de vaga-lume: `neveMar` (partículas claras).
- **Peixe tremendo:** a fase do balanço usava `x`, que anda. Usar sempre fase fixa por bicho, nunca a posição.
