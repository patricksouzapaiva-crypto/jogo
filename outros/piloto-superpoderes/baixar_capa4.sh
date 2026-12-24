#!/bin/bash
# Bases da capa "trio de heróis" -> /dev/shm/h
mkdir -p /dev/shm/h;cd /dev/shm/h;U=https://images.unsplash.com;S=https://storage.orshot.com/stock/pixabay;I=https://inaturalist-open-data.s3.amazonaws.com/photos
b(){ [ -s $1 ]||curl -sS --fail -m 100 -o $1 "$2" & }
b corpo.png $S/vector/146791.png
b cor1.jpg "$U/photo-1532007195987-bb4ddeaf052d?fm=jpg&q=92&w=3000"
b cor2.jpg "$U/photo-1592222285443-402e8068518f?fm=jpg&q=92&w=3000"
b fal1.jpg "$U/photo-1712841355673-b593765b7af7?fm=jpg&q=92&w=3000"
b fal2.jpg $S/photo/10593786.jpg
b pol1.jpg "$U/photo-1545671913-b89ac1b4ac10?fm=jpg&q=92&w=4000"
b pol2.jpg "$U/photo-1564492051408-8969bf1b8ffb?fm=jpg&q=92&w=2800"
b tam1.jpg $I/568120403/original.jpg
b tam2.jpg $I/585863053/original.jpg
b tam3.jpg "$U/photo-1704174801090-23c639be7133?fm=jpg&q=92&w=3000"
b tam4.jpg "$U/photo-1704026438180-5589421a96bb?fm=jpg&q=92&w=3000"
wait
