# IndySim
Simulador de corrida para PC com force feedback: IndyCar IR-18 em Indianápolis, mais Tarumã, St. Petersburg e o MC Tubarão MC40.
Godot 4.7.1 para imagem, som e menus; física a 1 kHz e FFB (DirectInput) em C++ próprio; modelos gerados por script no Blender 5.3.

## Jogar
Passo a passo de instalação, controles e volante: **[Como instalar e abrir](docs/INSTALAR.md)**. Windows de 64 bits, sem precisar compilar.

## Pastas
- `native/src`: física, pneus, corrida, direção de prova, som e FFB. `native/tests`: testes sem o Godot.
- `game`: projeto do Godot. `tools/blender` e `tools/geo`: modelos e pistas a partir das medidas.
- `docs`: [roadmap](docs/ROADMAP.md), medidas e fontes.

## O que não vem no repositório
Só faz falta para compilar ou refazer os modelos; para jogar não precisa.
- `toolchain/`: compilador llvm-mingw para Windows x64.
- `third_party/godot-cpp`: https://github.com/godotengine/godot-cpp, versão 10.0.1-stable.
- `data/raw/`: laser, relevo e foto aérea; `python tools/geo/fetch.py` baixa de novo.
- `tools/cad/venv/`: Python com build123d, numpy, scipy e Pillow.

## Montar e testar
```
python build.py godot
python build.py test
build/sim_test.exe game/data/ims.trk
godot --headless --path game --import
godot --headless --path game -s res://tests/smoke.gd
```

## Dados
Mapa: © colaboradores do OpenStreetMap (ODbL). Laser, relevo e foto aérea de Indianápolis: USGS 3DEP e NAIP. Relevo de Tarumã: ANA (2,5 m) e IEDE-RS (1:25.000).

## Aviso
Projeto de fã, gratuito e sem vínculo com IndyCar, Indianapolis Motor Speedway, Dallara, MC Tubarão ou qualquer marca citada. Os nomes só identificam os carros e as pistas representados.
Corpos: Human Base Meshes (Blender Studio, CC0). Animações: Universal Animation Library (Quaternius, CC0). Motor: Godot (MIT).
