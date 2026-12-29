#!/bin/bash
# restaura7.sh [imagens...] : refaz /dev/shm/ep7 depois que a máquina reinicia (sons, clipes, fotos e as artes pedidas)
M=$(cd "$(dirname "$0")" && pwd);cd $M;mkdir -p /dev/shm/ep7/{t,c,v,sfx,ev,cenas,som,novas} /dev/shm/g/m/av3
[ -s /dev/shm/g/m/av3/animevideov3.pth ]||curl -sSL --retry 4 -o /dev/shm/g/m/av3/animevideov3.pth https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth
(bash ../../ep6-presos/motor/sfx6.sh;cp /dev/shm/ep6/sfx/*.flac /dev/shm/ep7/sfx/)&
bash ../../ep3-sobreviveria/motor/restaura.sh sons > /dev/shm/ep7/t/rs.log 2>&1 &
bash clipes.sh > /dev/shm/ep7/t/clipes.log 2>&1 &
python3 fotos7.py > /dev/shm/ep7/t/fotos.log 2>&1 &
# fotos livres dos casos 6 a 2: motor/rebaixa.py lê real/fotos.json ; depois real7.py faz as fotos e os recortes
[ -e /dev/shm/ep7/c/q_obra.npy ]||(python3 rebaixa.py;python3 real7.py;python3 boto7.py) > /dev/shm/ep7/t/real.log 2>&1 &
[ $# -gt 0 ] && python3 prepara.py "$@" > /dev/shm/ep7/t/prep.log 2>&1
wait;echo restaurado
