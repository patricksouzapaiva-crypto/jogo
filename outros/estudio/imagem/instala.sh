#!/bin/bash
# instala.sh texto|imagem: baixa só a metade do modelo que vai ser usada (as duas juntas não cabem na memória)
H=https://huggingface.co/black-forest-labs/FLUX.2-klein-4B/resolve/main;K=/dev/shm/g/k;mkdir -p $K/{text_encoder,tokenizer,transformer,vae,scheduler}
for f in text_encoder/config.json text_encoder/model.safetensors.index.json tokenizer/{added_tokens.json,chat_template.jinja,merges.txt,special_tokens_map.json,tokenizer.json,tokenizer_config.json,vocab.json} transformer/config.json vae/{config.json,diffusion_pytorch_model.safetensors} scheduler/scheduler_config.json;do [ -s $K/$f ]||curl -sSL --fail --retry 6 --retry-all-errors --retry-delay 2 -o $K/$f $H/$f;done
[ -d /dev/shm/g/py/diffusers ]||TMPDIR=/dev/shm/g pip install -q --no-cache-dir --no-deps -t /dev/shm/g/py diffusers accelerate huggingface_hub
if [ $1 = texto ];then rm -f $K/transformer/*.safetensors;for n in 1 2;do curl -sSL --fail --retry 6 --retry-all-errors --retry-delay 2 -o $K/text_encoder/model-0000$n-of-00002.safetensors $H/text_encoder/model-0000$n-of-00002.safetensors & done;wait
else rm -f $K/text_encoder/*.safetensors;curl -sSL --fail --retry 6 --retry-all-errors --retry-delay 2 -o $K/transformer/diffusion_pytorch_model.safetensors $H/transformer/diffusion_pytorch_model.safetensors;fi
