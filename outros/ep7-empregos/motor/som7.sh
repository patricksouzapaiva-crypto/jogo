#!/bin/bash
# som7.sh VOZ.wav SAIDA.wav : voz (tempo original) -> voz esticada + trilha + sons = mistura final (precisa de restaura7.sh antes)
cd "$(dirname "$0")";S=/dev/shm/ep7/som;mkdir -p $S
python3 estica.py voz "$1" $S/voz.wav&&python3 - <<'P'
import json;from estica import f,TOTAL
t=json.load(open('trilha.json'));t['fim']=round(875.87+TOTAL,3)
for m in t['musicas']:m['de']=round(f(m['de'],.02) if m['de'] else 0,3);m['ate']=round(f(m['ate'],.02),3)
t['musicas'][-1]['ate']=t['fim'];t['quedas']=[[round(f(a),3),round(f(b),3),g] for a,b,g in t['quedas']]
json.dump(t,open('/dev/shm/ep7/som/trilha.json','w'))
P
rm -rf /dev/shm/ep7/ev;python3 ../../piloto-superpoderes/trilha.py $S/trilha.json $S/musica.wav&&python3 sons7.py&&python3 faltam.py|tail -1&&python3 mixa7.py $S/voz.wav $S/musica.wav "$2"
