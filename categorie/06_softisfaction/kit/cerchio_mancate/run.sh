#!/bin/bash
# bash run.sh  -> cerca partenze buone (seme, primo taglio, mancate, durata)      bash run.sh SEME uscita.mp4 -> video (~4 min)
set -e
gcc -O3 -march=native -ffast-math sim.c -o sim -lm 2>/dev/null; gcc -O3 -march=native -ffast-math -shared -fPIC render.c -o render.so -lm 2>/dev/null
if [ -z "$1" ]; then for s in $(./sim cerca 1 300000 | sort -k3,3nr -k5,5n | head -60 | cut -d' ' -f1); do ./sim $s q; done | grep -v timeout | awk '{print $NF,$0}' | sort -n | head -15; exit; fi
./sim $1; python3 audio.py; NF=$(python3 -c "from lib import *;print(NF)"); H=$((NF*6/10))
python3 seg.py 0 $H s0 & python3 seg.py $H 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $2; ls -la $2
