#!/bin/bash
# uso: bash run.sh uscita.mp4   (~10 min + 3 di montaggio; gocce DR, colori PAL, tempi e scritte in film.py; anteprima: python3 still.py t.jpg 0 3 8 12)
set -e
python3 -c "import film;film.compile_();film.setup();print('lustrino',film.target())"; python3 audio.py; N=$(python3 -c "import film;print(film.NF)")
python3 seg.py 0 $((N*6/10)) s0 & python3 seg.py $((N*6/10)) $N s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -c copy m.mp4
python3 ruota.py m.mp4 a.wav ${K0:-662} $1; ls -la $1   # K0 = fotogramma da cui il film comincia (il film e' un anello)
