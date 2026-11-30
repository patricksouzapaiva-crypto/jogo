#!/bin/bash
# Shorts do Krampus (30/11), cortados do episódio final com painel/ferramentas/cortar_short.py (legenda queimada).
# Saída em /tmp/claude-0/kr/shorts (fora do git). Capas: capas_shorts.py.
C="python3 $(dirname "$0")/../../../painel/ferramentas/cortar_short.py"; O=/tmp/claude-0/kr/shorts; mkdir -p $O
V=/tmp/claude-0/kr/Krampus_rascunho1.mp4; L=/tmp/claude-0/kr/Krampus_pt-BR.srt
$C $V $L 1.5 50.2 $O/kr1_caixa.mp4 --titulo "23 CARTÕES|DE NATAL.|UM É DE HOJE." --amarela 3
$C $V $L 262.5 323.0 $O/kr2_panfleto.mp4 --titulo "UM PAÍS TEVE|QUE AVISAR|AS CRIANÇAS" --amarela 3
$C $V $L 323.5 384.0 $O/kr3_corrida.mp4 --titulo "60 FERIDOS|EM UMA SÓ|NOITE" --amarela 3
$C $V $L 386.0 494.0 $O/kr4_tres_vezes.mp4 --titulo "NÃO ABRA|A PORTA|NO NATAL" --amarela 3
$C $V $L 512.8 587.0 $O/kr5_verao.mp4 --titulo "ESTE ANO ELE|VAI ONDE É|VERÃO NO NATAL" --amarela 3
echo FIM
