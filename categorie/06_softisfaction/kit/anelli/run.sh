#!/bin/bash
# uso: bash run.sh uscita.mp4   (numero di anelli, varco, gravita in scena.py; colori degli anelli in r.c TINT/SW1/SW2; scritte in film.py; melodia in audio.py)
# "python3 scena.py" prova 120.000 partite e tiene la piu bella (~3 min); "python3 scena.py SEME" ne rifa una. Anteprima: python3 bake.py 16; python3 still.py t.jpg 0.3 6 16 25
set -e
[ -f g.npz ] || cp "${KIT:-..}/disegno/g.npz" .   # ombre delle foglie, in comune con disegno
[ -x sim ] || gcc -O3 -march=native -ffast-math sim.c -o sim -lm
[ -f out.bin ] || python3 scena.py
python3 bake.py 49; python3 audio.py; N=$(python3 -c "import film;film.setup(False);print(film.NF)")
python3 seg.py 0 $((N/2)) s0 & python3 seg.py $((N/2)) $N s1 & wait
printf "file s0.mp4\nfile s1.mp4\n" > l.txt; ffmpeg -y -loglevel error -f concat -i l.txt -i a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $1; ls -la $1
