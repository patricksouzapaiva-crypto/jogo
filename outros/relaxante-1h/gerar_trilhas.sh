#!/bin/bash
# Faixas novas no estilo aprovado da Lua Silenciosa (capLua + letraLua), variando tom e andamento.
# Cada faixa: 150 s, masterizada a -14 LUFS (mesmo processo do master.sh aprovado), salva em FLAC.
M=/tmp/claude-0/outros/musica-elegia
D=/tmp/claude-0/outros/relaxante-1h/musicas
R=/home/user/jogo/outros
mkdir -p $D/_tmp
master() { # entrada saida.flac
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"); fo=$(python3 -c "print(max(0,$dur-6))")
  eq="highpass=f=28,lowshelf=f=140:g=-5,equalizer=f=250:t=q:w=1.0:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.0,highshelf=f=9000:g=2.0,afade=t=in:d=1.0,afade=t=out:st=$fo:d=6"
  I=$(ffmpeg -hide_banner -i "$1" -af "$eq,ebur128" -f null - 2>&1 | grep -A1 "Integrated loudness" | grep "I:" | tail -1 | awk '{print $2}')
  g=$(python3 -c "print(-14-($I))")
  ffmpeg -v error -y -i "$1" -af "$eq,volume=${g}dB,alimiter=limit=0.89:attack=5:release=80:level=false" -ar 48000 -sample_fmt s32 -c:a flac "$2"
}
lote() { # BPM TOM SEEDS
  sed "s/68 BPM, G minor/$1 BPM, $2/" $R/musica-lua-silenciosa/capLua.txt > $D/cap_$1.txt
  BPM=$1 TOM="$2" $M/venv/bin/python $R/relaxante-1h/gerar_faixas.py L1h "$3" 150 $D/cap_$1.txt $R/musica-lua-silenciosa/letraLua.txt $D 2>&1 | grep -E "^OK|^tempo|Error|Traceback"
  for s in ${3//,/ }; do
    [ -f $D/L1h_s$s.flac ] && master $D/L1h_s$s.flac $D/M_s$s.flac && rm -f $D/L1h_s$s.flac && echo "MASTER $s"
  done
}
if [ "$1" = retomar ]; then # depois de reinício do contêiner: só o que falta
  lote 66 "D minor" 25,26,27
  lote 70 "A minor" 31,32,33,34,35
else
  lote 68 "G minor" 11,12,13,14,15,16,17,18
  lote 66 "D minor" 21,22,23,24,25,26,27
  lote 70 "A minor" 31,32,33,34,35,36,37
fi
echo FIM
