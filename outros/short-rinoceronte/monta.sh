#!/bin/bash
# Remonta a oficina inteira depois de um reinício do servidor (tudo que vive em /dev/shm). ~5 min. Pode rodar de novo: pula o que já existe.
O=/home/user/jogo/outros; mkdir -p /dev/shm/th /dev/shm/ob/{ph,glb,tec,som,meu}; cd /dev/shm/ob; P=/dev/shm/th/v/bin/python
if [ ! -x $P ] || ! $P -I -c "import bpy" 2>/dev/null; then (UV_CACHE_DIR=/dev/shm/th/cache /root/.local/bin/uv venv -q --clear /dev/shm/th/v --python 3.13 && UV_CACHE_DIR=/dev/shm/th/cache /root/.local/bin/uv pip install -q --python $P bpy==5.2.2 scipy numpy opencv-python-headless) & fi
[ -f ph/plains.hdr ] || python3 -I $O/teste-3d-rinoceronte/baixa.py &
python3 -I $O/short-rinoceronte/baixa.py &
wait; echo "baixado $(date -u +%T)"
[ -f ph/rino.blend ] || $P -I $O/teste-3d-rinoceronte/prepara.py rino 2>&1 | tail -1 &
[ -f ph/arvore.blend ] || $P -I $O/teste-3d-rinoceronte/prepara.py arvore 2>&1 | tail -1 &
[ -f tec/mao3.blend ] || { $P -I $O/short-rinoceronte/prepara_mao.py 2>&1 | grep mao2; $P -I $O/short-rinoceronte/pinta_mao.py 2>&1 | tail -1; } &
[ -f tec/pecas.blend ] || $P -I $O/short-rinoceronte/prepara_tec.py 2>&1 | tail -1 &
wait; $P -I $O/teste-3d-rinoceronte/prepara.py ceu 2>&1 | tail -1
[ -f tec/rino_pose.blend ] || CORTA=salva $P -I -u $O/short-rinoceronte/cena.py 3 0 /tmp 20 1 4 2>&1 | grep -E "salvo|rror"
echo "pronto $(date -u +%T)"; ls -la ph glb tec | grep -v "^d"
