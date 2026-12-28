# Eckert Sim
Simulador de corrida para PC com force feedback: IndyCar IR-18 em Indianápolis, St. Petersburg e Long Beach, e os protótipos MC Tubarão MC40, Metalmoro MRX e Vettore, Sigma G5, Aldee Spyder e Aldee 118 em Tarumã.
Motor próprio em C++ e Direct3D 12, física a 2 kHz e FFB (DirectInput) próprios; modelos gerados por script no Blender 5.3. A versão anterior, em Godot, foi descontinuada; o código fica no repositório como histórico.

## Clima
Pancadas de chuva passam pela pista levadas pelo vento, com radar na tela: pode chover em uma curva e em outra não. A água escorre pelo relevo, forma poças e seca primeiro no trilho dos pneus. Temperatura do ar e do asfalto mexem no pneu, no motor e na asa. Zebra e tinta molhadas escorregam, e o pneu de chuva cozinha na pista seca.

## Jogar
Passo a passo de instalação, controles e volante: **[Como instalar e abrir](docs/INSTALAR.md)**. Windows de 64 bits, sem precisar compilar.

### Requisitos

| | Mínimo (720p, 30 a 45 quadros/s) | Recomendado (1080p, 60 ou mais) |
|---|---|---|
| Sistema | Windows 10 ou 11, 64 bits, Direct3D 12 | o mesmo |
| Placa de vídeo | GTX 1060 6 GB ou RX 580 | RTX 3060 ou RTX 4060 |
| Processador | 6 núcleos (Ryzen 5 2600, i5-8400) | Ryzen 5 5600 ou equivalente |
| Memória | 8 GB | 16 GB |

Em Ajustes, Gráficos e tela, há quatro qualidades prontas. Medido em Tarumã com 20 carros, 1080p, na RTX 4060: baixa 147 quadros/s, média 105, alta 83 e máxima 64.

São estimativas: o jogo só foi medido em uma RTX 4060 com Ryzen 7 5700X, onde faz 85 quadros/s em 1080p com 40 carros em Tarumã e usa cerca de 1,4 GB de vídeo e 1 GB de memória. O detalhe se ajusta sozinho para manter o ritmo.

## Pastas
- `native/src`: física, pneus, corrida, direção de prova, som e FFB. `native/tests`: testes sem o Godot.
- `engine`: motor próprio ([como funciona](docs/MOTOR.md)). `game`: modelos, texturas e dados dos dois, e o projeto do Godot. `tools/blender` e `tools/geo`: modelos e pistas a partir das medidas.
- `docs`: [roadmap](docs/ROADMAP.md), [12 Horas de Tarumã online](docs/12h_taruma.md), medidas e fontes.

## O que não vem no repositório
Só faz falta para compilar ou refazer os modelos; para jogar não precisa.
- `toolchain/`: compilador llvm-mingw para Windows x64.
- `third_party/godot-cpp`: https://github.com/godotengine/godot-cpp, versão 10.0.1-stable.
- `data/raw/`: laser, relevo e foto aérea; `python tools/geo/fetch.py` baixa de novo.
- `tools/cad/venv/`: Python com build123d, numpy, scipy e Pillow.

## Montar e testar
```
python build.py motor
build/motor.exe game --prova
python build.py godot
python build.py test
build/sim_test.exe game/data/ims.trk
godot --headless --path game --import
godot --headless --path game -s res://tests/smoke.gd
```

## Dados
Mapa: © colaboradores do OpenStreetMap (ODbL). Laser, relevo e foto aérea de Indianápolis: USGS 3DEP e NAIP. Relevo de Tarumã: ANA (2,5 m) e IEDE-RS (1:25.000).

## Licença
[MIT](LICENSE). Pode usar, mudar e distribuir, mantendo o aviso. O que é de terceiros (mapa, relevo, árvores, corpos) está em [TERCEIROS.md](TERCEIROS.md).

## Aviso
Projeto de fã, gratuito e sem vínculo com IndyCar, Indianapolis Motor Speedway, Dallara, MC Tubarão, Metalmoro, Sigma, Aldee ou qualquer marca citada. Os nomes só identificam os carros e as pistas representados.
Corpos: Human Base Meshes (Blender Studio, CC0). Animações: Universal Animation Library (Quaternius, CC0). Árvores e texturas de chão: Poly Haven (CC0). Versão anterior: Godot (MIT).
