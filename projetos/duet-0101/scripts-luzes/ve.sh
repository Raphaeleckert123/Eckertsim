#!/bin/bash
# ve.sh nome res amostras vista... -> o/nome-N.png, uma por processo
n=$1;r=$2;a=$3;shift 3;i=0;for v in "$@";do (python3 shot.py $n.glb o/$n-$i- $r $a $v >/dev/null 2>o/$n.err; mv o/$n-$i-0.png o/$n-$i.png)& i=$((i+1));[ $((i%2)) = 0 ] && wait;done;wait;python3 folha.py o/$n.jpg 2 $(for((k=0;k<i;k++));do echo o/$n-$k.png;done)
