#!/bin/bash
# renderiza todas as peças do #3 (3 por vez). Julgamento: placar_d1 (cai a doença), d2 (+ a culpa), d3 (+ a corrente)
cd "$(dirname "$0")"; mkdir -p pecas
jobs_=("abertura pecas/abertura.mp4" "veredito pecas/veredito.mp4" "placar pecas/placar.mp4" "placar pecas/placar_d1.mp4 2"
       "placar pecas/placar_d2.mp4 2,3" "placar pecas/placar_d3.mp4 2,3,0")
for n in 1 2 3 4 5 6 7; do jobs_+=("pista pecas/pista$n.mp4 $n"); done
for n in 1 2 3 4; do jobs_+=("teoria pecas/teoria$n.mp4 $n" "suspeito pecas/suspeito$n.mp4 $n"); done
for n in 1 3 4; do jobs_+=("checklist pecas/checklist$n.mp4 $n"); done
for n in 1 2 3; do jobs_+=("prova pecas/prova$n.mp4 $n"); done
for j in "${jobs_[@]}"; do
  [ -f "$(echo $j | cut -d" " -f2).util" ] && { echo "ok (já feita) $j"; continue; }
  while [ $(jobs -r | wc -l) -ge 3 ]; do sleep 2; done
  python3 prontuario.py $j > /tmp/claude-0/sorria/peca_$(echo $j | cut -d' ' -f2 | tr / _).log 2>&1 && echo "ok $j" || echo "FALHOU $j" &
done
wait; echo FIM
