#!/bin/bash
# O QUE É A CRIATURA? #2 — Obsessão: render final 1080p (rascunho 3 aprovado em 28/11) → revisão → conferência
# do som de cada trecho do filme contra a imagem (conferir_trechos.py) → legenda pt-BR. Log em previas/final_run.log
cd "$(dirname "$0")"
R=../../painel/ferramentas/revisar.py
export PAINEL_SEM_RIFE=1
SAI=previas/O_Que_E_A_Criatura_02_Obsessao_1080p.mp4
python3 montar_roteiro.py || exit 1
python3 $R roteiro || { echo "REVISÃO DO ROTEIRO FALHOU: corrigir antes de renderizar"; exit 1; }
python3 ../../painel/gerar.py roteiro.json $SAI || exit 1
python3 $R video $SAI previas/final.log
python3 ../../painel/ferramentas/conferir_trechos.py . $SAI || echo "!! TRECHO FORA DO LUGAR"
python3 publicacao/gerar_srt.py
echo "FIM"
