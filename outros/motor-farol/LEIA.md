# Motor Farol 0.6

Versão melhorada do Motor Farol 0.5 (enviado pelo usuário). O código completo fica fora do git (repositório público):
`previas/outros/motor-farol/Motor_Farol_0.6.zip`. Vídeo de prova: `Coruja_v2_FullHD.mp4` (1080x1920, 60 fps, 48 s).

O que mudou: asa anatômica (penas em textura, 3 articulações), nuca e pena solta redesenhadas, transições em íris/página
no lugar das telas escuras, bloom + vinheta + grão + capim desfocado, render em paralelo, `--audio`, `quadros.cjs`,
sopros nos cortes retirados do som.

Render: `node render.cjs --audio Coruja_Mix.m4a --saida Coruja.mp4` (5 min 42 s em 4 núcleos). Entrega recodificada em CRF 20.
