#!/bin/bash
# uso: bash run.sh uscita.mp4   (~55 min, in sottofondo; sagome NAME/shape, colori COL, copione SQ in film.py; anteprima: python3 still.py t.jpg 0 2.1 5.4 10.4 12.5)
set -e
rm -f st.npy; python3 -c "import film;film.compile_()"; python3 audio.py; N=$(python3 -c "import film;print(film.NF)")
python3 seg.py 0 $((N*56/100)) s0 & python3 seg.py $((N*56/100)) $N s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $1; ls -la $1
