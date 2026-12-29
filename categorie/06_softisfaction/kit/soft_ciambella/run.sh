#!/bin/bash
# uso: bash run.sh uscita.mp4   (circa 35 minuti, in sottofondo). Argomenti mpm: water E nu dt damp STF CAP durata file attrito creep yield
set -e
python3 pre.py; for f in mpm mpm_w; do gcc -O3 -march=native -ffast-math $f.c -o $f -lm 2>/dev/null; done; gcc -O3 -march=native -ffast-math -shared -fPIC r8.c -o r8.so -lm 2>/dev/null
./mpm 0 450 .40 .00028 .6 .6 8 4.2 b25.bin .25 0 1 & ./mpm 0 200 .42 .00028 .5 .8 12 4.2 b50.bin .15 0 1 & wait
./mpm 0 45 .44 .0002 1.5 1.5 20 5.0 b75.bin .08 6 .1 & ./mpm_w 1 900 .11 .0003 .6 0 1 5.0 b100.bin .02 0 1 & wait
rm -f irr.npy; python3 st.py 10 200 420 700 1000 1060; echo "guarda ts.jpg"; [ -z "$1" ] && exit
python3 aud.py; python3 seg.py 0 700 s0 & python3 seg.py 700 99999 s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $1; ls -la $1
