#!/bin/bash
# Junji Ito (01/12): as ilustrações do usuário que ganham movimento no motor local (painel/ferramentas/animar.py),
# no lugar dos clipes JV1–JV6 (o usuário aprovou: a luz que acende e o personagem respirando; o andar, pouco).
# Saída: /tmp/claude-0/ji/anim/<nome>.mp4 (fora do git). Uso: ./animacoes.sh
cd /tmp/claude-0/ji && mkdir -p anim
A="python3 /home/user/jogo/video/painel/ferramentas/animar.py"
D=drive
j=(
 "parede_esticada|--dur 10 --efeito esticar:0.05,0.25,0.75,0.75:0.14 --efeito piscar:0.55,0.3,0.95,0.7:0.5 --zoom 1.0,1.05 --foco 0.3,0.45"
 "sorriso_janela_vizinha|--dur 10 --efeito respirar:0.55,0.2,0.85,0.75:1.5 --efeito tremor:0.55,0.2,0.85,0.75:0.6 --zoom 1.0,1.06 --foco 0.68,0.45"
 "janela_sorriso_impossivel|--dur 10 --efeito respirar:0.25,0.15,0.8,0.8:1.4 --zoom 1.0,1.07"
 "cabelos_avancam|--dur 10 --efeito fluxo:0.35,0.35,1,1:-1,0.2 --efeito respirar:0.4,0.4,1,1 --zoom 1.0,1.04"
 "espiral_fumaca|--dur 10 --efeito espiral:0.45,0.05,0.8,0.55:1.5 --efeito fluxo:0.55,0.3,0.7,0.75:0,-1 --zoom 1.0,1.05"
 "cabelos_espirais|--dur 10 --efeito espiral:0.1,0.05,0.9,0.95:1.2 --zoom 1.0,1.05"
 "corredor_hospital|--dur 10 --efeito luzes:0,0,1,1:acender --zoom 1.0,1.06"
 "tv_montanha|--dur 10 --efeito luzes:0.4,0.2,0.95,0.8:piscar --zoom 1.0,1.06 --foco 0.62,0.5"
 "homem_abertura|--dur 10 --efeito sujeito:0.2,0.15,0.55,1:parado --efeito neblina:0,0.7,1,1:0.5 --zoom 1.0,1.04"
 "explorador_fenda|--dur 10 --efeito sujeito:0.28,0.15,0.62,1:andar,0.07 --zoom 1.0,1.03"
 "sombra_porta_entreaberta|--dur 10 --efeito respirar:0.6,0.3,1,1:1.5 --efeito luzes:0,0,1,1:piscar --zoom 1.0,1.05 --foco 0.7,0.6"
 "tanque_porao|--dur 10 --efeito fluxo:0.0,0.2,0.45,0.9:0,-1 --efeito luzes:0,0,1,0.4:piscar --zoom 1.0,1.05 --foco 0.25,0.5"
 "rua_janelas|--dur 10 --efeito luzes:0,0,1,1:acender --zoom 1.0,1.05"
 "fios_chama|--dur 10 --efeito fluxo:0.2,0.0,0.8,0.8:0,-1 --efeito luzes:0,0,1,1:piscar --zoom 1.0,1.04"
 "leito_longo|--dur 10 --efeito luzes:0,0,1,0.5:piscar --efeito respirar:0.4,0.4,1,0.9:0.8 --zoom 1.0,1.05"
 "porta_tunel|--dur 10 --efeito luzes:0,0,1,1:piscar --zoom 1.0,1.07"
 "negativos|--dur 10 --efeito luzes:0,0,1,1:piscar --zoom 1.0,1.05"
 "corredor_silhuetas|--dur 10 --efeito respirar:0.55,0.3,1,1:1.2 --efeito luzes:0,0,1,0.4:piscar --zoom 1.0,1.06"
 "sala_aula_entardecer|--dur 10 --efeito luzes:0,0,1,0.5:piscar --zoom 1.0,1.05"
 "mudanca_silenciosa|--dur 10 --efeito sujeito:0.3,0.25,0.75,1:andar,0.03 --zoom 1.0,1.03"
 "fresta_cortinas|--dur 10 --efeito fluxo:0.55,0.0,1,0.9:1,0 --efeito luzes:0,0,1,1:piscar --zoom 1.0,1.06"
 "grilos_caverna|--dur 10 --efeito tremor:0.4,0.2,0.95,0.8:1.5 --efeito luzes:0,0,1,1:piscar --zoom 1.0,1.06"
)
for x in "${j[@]}"; do
  n=${x%%|*}; a=${x#*|}
  [ -f anim/$n.mp4 ] && [ "$1" != "--refazer" ] && continue
  while [ $(jobs -r | wc -l) -ge 2 ]; do sleep 2; done
  $A $D/$n.png anim/$n.mp4 $a > anim/$n.log 2>&1 && echo "ok $n" || echo "FALHOU $n" &
done
wait; echo FIM
