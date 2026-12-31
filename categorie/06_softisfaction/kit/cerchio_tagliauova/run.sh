#!/bin/bash
# bash run.sh -> cerca partite: 3 o piu' colpi a vuoto, primo taglio dopo 3,2 s (colonne: n50 = quando arriva a 50; buco = pausa piu' lunga senza fette nuove)
# bash run.sh SEME uscita.mp4 -> video (~5 min). In sim.c: R0 grandezza della pallina, GAP spazio tra i fili, ZX/LEN misura del telaio, XH/YH dove sono, TI colori
set -e
gcc -O3 -march=native -ffast-math sim.c -o sim -lm; gcc -O3 -march=native -ffast-math -shared -fPIC render.c -o render.so -lm
if [ -z "$1" ]; then ./sim cerca 1 60000 | awk '{print $11,$0}' | sort -n | head -20; exit; fi
./sim $1; python3 audio.py; N=$(python3 -c "from lib import *;print(NF)"); python3 seg.py 0 $((N*55/100)) s0 & python3 seg.py $((N*55/100)) 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $2; ls -la $2
