#!/bin/bash
# master.sh entrada.wav saida_base — masterização que preserva a dinâmica (ganho linear + limitador)
in="$1"; out="$2"; G=${GRAVE:--3}
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$in")
fo=$(python3 -c "print(max(0,$dur-${FADE:-6}))")
eq="highpass=f=28,lowshelf=f=140:g=$G,equalizer=f=250:t=q:w=1.0:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.0,highshelf=f=9000:g=2.0,afade=t=in:d=1.0,afade=t=out:st=$fo:d=${FADE:-6}"
ffmpeg -v error -y -i "$in" -af "$eq" -c:a pcm_f32le /tmp/claude-0/outros/musica-elegia/_eq.wav
I=$(ffmpeg -hide_banner -i /tmp/claude-0/outros/musica-elegia/_eq.wav -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | grep "I:" | tail -1 | awk '{print $2}')
gain=$(python3 -c "print(-14-($I))")
echo "LUFS=$I ganho=$gain"
ffmpeg -v error -y -i /tmp/claude-0/outros/musica-elegia/_eq.wav -af "volume=${gain}dB,alimiter=limit=0.89:attack=5:release=80:level=false" -ar 48000 -c:a pcm_s24le "$out.wav"
ffmpeg -v error -y -i "$out.wav" -c:a libmp3lame -b:a 320k "$out.mp3"
ffmpeg -hide_banner -i "$out.wav" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|LRA|Peak):" | tr -s ' ' | tr '\n' ' '; echo
