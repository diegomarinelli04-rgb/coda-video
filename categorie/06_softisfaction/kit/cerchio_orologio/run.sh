#!/bin/bash
# bash run.sh cerca A B -> prova semi (stampa quante palline a mezzanotte)     RS=32 bash run.sh 32 uscita.mp4 -> il video del 30/12 (2.027 palline, ~4 min)
# variabili: TM secondi per 12 giri, RMIN raggio minimo, Q rimpicciolimento, PD freno alla crescita, RS variante dell'ultimo secondo
set -e
gcc -O3 -march=native -ffast-math sim.c -o sim -lm; gcc -O3 -march=native -ffast-math -shared -fPIC render.c -o render.so -lm
if [ "$1" = cerca ]; then ./sim cerca $2 $3; exit; fi
export OMP_NUM_THREADS=1; ./sim $1; python3 audio.py; N=$(python3 -c "from lib import *;print(NF)"); python3 seg.py 0 $((N*57/100)) s0 & python3 seg.py $((N*57/100)) 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -maxrate 16M -bufsize 24M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart $2; ls -la $2
