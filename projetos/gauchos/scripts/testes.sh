#!/bin/bash
# compila e roda no linux os testes que valem para carro novo
cd /home/user/eck; I=$(for r in native/src; do for d in $r $(find $r -type d); do echo -n "-iquote $d "; done; done); mkdir -p /tmp/t
for t in ${@:-carros_novos_test som_danos_test cockpit_test som_carros_test}; do
 ( g++ -std=c++17 -O2 -w $I -o /tmp/t/$t native/tests/$t.cpp native/src/*/car.cpp native/src/*/track.cpp 2>/tmp/t/$t.err || { echo "FALHOU $t"; grep error /tmp/t/$t.err | head -5; } ) & done; wait
