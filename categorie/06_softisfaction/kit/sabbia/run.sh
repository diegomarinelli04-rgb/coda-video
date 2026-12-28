#!/bin/bash
# uso: bash run.sh uscita.mp4   (disegno, colori, tempi e scritte in film.py; DARK=0 sabbia chiara; anteprima: python3 still.py t.jpg 0.4 11 22 25)
set -e
python3 -c "import film;film.compile_()"; python3 audio.py; N=$(python3 -c "import film;print(film.NF)")
python3 seg.py 0 $((N/2)) s0 & python3 seg.py $((N/2)) $N s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $1; ls -la $1
