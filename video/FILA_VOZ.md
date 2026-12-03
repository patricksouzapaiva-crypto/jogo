# Fila de vozes do Gemini 3.8 (uma conta só)

Regra do usuário (03/12): usar o MÁXIMO da cota todo dia até a fila acabar. Não segurar pedidos para o dia seguinte.
Uma conta do Google só. Não usar a cota de narração no 2.5 (ele achou robótico).
A cota é de ~10 pedidos por dia e renova ~08:08 UTC. Ao dar 429/RESOURCE_EXHAUSTED: parar e seguir amanhã.

Ordem (marcar [x] ao terminar; o roteiro ↔ blocos fica no narrar.py de cada pasta):

1. [ ] Short 1 do Kaidan (sai dom 06/12; voz Achernar; montar com o shorts.py do Sorria adaptado, gravuras k00–k38) — contos01-kaidan/publicacao/SHORTS_ROTEIRO.md
2. [ ] Operador do PRA-013 (3 falas, Algenib, sem instrução) — shorts-pra013-apagao
3. [ ] vigia16 Analog Horror — episodios/vigia16-analog-horror/narrar.py (5 blocos) → /tmp/claude-0/ah/narracao
4. [ ] vigia17 Palhaços — episodios/vigia17-palhacos/narrar.py (5 blocos) → /tmp/claude-0/pa/narracao
5. [ ] vigia18 Skinwalker — episodios/vigia18-skinwalker/narrar.py (5 blocos) → /tmp/claude-0/sk/narracao
6. [ ] Shorts 2–5 do Kaidan (vozes Sulafat, Iapetus, Puck, Orus)

A narração não depende das imagens: narrar 17 e 18 já, e montar quando as imagens chegarem.
Cada bloco: conferir o tom (painel/ferramentas/melhor_tomada.py) e a transcrição; bloco ruim = regravar (sem mexer no tom).
Com a cota acabada, usar o resto do dia para montar o que já tem voz + imagens.

Imagens (usuário, 03/12): ele vai subir no Drive em pastas com o nome do tema ("palhaços", "skinwalker").
Toda rodada diária: procurar essas pastas no Drive; se tiverem imagens, baixar (P01–P32 → /tmp/claude-0/pa/imgs,
S01–S28 → /tmp/claude-0/sk/imgs) e montar o episódio que já tiver voz. Material livre e trechos já baixados:
ver PEDIDO_TRECHOS.md de cada pasta (/tmp/claude-0/pa e /tmp/claude-0/sk).
