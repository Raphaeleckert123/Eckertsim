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

## Metalmoro MR18 (`mr18`): só por fora, ainda não está no jogo

Forma bruta do Tripo a partir de três fotos do carro #4 (2013/14): frente, lado direito e traseira. **Todas as medidas são estimadas.**

| Item | Valor | De onde vem |
|---|---|---|
| Pneus | raio 320 mm | palpite para slick de aro 18; é ele que dá a escala |
| Entre-eixos | cerca de 2.550 mm | proporção do modelo |
| Comprimento, largura, altura | cerca de 4.110, 1.810 e 1.000 mm | proporção do modelo |

O lado esquerdo é o direito espelhado. O script é `carros/mr18_limpa.py` e lê `p.npy` e `f.npy` (pontos e triângulos do GLB aberto, eixos do Tripo).

Falta: topo dos para-lamas (o corte das rodas levou e a caixa de roda aparece no lugar), contorno dos vidros, restos no para-lama traseiro, número e faixas, vidro de verdade, cabine, piloto, luzes, ficha de física, som e registro em `conteudo/carros/registro.h`.
