# Poraquê: "Como um peixe solta 860 volts?" (vídeo de 65 s, 1080x1920, 60 qps)

- **Motor:** `/tmp/claude-0/outros/motor-poraque` (base do motor do polvo + `desenho/` + `projeto.json`). `node compilar.cjs`; folha de quadros: `node folha2.cjs SAIDA.png LARGURA CENA:SEGUNDO ...`; filme: `node render.cjs --silencio --nucleos 3 --saida X.mp4`.
- **Peixe:** `py/peixe.py` pinta a pele, a nadadeira e o corte (reto, 3600x560); `10-peixe.js` dobra tudo pela espinha numa malha. No close usa-se `perto.png` (pele suavizada na horizontal), senão o contorno serrilha.
- **Cenário:** `py/pintar.py` (Dreamshaper 8 LCM, local e gratuito) e `py/ampliar.py` (Real-ESRGAN anime). As 5 pinturas prontas ficam em `assets/` do motor.
- **Som:** `gerar_narracao.py` (Sadaltager, uma chamada) -> `recortar_direcao.py` -> `montar.py VIDEO VOZ MUSICA SAIDA`. Música própria (ACE-Step, `capMusica.txt`/`letraMusica.txt`). Efeitos: água e baque grave submerso (`baixar_efeitos.py`), nunca estalo ou chiado.
- **Emenda da música:** a semente 2 tinha 2,5 s de silêncio aos 42 s; `emendar.py` tira o buraco batida com batida (`PQ_final.flac`).
- **Resultado:** `previas/outros/poraque/Poraque_narrado.mp4` (-14,4 LUFS, LRA 4,3, pico -1,7 dBFS).
- **Regras:** a descarga sai do corpo inteiro, nunca da boca; nenhum raio na frente do rosto ou do título.
- **Fatos:** 860 V em E. voltai (pbs.org/wgbh/nova); 3 órgãos em cerca de 80% do corpo e respiração de ar obrigatória (nationalzoo.si.edu/node/10093); Sachs atrás do principal e Hunter embaixo (PMC8973549); célula de cerca de 0,15 V (physicsbook.gatech.edu); sobe a cada 10 min mais ou menos (nhm.ac.uk); trava a presa em 3 a 4 ms e usa pulsos fracos para sentir (doi.org/10.3389/fnint.2019.00023).
