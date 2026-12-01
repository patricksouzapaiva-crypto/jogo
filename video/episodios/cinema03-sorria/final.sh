#!/bin/bash
# O QUE É A CRIATURA? #3 — Sorria: espera as peças da identidade → montagem (câmera 3D, spoiler) → render 1080p →
# revisão → conferência dos trechos do filme → legenda pt-BR. Log em previas/final_run.log
cd "$(dirname "$0")"; mkdir -p previas
R=../../painel/ferramentas/revisar.py
export PAINEL_SEM_RIFE=1
SAI=previas/O_Que_E_A_Criatura_03_Sorria_1080p.mp4
until grep -q FIM ${PECAS_LOG:-/tmp/claude-0/sorria/pecas.log}; do sleep 30; done
grep FALHOU ${PECAS_LOG:-/tmp/claude-0/sorria/pecas.log} && { echo "PEÇA FALHOU"; exit 1; }
python3 montar_roteiro.py || exit 1
python3 $R roteiro || echo "!! revisão do roteiro apontou problemas (ver acima)"
python3 ../../painel/gerar.py roteiro.json $SAI || exit 1
python3 $R video $SAI previas/final.log
python3 ../../painel/ferramentas/conferir_trechos.py . $SAI || echo "!! TRECHO FORA DO LUGAR"
python3 publicacao/gerar_srt.py
echo "FIM"
