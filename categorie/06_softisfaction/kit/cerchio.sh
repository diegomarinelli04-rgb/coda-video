#!/bin/bash
# uso: cd cerchio_xxx && bash ../cerchio.sh SEME uscita.mp4        (senza SEME: elenca 12 semi con durata)
set -e
gcc -O3 -march=native -ffast-math sim.c -o sim -lm 2>/dev/null; gcc -O3 -march=native -ffast-math -shared -fPIC render.c -o render.so -lm 2>/dev/null
if [ -z "$1" ]; then Q=q; [ "$(basename $PWD)" = pistoni_seghe ] && Q=; for s in $(seq 1 12); do echo "$s: $(./sim $s $Q | tail -1)"; done; exit; fi
./sim $1; python3 audio.py; echo; NF=$(python3 -c "import numpy as np;print(len(np.fromfile('meta.bin','f4'))//16)"); H=$((NF*6/10))
python3 seg.py 0 $H s0 & python3 seg.py $H 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $2; ls -la $2
