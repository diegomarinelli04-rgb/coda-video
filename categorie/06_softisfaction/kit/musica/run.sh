#!/bin/bash
# uso: bash run.sh uscita.mp4   (spartito in song.py, colori e scritte in film.py)
set -e
python3 bake.py 49; python3 audio.py; N=$(python3 -c "from film import *;print(NF)")
python3 seg.py 0 $((N/2)) s0 & python3 seg.py $((N/2)) $N s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $1; ls -la $1
