#!/bin/bash
# bash run.sh uscita.mp4   (~20 min di simulazioni + ~65 di render con 2 CPU, in sottofondo). Anteprima dopo le simulazioni: python3 film.py t.jpg 40 300 600 900 1300
# Cambia: mezzi lati del blocco e raggio sfera (pre.py), colori COL e tempi LEN/SPD (film.py), materiali (sims.sh), marmo e fondale (r9.c)
set -e
python3 pre.py; bash sims.sh; gcc -O3 -march=native -ffast-math -shared -fPIC r9.c -o r9.so -lm; [ -z "$1" ] && exit
python3 -c "from film import *;setup()"; python3 aud.py; N=$(python3 -c "import film;print(film.N)"); python3 seg.py 0 $((N*50/100)) s0 & python3 seg.py $((N*50/100)) 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $1; ls -la $1
