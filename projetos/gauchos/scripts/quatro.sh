# quatro.sh glb saida.jpg vistas... : cada vista num processo, folha 2 colunas
g=$1;o=$2;shift 2;i=0;fs="";for v in "$@";do python3 gv.py $g t_ajr/ba.npz 1.02 /tmp/q$i $v >/tmp/q$i.log 2>&1 & fs="$fs /tmp/q${i}_0.jpg";i=$((i+1));done;wait;python3 colha.py $o $fs
