#!/bin/bash
# faz.sh carro pasta tri : limpa + monta e poe no jogo
cd /home/user/w; python3 ../eck/tools/tripo/carros/$1_limpa.py t_$2 > t_$2/limpa.log 2>&1 || { tail -5 t_$2/limpa.log; exit 1; }; grep -v INFO t_$2/limpa.log | tail -4
mkdir -p ../eck/game/carros/$1; python3 ../eck/tools/tripo/carros/$1.py t_$2 $3 /home/user/eck/game/carros/$1/$1.glb > t_$2/monta.log 2>&1 || { tail -8 t_$2/monta.log; exit 1; }; grep -v INFO t_$2/monta.log | tail -3 | cut -c1-300
