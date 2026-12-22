# Poraquê: "Como um peixe solta 860 volts?" (teste de visual)

- **Motor:** `/tmp/claude-0/outros/motor-poraque` (base do motor do polvo + `desenho/`). `node teste.cjs abertura|anatomia TEMPO LARGURA SAIDA.png rio_1`.
- **Peixe:** `py/peixe.py` pinta a pele, a nadadeira e o corte (reto, 3600x560); `10-peixe.js` dobra a pele pela espinha numa malha.
- **Cenário:** `py/pintar.py` (Dreamshaper 8 LCM, local e gratuito), semente 1 de "rio". As texturas ficam em `/dev/shm/por`, com cópia em `assets/` do motor.
- **Fatos:** 860 V em E. voltai (pbs.org/wgbh/nova), 3 órgãos em cerca de 80% do corpo (nationalzoo.si.edu), Sachs atrás do principal e Hunter embaixo (PMC8973549), célula de cerca de 0,15 V (physicsbook.gatech.edu).
- A descarga sai do corpo inteiro, nunca da boca.
- **Falta:** aprovação do visual, demais cenas, narração, música e sons.
