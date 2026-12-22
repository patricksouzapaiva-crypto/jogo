# Tamarutaca: "Um camarão que quebra vidro com um soco?" (teste de visual)

- **Motor:** `/tmp/claude-0/outros/motor-tamarutaca` (base do motor do poraquê). `node compilar.cjs`; `node folha2.cjs SAIDA.png 1080 0:2.5` (abertura) ou `1:5.2` (braço).
- **Peças com volume:** `python3 py/pecas.py` (2 s) infla cada silhueta, calcula a luz e grava em `/dev/shm/tam/pecas` (`assets` aponta para lá; refazer se a máquina reiniciar e copiar `cenarios/*.jpg` de volta).
- **Esqueleto:** `10-tamarutaca.js`: coluna livre, braços (ângulos aM/aP), patas, nadadeiras, olhos e antenas animáveis. Peça virada para a esquerda é espelhada para a luz continuar vindo de cima.
- **Cenário:** `py/pintar.py recife 1,2` + `py/ampliar.py` (local, gratuito).
- **Fatos:** 12 a 23 m/s, mola em sela, travas e bolhas de cavitação (doi.org/10.1038/428819a, newsarchive.berkeley.edu 21/04/2004, pateklab.biology.duke.edu); martelo em camadas (nature.com/articles/s41563-020-0768-7, purdue.edu 2018); cores (animaldiversity.org).
- **Falta:** aprovação do visual, demais cenas, narração, música e sons.
