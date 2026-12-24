#!/bin/bash
# baixa os modelos do ACE-Step 1.5 (~10 GB) para acestep_src/checkpoints
cd "$(dirname "$0")"; mkdir -p acestep_src/checkpoints
R=19671f406d603126926c1b7e2adc169acbcade22
curl -fsSL https://huggingface.co/api/models/ACE-Music/Ace-Step1.5/revision/$R | python3 -I -c "import json,sys;[print(f['rfilename']) for f in json.load(sys.stdin)['siblings']]" | grep -vE '^\.|\.(png|jpg|md)$' > lista.txt
while read -r f; do echo "$f"; curl -fsSL --retry 5 --retry-all-errors -C - --create-dirs -o "acestep_src/checkpoints/$f" "https://huggingface.co/ACE-Music/Ace-Step1.5/resolve/$R/$f" || echo "FALHOU $f"; done < lista.txt
du -sh acestep_src/checkpoints; echo FIM
