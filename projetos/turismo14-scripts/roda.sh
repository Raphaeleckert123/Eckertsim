A="polo ka etios onix-hatch onix-sedan celta-2p corsa-2p"
for c in $A; do echo $c; done | xargs -P4 -I{} sh -c "[ -n '$1' ] && python reduz.py {} $1 .5 >/dev/null 2>&1; python turismo14.py {} \$PWD/{}-limpo.glb {}.blend > b-{}.txt 2>&1"; grep -hE "Error|^tri|not valid" b-*.txt | tr '\n' ' '
for c in $A; do echo $c; done | xargs -P3 -I{} sh -c 'python checa.py {} 2>&1 | grep -v "nunca aparece" | tail -8'
