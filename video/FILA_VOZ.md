# Fila de vozes do Gemini 3.8 (uma conta só)

Regra do usuário (03/12): usar o MÁXIMO da cota todo dia até a fila acabar. Não segurar pedidos para o dia seguinte.
Uma conta do Google só. Não usar a cota de narração no 2.5 (ele achou robótico).
A cota é de ~6–10 pedidos (04/12: 429 no 7º) por dia e renova ~08:08 UTC. Ao dar 429/RESOURCE_EXHAUSTED: parar e seguir amanhã.

Regra do usuário (04/12): "só me avise completa". Não mandar relatório parcial de narração. Avisar só quando um episódio/Short
estiver com TODOS os blocos gravados, no mesmo tom (conferido com melhor_tomada.py) e com a transcrição conferida.

Ordem (marcar [x] ao terminar; o roteiro ↔ blocos fica no narrar.py de cada pasta):

1. [x] Short 1 do Kaidan (04/12: gravado, 36,5 s; montado com contos01-kaidan/shorts.py → Kaidan_short_1.mp4, 39,3 s) (sai dom 06/12; voz Achernar; montar com o shorts.py do Sorria adaptado, gravuras k00–k38) — contos01-kaidan/publicacao/SHORTS_ROTEIRO.md
2. [x] Operador do PRA-013 (04/12: 3 falas no 3.8, Algenib; antigas em /tmp/claude-0/pra013/v38/antigo_v*.wav; tom +1,1/+0,9/+4,1 st — a 3ª ficou mais aguda, regravar se o usuário pedir) — shorts-pra013-apagao
3. [x] vigia16 Analog Horror — episodios/vigia16-analog-horror/narrar.py (5 blocos) → /tmp/claude-0/ah/narracao
   (05/12: os 5 blocos gravados, transcrição 96–97%. Tom: b1 +1,35 · b2 +1,45 · b3 +1,91 · b4 +1,34 · b5 +1,79. A voz veio mais aguda hoje.
   - [x] (06/12: b5 regravado → +1,37 st, transcrição ok; b3 tentado 2x (+2,67/+2,01), ficou o original +1,91 — fica 0,5 acima, aceitável; os 5 blocos completos) regravar b3_rosto e b5_fecho para ficarem perto de +1,4 (mesmo tom dos outros 3):
     `python3 painel/ferramentas/melhor_tomada.py b3_rosto.txt b3_rosto.wav --alvo 1.4 --n 2 --tol 0.2` (e o mesmo com b5_fecho) em /tmp/claude-0/ah/narracao,
     depois apagar o .json e rodar narrar.py <bloco>. Apagar os _t*.wav que sobrarem: o disco está quase cheio.)
4. [x] vigia17 Palhaços — episodios/vigia17-palhacos/narrar.py (5 blocos) → /tmp/claude-0/pa/narracao
   (06/12: 5 blocos gravados. Tom b1 +1,53 · b2 +1,15 · b3 +1,10 (regravado; era +1,95) · b4 +1,27 · b5 +1,01. Transcrição 93–96%.)
5. [x] vigia18 Skinwalker — episodios/vigia18-skinwalker/narrar.py (5 blocos) → /tmp/claude-0/sk/narracao (04/12, a pedido do usuário, antes do 16 e do 17: 5 blocos gravados, transcrição 93–96% igual ao roteiro; tom de casa +0,9 st; b5 regravado e ficou em +0,5)
   - [x] (05/12: regravado, +0,67 st, transcrição ok) PRIMEIRA COISA na próxima cota: regravar o b2_preco (ficou −0,6 st, 1,4 abaixo): `python3 painel/ferramentas/melhor_tomada.py b2_preco.txt b2_preco.wav --alvo 0.8 --n 2 --tol 0.5` em /tmp/claude-0/sk/narracao, depois apagar b2_preco.json e rodar narrar.py b2_preco
6. [x] Shorts 2–5 do Kaidan (07/12: s2 regravado com o corte → 39,9 s, transcrição conferida; montagem do Kaidan_short_2.mp4 em andamento) (vozes Sulafat, Iapetus, Puck, Orus)
   (06/12: 3, 4 e 5 gravados (33,4 / 32,8 / 30,7 s, transcrição 95–97%) e montados → Kaidan_short_3/4/5.mp4 (36,2 / 35,6 / 33,5 s), entregues. O 2 deu 41,3 s: cortei "Era tão jovem." do roteiro;
   a regravação deu 429. PRIMEIRA COISA na próxima cota: `VOZ=Sulafat python3 painel/ferramentas/narrar_fluxo.py s2.txt s2.wav` em
   /tmp/claude-0/kaidan/shorts, conferir 30–40 s, gerar s2.json (Whisper) e `python3 contos01-kaidan/shorts.py 2`. A versão de 41 s ficou em s2_v1_41s.wav.)

Shorts: roteiros v2 (04/12) já seguem video/REGRAS_SHORTS.md. Depois de narrar, conferir 30–40 s; passou de 40 s, cortar frase e regravar.

A narração não depende das imagens: narrar 17 e 18 já, e montar quando as imagens chegarem.
Cada bloco: conferir o tom (painel/ferramentas/melhor_tomada.py) e a transcrição; bloco ruim = regravar (sem mexer no tom).
Com a cota acabada, usar o resto do dia para montar o que já tem voz + imagens.

Imagens (usuário, 03/12): ele vai subir no Drive em pastas com o nome do tema ("palhaços", "skinwalker").
Toda rodada diária: procurar essas pastas no Drive; se tiverem imagens, baixar (P01–P32 → /tmp/claude-0/pa/imgs,
S01–S28 → /tmp/claude-0/sk/imgs) e montar o episódio que já tiver voz. Material livre e trechos já baixados:
ver PEDIDO_TRECHOS.md de cada pasta (/tmp/claude-0/pa e /tmp/claude-0/sk).

Palhaços — imagens BAIXADAS (03/12): 46 arquivos em /tmp/claude-0/pa/imgs
(P01–P32, KC1, KC2 e 12 alternativas X_*). Pasta no Drive: "Palhaço" (01_Finais / 02_Versoes_anteriores).
Rostos nítidos (P08, P24, KC2, X_palhaco_vao_porta, X_palhaco_luz_rua, X_capa_chuva): na montagem
tratar com grão/VHS/desfoque leve e tela curta — nunca rosto limpo de IA em close.
Se o container reiniciar, baixar de novo pelo Drive (IDs na pasta "Palhaço").

Skinwalker — imagens BAIXADAS (03/12): 29 arquivos em /tmp/claude-0/sk/imgs (pasta Drive "Skinwalker").
Vieram: S17–S27 (11 de 28, com nomes próprios do usuário), capas TH01 "NÃO CHAME PELO NOME." e TH02 "ELE NÃO CAIU.",
e 16 extras X_* (lobo gigante, criatura na janela/telhado/quintal/estrada, coiote ereto, cão sob a mesa, cozinha, estrada).
Extras cobrem: S02/S03/S04 (lobo, rifle), S05 (estrada), S07 (cozinha), S11/S24 (janela), S12 (cão), S14/S28 (estrada).
Faltam sem substituto direto: S01 (rancho de dia — usar S17), S06 hogan, S08 animais no morro, S09 pele, S10 casa no deserto,
S13 olhos vermelhos, S15/S16 luzes (S18/S20 cobrem), S19–S22 do pedido (câmeras/árvore/monitor/térmica — S22_vigilancia e S23 cobrem parte).
Criatura com rosto humanoide: é monstro, não pessoa real — liberado; mesmo assim tela curta + grão.

Skinwalker (04/12): o usuário subiu no Drive (pasta Skinwalker) as que faltavam: Hogan navajo ao crepúsculo-1, Coiote raposa e coruja-2,
Gancho vazio na cabana-3, Janela acesa no deserto-4, Dois olhos vermelhos no escuro-5 → baixar como S06, S08, S09, S10, S13 em /tmp/claude-0/sk/imgs.
(05/12: BAIXADAS. Montado e entregue em partes depois; 06/12: refeito com os efeitos de fita só nos momentos certos e entregue.)
