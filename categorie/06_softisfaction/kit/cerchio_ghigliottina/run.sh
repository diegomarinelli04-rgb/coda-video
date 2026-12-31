#!/bin/bash
# bash run.sh -> cerca partite in cui la biglia d'oro non viene mai presa (lento: 1 seme buono ogni 5-10, ~1 min l'uno; ogni partita resta in s<seme>/)
# bash run.sh SEME uscita.mp4 -> video (~7 min). In sim.c: XL lame, BHW/BL/HW misure, RMIN/Q/PACK quanto si riempie; colori delle biglie in init di render.c (VA vena, VB seconda vena, TI vetro)
set -e
gcc -O3 -march=native -ffast-math sim.c -o sim -lm; gcc -O3 -march=native -ffast-math -shared -fPIC render.c -o render.so -lm
if [ -z "$1" ]; then bash cerca.sh ${A:-1} ${B:-30}; exit; fi
if [ -d s$1 ]; then cp s$1/*.bin .; else ./sim $1; fi
python3 audio.py; N=$(python3 -c "from lib import *;print(NF)"); python3 seg.py 0 $((N*46/100)) s0 & python3 seg.py $((N*46/100)) 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $2; ls -la $2
