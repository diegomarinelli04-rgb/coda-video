#!/bin/bash
# bash run.sh -> cerca partite (colonna 1: quanto resta intera la grossa; ultime due colonne "giri": quante volte cambia zona prima del primo taglio e in tutto, meglio tante)
# bash run.sh SEME uscita.mp4 -> video (~3 min). geo.h: viti (AN), lame (LB), apertura, raggio. sim.c: R0 caramella, SP0 velocita, UMAX quanto si gonfia l elastico, TF durata del finale
# render.c: pal colori, tur manici, red elastico, init carta e marmo, candy girandola (numero di spicchi in an*6)
set -e
gcc -O3 -march=native -ffast-math sim.c -o sim -lm; gcc -O3 -march=native -ffast-math -shared -fPIC render.c -o render.so -lm
if [ -z "$1" ]; then (./sim cerca 1 60000 > o1 & ./sim cerca 100001 160000 > o2 & wait); cat o1 o2 | awk '$(NF-5)<16.3 && $NF>=14' | sort -n | head -20; exit; fi
./sim $1; python3 audio.py; N=$(python3 -c "from lib import *;print(NF)"); python3 seg.py 0 $((N*58/100)) s0 & python3 seg.py $((N*58/100)) 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $2; ls -la $2
