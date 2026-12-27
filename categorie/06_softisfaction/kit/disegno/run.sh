#!/bin/bash
# uso: bash run.sh uscita.mp4   (vasca, numero di biglie e pioli in scena.py; disegno finale e scritte in film.py)
set -e
[ -x sim ] || gcc -O3 -march=native -ffast-math sim.c -o sim -lm
[ -f out.bin ] || python3 scegli.py
python3 bake.py 49; python3 audio.py; N=$(python3 -c "import film;film.setup();print(film.NF)")
python3 seg.py 0 $((N/2)) s0 $N & python3 seg.py $((N/2)) $N s1 $N & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $1; ls -la $1
