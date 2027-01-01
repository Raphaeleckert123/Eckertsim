# gera.sh nomes...
cd /home/user/sim/native; mkdir -p /tmp/b
FL="-std=c++20 -O2 -march=x86-64-v2 -ffast-math -Isrc -Isrc/som -Isrc/carro -Isrc/pista -Isrc/base -w"
g++ $FL tests/gera_ondas.cpp -o /tmp/b/gera -lpthread || exit 1
for n in "$@"; do S=$(python3 -I - $n <<'P'
import sys,re
ns={};exec(open('/tmp/fichas.py').read(),ns); e=re.search(r'\{(.*?)\}',open('/home/user/sim/native/src/som/motores/perfil.h').read()).group(1).replace(' ','').split(',')
print(e.index(ns['C'][sys.argv[1]][0]))
P
); /tmp/b/gera $S $n src/som/motores/ondas/$n.h || echo FALHA $n; done
