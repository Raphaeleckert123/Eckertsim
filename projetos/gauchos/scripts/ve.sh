python3 -c "
import numpy as np
g=np.load('t_ajr/g.npz');np.savez('t_ajr/v.npz',V=g['P']/1.02,F=g['F'],cl=g['cl'])"
o=$1;shift;python3 perto.py t_ajr/v.npz $o "$@" >/dev/null 2>&1
