# Refúgio 16-Bit (TikTok @refugio16bit) — animações de pixel art em loop

- `animar.py cenas/<cena>.py saida.mp4 --segundos=12` → loop perfeito de 12 s em 1080×1920 (sem som:
  o som é colocado no próprio TikTok). Para postar: repetir 2× (24 s) com `ffmpeg -stream_loop 1 ... -t 24`.
- `--previa` gera 4 quadros soltos para conferir antes do render (~25 s por cena).
- Cada cena (`cenas/*.py`) lista os efeitos com coordenadas em % da imagem:
  `agua` (ondulação + brilhos, com áreas `menos` para não entortar barco/pedras/cascatas), `cascata` (faixas de
  brilho descendo só na espuma), `brilho` (sol, lampiões, janelas), `fumaca`, `passaros`, `particulas`
  (pétalas/folhas), `vagalumes`, `borboletas`, `respira` (luz geral).
- Imagens em `imagens/` (o usuário gera com o prompt base de pixel art 16-bit, 9:16).
- `lofi.py` gera trilha lo-fi original em loop — o usuário prefere usar som do TikTok (29/11).
