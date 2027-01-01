# Carros feitos a partir do Tripo

O Tripo entrega uma casca só, torta, com piloto e rodas fundidos e uma textura borrada. Daqui sai um carro no padrão do MC40 e do MRX: a textura do Tripo é descartada e cada cor vira um material do jogo.

## Passos

1. `node tools/tripo/descomprime.mjs original.glb pasta/d.glb` abre o arquivo comprimido (precisa de `@gltf-transform`, `meshoptimizer`). Arquivo sem compressão entra direto como `d.glb`.
2. `python tools/tripo/abre.py pasta` solda os pontos e lista as ilhas soltas.
3. `python tools/tripo/nivela.py pasta` nivela pelos quatro centros de roda e dá a escala pelo entre-eixos (`pasta/rodas.json`).
4. `python tools/tripo/mapa.py pasta` diz onde fica no carro cada ponto da textura; serve só para achar a cor de cada lugar.
5. `tools/tripo/carros/<carro>_limpa.py` corta rodas, piloto e volante e marca as cores.
6. `tools/tripo/carros/<carro>.py` corta a malha na linha entre as cores (`tintas.py`), reduz e monta rodas, cabine, piloto, luzes e vidros (`comum.py`). Volante, braços e mostrador são os do MRX.

Os originais do Tripo ficam fora do repositório.

## Aldee Spyder (`aldee_spyder`)

Não achei medida publicada do Spyder. **Tudo abaixo é estimado.**

| Item | Valor | De onde vem |
|---|---|---|
| Entre-eixos | 2.350 mm | o publicado para o cupê da Aldee |
| Comprimento, largura, altura | cerca de 4.040, 1.970 e 1.240 mm | proporção do modelo com esse entre-eixos; a largura inclui a lâmina e a asa |
| Pneus | raio 265 mm na frente, 283 mm atrás | proporção do modelo |
| Bitolas | 1.490 e 1.520 mm | proporção do modelo |
| Peso com piloto | 660 kg | cupê publicado com 680 kg |
| Motor | VW AP, 150 kW, 225 Nm, 7.200 rpm | palpite para um AP 2.0 de corrida |
| Aerodinâmica e aderência | `aldee_spyder_spec()` em `native/src/carro/car.h` | palpite, abaixo do MRX |

Triângulos: 150 mil na carroceria, 9.480 por roda. O banco do piloto é o do passageiro espelhado, porque no Tripo o piloto estava fundido nele.

## Metalmoro Vettore (`vettore`)

Publicados: 600 kg e motor Ford Duratec 2.0 (temporada 2024). **O resto é estimado.**

| Item | Valor | De onde vem |
|---|---|---|
| Entre-eixos | 2.360 mm | escala do modelo pelo diâmetro de um slick de aro 17 |
| Comprimento, largura, altura | cerca de 4.030, 1.980 e 1.200 mm | proporção do modelo com esse entre-eixos |
| Pneus | raio 305 mm na frente, 315 mm atrás | proporção do modelo |
| Bitolas | 1.560 e 1.655 mm | proporção do modelo |
| Peso com piloto | 680 kg | 600 kg publicados mais piloto |
| Motor | 132 kW, 210 Nm, 7.000 rpm | palpite para o Duratec 2.0 |
| Aerodinâmica e aderência | `vettore_spec()` em `native/src/carro/car.h` | palpite |

O lado esquerdo é o direito espelhado, porque no Tripo os dois saíram diferentes. O para-brisa e os vidros laterais são novos, encaixados nas aberturas. O "01" e a faixa "VETTORE" foram refeitos; nenhum logotipo.

## Aldee 118 (`aldee118`)

Veio com 5 milhões de triângulos e com o interior já modelado (painel, banco, gaiola, motor), que foi mantido. **Tudo abaixo é estimado, menos o entre-eixos.**

| Item | Valor | De onde vem |
|---|---|---|
| Entre-eixos | 2.350 mm | o publicado para o cupê da Aldee |
| Comprimento, largura, altura | cerca de 4.280, 1.970 e 1.300 mm | proporção do modelo com esse entre-eixos; inclui lâmina, difusor, espelhos e asa |
| Pneus | raio 276 mm na frente, 286 mm atrás | proporção do modelo |
| Bitolas | 1.476 e 1.534 mm | proporção do modelo |
| Peso com piloto | 760 kg | palpite: cupê publicado com 680 kg mais piloto |
| Motor | 190 kW, 320 Nm, 7.000 rpm | palpite para um motor turbo |
| Aerodinâmica e aderência | `aldee118_spec()` em `native/src/carro/car.h` | palpite, com mais carga que os outros por causa da asa e da lâmina |

O passo 1 deste carro é `carros/aldee118_abre.py` com `reduz.mjs`, no lugar de `abre.py` e `mapa.py`. Os patrocínios da textura saíram; ficaram o "118" e o nome "ALDEE", refeitos.

## Acabamento (30/12/2026)

Tudo sai dos scripts de cada carro; nada foi retocado à mão no GLB.

| Função | Onde | Para que serve |
|---|---|---|
| `tintas.pinta` | `tools/tripo/tintas.py` | refaz a cor por contorno desenhado em uma vista (mm), só no que está à vista: moldura do para-brisa, lanternas e placa do Vettore |
| `tintas.tubo` | idem | tira os calombos de um cano: eixo reto e raio médio (abafadores do 118 e do Spyder) |
| `comum.friso` | `tools/tripo/comum.py` | borracha de largura constante em volta do para-brisa (118) |
| `comum.letreiro` | idem | número e nome recortados da fonte e deitados na lataria |
| `cabine.extras` | `tools/blender/cabine.py` | rádio, fusíveis, regulagem de freio, luzes de aviso e extintor |

As cintas e os suportes dos abafadores, o defletor do Spyder e as peças de cabine são **estimados**: nenhuma foto mostra essas peças de perto.

## Volantes

Um por carro, em `tools/blender/volante_mrx.py` (`ESTILO` e `volante_de`; `piloto(..., vol=...)` escolhe). O lado do aro onde ficam as mãos é igual em todos, para luvas e braços continuarem encaixando.

| Carro | Forma | Origem |
|---|---|---|
| MRX | redondo, preto em cima e vermelho embaixo | M, foto da cabine do nº 28 |
| Aldee 118 | redondo, todo preto, três raios largos em T | forma lida na foto de outro Aldee cupê de corrida, de 1995 (blogdocarelli.blogspot.com, 2023/04) |
| Aldee Spyder | base reta, raios de alumínio furados, marca azul no topo | E: nenhuma foto da cabine achada |
| Vettore | aberto em cima, base reta, placa de fibra com botões | E: nenhuma foto da cabine achada |

## GT40 P2 no 5, fotos (so links, 01/01/2027)
- No 5 preto e vermelho, 3/4 de frente: curvados.com.br, "MC Tubarao contara com tres carros na abertura do Gaucho de Endurance em Guapore" (03/2026).
- Azul (Velopark, 12/2025), frente, tras, fabrica: nivelandoaengenharia.com.br, "MC Tubarao is developing a new prototype" (01/12/2025).
- Bruto em escala: entre-eixos 2,50 m, largura x 0,94 = 1,89 m, comprimento 4,44 m (estimados). Falta trocar: fosso e hastes do capo por painel de aletas, farol com LED em C, limpador e a barbatana do teto que as fotos nao tem.

## GT40 P2 no jogo (01/01/2027)
- `tools/tripo/carros/gt40_p2.py <enc.npz> <saida.glb> [azul]`, do modelo bruto num passo só. Ids `gt40_p2` (nº 5) e `gt40_p2_azul`. Mesmo 3D, só muda a pintura, sem logotipos.
- **Piloto central** no GT40 P2 e no MR18 (mesmo chassi). Medido na foto de frente do MR18 nº 110: câmera resolvida por rodas, asa e espelhos, capacete a ~4 cm do meio (±8 cm).
- Ficha: `native/tests/gt40_real_test.cpp` compara com a volta real de 1:06,957 em Guaporé, segundo a segundo. Fim de reta 238 km/h nos dois. Marchas 3 a 6 medidas; peso, potência, carga e arrasto são estimados, ajustados para bater com a volta.
- Som: apito medido na [onboard](https://www.instagram.com/reel/DV57HuYDmUA/) (só números). Vale também para o MR18, por indicação do Raphael.
- A carroceria subiu 22 mm em relação ao bruto: a roda furava o para-lama.

## MR18 e AJR no jogo
- `tools/tripo/carros/mr18.py` e `ajr.py`, também do bruto num passo só. O bruto do Tripo é melhor que o limpo: alisar e espelhar deformava farol e aletas.
- **Apito refeito (01/01/2027):** o Raphael achou o primeiro esquisito. Erro: tom puro preso ao giro; a linha fixa de 11,4 kHz parece defeito do áudio do vídeo. No espectro a turbina tem embalo próprio: 6 a 9,3 kHz em meio segundo, queda lenta sem o pé, chiado largo acima de 9,6 kHz. Aprovação de ouvido pendente.
- **Redução com gases (01/01/2027, pedido do Raphael):** `gases_reducao()` em `sound.h`, GT40 P2 e MR18. Medido na mesma onboard, freada da curva 1: cada marcha para baixo é uma pancada de 50 a 100 ms, 12 a 16 dB acima do fundo de 400 a 4.000 Hz, com estalos menores atrás; entre elas a nota some e fica um ronco grave. A quantidade dos estalos soltos é estimada. Os outros carros saem idênticos no `mesa_test`.
