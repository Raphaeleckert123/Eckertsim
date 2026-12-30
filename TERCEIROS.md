# Material de terceiros

O arquivo [LICENSE](LICENSE) (MIT) cobre o que foi feito neste projeto: motor, física, ferramentas, modelos, texturas geradas, sons sintetizados e documentação. O que vem de fora segue a licença de origem:

| Material | Onde está | Origem | Licença |
|---|---|---|---|
| Traçados, muros e prédios das pistas | `game/pistas`, `data`, modelos das pistas | © colaboradores do [OpenStreetMap](https://www.openstreetmap.org/copyright) | ODbL 1.0: quem redistribuir os dados do mapa, ou uma base derivada deles, mantém o crédito e a mesma licença |
| Relevo de Guaporé | `game/pistas/guapore` | Agência Nacional de Águas e Saneamento Básico (ANA/SNIRH) | dado público, com citação da fonte |
| Relevo do Velopark | `game/pistas/velopark`, `data/velopark` | Agência Nacional de Águas e Saneamento Básico (ANA/SNIRH) | dado público, com citação da fonte |
| Laser, relevo e foto aérea dos EUA | relevo de Indianápolis, St. Petersburg e Long Beach | USGS 3DEP, USDA NAIP | domínio público |
| Relevo de Tarumã | relevo da pista e do entorno | ANA e IEDE-RS | dados públicos, com citação da fonte |
| Relevo distante | horizonte de Tarumã | Copernicus GLO-30, © DLR e Airbus, fornecido pela União Europeia e pela ESA | licença do Copernicus DEM, com citação da fonte |
| Corpos humanos | `game/pessoas/pessoa*.glb`, `publico.glb`, equipes | Human Base Meshes, Blender Studio | CC0 |
| Animações das equipes | modelos das equipes | Universal Animation Library, Quaternius | CC0 |
| Árvores escaneadas e texturas de chão | `game/vegetacao`, `game/pistas/comum/texturas/real_*` | Poly Haven | CC0 |
| Godot Engine e godot-cpp | versão Godot do jogo, `legado/godot/bin/indysim.dll` | Godot Engine | MIT, texto abaixo |

## Marcas
A licença MIT não dá direito sobre marcas. IndyCar, Indianapolis Motor Speedway, Dallara, MC Tubarão e os demais nomes pertencem aos seus donos e aparecem só para identificar o que é representado. Este é um projeto de fã, gratuito e sem vínculo com eles.

## Godot Engine e godot-cpp

```
# MIT License

Copyright (c) 2017-present Godot Engine contributors.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

- **Firing Order**, de Meenic (https://github.com/Meenic/firing-order, versão 0c00b52), licença MIT: simulação dos gases do motor do MC40. Cópia em `third_party/firing-order`, com a licença e uma alteração: a variação da queima na marcha lenta virou ajuste (`idleVar`).
