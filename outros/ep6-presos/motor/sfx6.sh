#!/bin/bash
# sfx6.sh : sons próprios do ep. 6 (originais em sons/) -> /dev/shm/ep6/sfx (os demais: ep3-sobreviveria/motor/restaura.sh sons)
S=/tmp/claude-0/outros/ep6-presos/sons;D=/dev/shm/ep6/sfx;F="ffmpeg -nostdin -v error -y";mkdir -p $D
$F -i $S/vaca.wav $D/vaca.flac;$F -i $S/sirene2.wav $D/sirene.flac
$F -ss 0 -t 0.96 -i $S/kea.wav -af "afade=t=in:d=0.01,afade=t=out:st=0.85:d=0.1" $D/loro1.flac
$F -ss 2.55 -t 0.95 -i $S/kea.wav -af "afade=t=in:d=0.01,afade=t=out:st=0.84:d=0.1" $D/loro2.flac
