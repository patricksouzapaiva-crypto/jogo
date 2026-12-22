#!/bin/sh
# Blender como biblioteca (gratuito, ~1 GB). Vai para a memória porque o disco da nuvem está cheio; refazer se a máquina reiniciar (~30 s).
mkdir -p /dev/shm/bl && TMPDIR=/dev/shm/bl pip install -q --no-cache-dir --target /dev/shm/bl/py bpy
