#!/bin/bash
# bash run.sh -> cerca partite (colonna 1: quanto a lungo una bolla grossa la scampa; "fine" = quando il telaio e' pieno, meglio sotto 15,5)
# bash run.sh SEME uscita.mp4 -> video (~6 min). geo.h: direzione (FI) e distanza dal centro (OF) degli aghi; sim.c: R0 bolla iniziale, Q/RMIN/FILL quanto si riempie;
# render.c: init = telaio, tessuto, ricamo; THR colori dei fili; tk[] spessore della pellicola (i colori vengono dall'interferenza vera)
set -e
gcc -O3 -march=native -ffast-math sim.c -o sim -lm; gcc -O3 -march=native -ffast-math -shared -fPIC render.c -o render.so -lm
if [ -z "$1" ]; then (./sim cerca 1 300000 > o1 & ./sim cerca 300001 600000 > o2 & wait); cat o1 o2 | awk '$(NF-4)<15.5' | sort -n | head -20; exit; fi
./sim $1; python3 audio.py; N=$(python3 -c "from lib import *;print(NF)"); python3 seg.py 0 $((N*58/100)) s0 & python3 seg.py $((N*58/100)) 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $2; ls -la $2
