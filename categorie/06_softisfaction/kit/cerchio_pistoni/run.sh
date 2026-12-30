#!/bin/bash
# bash run.sh -> prova 45 partite e stampa le migliori (secondo del blocco, seme)     bash run.sh SEME uscita.mp4 -> video (~5 min)
# variabili: NJ quante palline prima del blocco, RMIN raggio minimo, PM lentezza delle presse (es. NJ=230 PM=1.1)
set -e
gcc -O3 -march=native -ffast-math sim.c -o sim -lm; gcc -O3 -march=native -ffast-math -shared -fPIC render.c -o render.so -lm
if [ -z "$1" ]; then for s in $(seq 1 45); do timeout 30 ./sim $s || true; done | grep -v niente | awk '{print $4,$0}' | sort -n | head -12; exit; fi
./sim $1; python3 audio.py; N=$(python3 -c "from lib import *;print(NF)"); python3 seg.py 0 $((N*62/100)) s0 & python3 seg.py $((N*62/100)) 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $2; ls -la $2
