# bash cerca.sh A B : prova i semi da A a B in cartelle proprie (s<seme>) e stampa le partite trovate
for s in $(seq $1 $2); do mkdir -p s$s; (cd s$s; timeout ${TM:-90} ../sim $s | grep -v niente > o.txt; [ -s o.txt ] && echo "$s: $(cat o.txt)" || rm -rf ../s$s); done
