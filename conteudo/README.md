# Conteudo x engine

Padrao dos principais simuladores: a engine nao conhece carro nem pista;
o conteudo declara, a engine executa.

- `conteudo/cockpit.h` — interface do cockpit (descritor).
- `conteudo/carros/<id>/cockpit.h` — cockpit de cada carro. Nao fica na engine.
- `conteudo/carros/registro.h` — por carro: ficha de fisica, som, cockpit, modelo, pintura.
- `conteudo/pistas/registro.h` — por pista: modelo, fisica (.trk/.box), grid.

Onde o resto ainda vive (migracao pendente, sem quebrar build):
- Fichas de fisica: `native/src/carros/*.h` (nucleo compartilhado com o servidor; mover
  exige o servidor ler de `conteudo/` tambem).
- Perfis de som: `native/src/som/motores/perfis.h` (idem).
- Modelos/pinturas: `game/models`, `game/textures/pinturas` (binario; mover quebra
  instalador e caminhos do menu — fazer com o Claude na maquina do Raphael).
- Registro do menu: `CARROS`/`PISTAS` em `engine/src/menu.cpp` (ler dos registros acima).
- Carros novos (Sigma, Vettore, Hayabusa, Spyder, Aldee, MRX): ficha, som e cockpit
  prontos; faltam .glb/pintura e registro no menu/sala.
