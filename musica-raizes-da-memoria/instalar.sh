#!/bin/bash
# Reinstala o motor (ACE-Step 1.5, MIT) do zero numa máquina nova: ~10 min, ~12 GB. Rodar na pasta deste arquivo.
set -e; cd "$(dirname "$0")"
git init -q acestep_src; cd acestep_src
git fetch -q --depth 1 https://github.com/ace-step/ACE-Step-1.5 2e59c9d00d62c86ddb3d3b779203a20663f001f7; git checkout -q FETCH_HEAD
# CPU em bf16: em float32 estoura os 15 GB de memória
sed -i 's/if resolved_device == "xpu" else torch.float32/if resolved_device in ("xpu", "cpu") else torch.float32/' acestep/core/generation/handler/init_service_orchestrator.py
cd ..; uv venv -q --python 3.12 venv; export VIRTUAL_ENV=$PWD/venv
uv pip install -q torch==2.10.0 torchaudio==2.10.0 torchvision==0.25.0 --index-url https://download.pytorch.org/whl/cpu
uv pip install -q "transformers>=4.51,<4.58" "diffusers>=0.37" scipy soundfile loguru einops accelerate diskcache "numba>=0.63.1" "vector-quantize-pytorch>=1.27.15" "torchao>=0.16,<0.17" toml "peft>=0.18" lycoris-lora lightning modelscope typer-slim pytorch-wavelets pywavelets "setuptools<72" matplotlib gradio==6.2.0 fastapi
./baixar.sh
