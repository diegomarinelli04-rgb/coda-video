#!/bin/bash
# uso: bash run.sh SEME uscita.mp4   (senza SEME: cerca i semi buoni: "fuori 0" e primo numero piu basso; quel numero+4 va in NF= di film.py e audio.py)
set -e
python3 geo.py; gcc -O3 -march=native -ffast-math sim.c -o sim -lm 2>/dev/null; gcc -O3 -march=native -ffast-math -shared -fPIC r10.c -o r10.so -lm 2>/dev/null
if [ -z "$1" ]; then for s in $(seq 1 120); do ./sim $s 36 2>/dev/null; python3 chk.py $s; done | grep "fuori 0" | sort -n | head; exit; fi
./sim $1 40; python3 audio.py; python3 still.py 0 480 1000; python3 seg.py 0 1030 s0 & python3 seg.py 1030 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $2; ls -la $2
