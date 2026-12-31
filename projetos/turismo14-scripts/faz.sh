c=$1; python cont.py $c && python limpo.py $c > l-$c.txt 2>&1; tail -1 l-$c.txt; grep -E "vidro|soltos|Err" l-$c.txt; python reduz.py $c 85000 .5|tail -1 && python prev.py $c
