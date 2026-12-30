#          liq E   nu  dt     damp STF CAP dur file    fr  creep yield massa colla gravita-dopo     (circa 20 minuti)
gcc -O3 -march=native -ffast-math mpm.c -o mpm -lm; gcc -O3 -march=native -ffast-math -DNX=82 -DNY=116 '-DOY=(-1.f)' mpm.c -o mpm_l -lm
[ -s b25.ok ] || (./mpm 0 900 .40 .0003 .5 .6 8 2.6 b25.bin .6 0 1 2.2 0 && echo 1 > b25.ok) &
[ -s b50.ok ] || (./mpm 0 170 .42 .00042 4.5 .8 12 2.8 b50.bin .8 2 .15 3.0 0 && echo 1 > b50.ok) &
wait
[ -s b75.ok ] || (./mpm 0 90 .43 .00042 1.6 1.5 16 3.0 b75.bin .8 5 .1 3.4 0 && echo 1 > b75.ok) &
[ -s b100.ok ] || (./mpm_l 0 100 .44 .00042 .2 0 1 3.4 b100.bin .12 38 .0001 4 0 11 && echo 1 > b100.ok) &
wait
