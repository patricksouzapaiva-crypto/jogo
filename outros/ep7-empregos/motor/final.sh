#!/bin/bash
# final.sh SOM.wav SAIDA.mp4 : arquivo único < 400 MiB, duas passadas (a lista vem do monta.py)
L=/dev/shm/ep7/cenas/lista.txt;P=/dev/shm/ep7/passe;C="-c:v libx264 -preset medium -pix_fmt yuv420p -b:v ${KB:-3450}k -maxrate 14M -bufsize 28M -color_primaries bt709 -color_trc bt709 -colorspace bt709 -passlogfile $P"
ffmpeg -nostdin -y -v error -f concat -safe 0 -i $L $C -pass 1 -an -f null - && echo passe1 && ffmpeg -nostdin -y -v error -f concat -safe 0 -i $L -i "$1" -map 0:v -map 1:a $C -pass 2 -c:a aac -b:a 224k -movflags +faststart -shortest "$2" && echo PRONTO && ls -la "$2"
