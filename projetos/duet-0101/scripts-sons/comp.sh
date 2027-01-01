cd /home/user/sim/native; FL="-std=c++20 -O2 -march=x86-64-v2 -ffast-math -Isrc -Isrc/som -Isrc/carro -Isrc/pista -Isrc/base -Isrc/fisica -w"
for f in car:src/carro/car.cpp track:src/pista/track.cpp; do [ -f /tmp/b/${f%%:*}.o ] || g++ $FL -c ${f#*:} -o /tmp/b/${f%%:*}.o & done; wait
g++ $FL tests/som_mostra.cpp /tmp/b/car.o /tmp/b/track.o -o /tmp/b/mostra -lpthread
