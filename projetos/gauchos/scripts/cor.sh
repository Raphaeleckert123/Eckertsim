# cor.sh [a] : regenera; com a refaz a casca
python3 - <<'P'
p='/home/user/eck/tools/tripo/carros/ajr_limpa.py';s=open(p).read();L=s.split('\n')
i=[k for k,l in enumerate(L) if l.startswith('# para-lama dianteiro novo')][0];a=[k for k,l in enumerate(L) if l.startswith('V, F = metade')][0]
open('la.py','w').write('\n'.join(L[:a]).replace('__file__',repr(p))+"\nC={}\n"+'\n'.join(L[a:i])+"\nnp.savez(D+'casca.npz',V=V,F=F)\n")
P
if [ "$1" = a ]; then python3 la.py t_ajr > la.log 2>&1 || tail -3 la.log; fi
python3 lb.py t_ajr > lb.log 2>&1 || tail -4 lb.log
