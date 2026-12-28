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
| Comprimento, largura, altura | cerca de 4.040, 1.900 e 1.230 mm | proporção do modelo com esse entre-eixos; a largura inclui a lâmina e a asa |
| Pneus | raio 265 mm na frente, 283 mm atrás | proporção do modelo |
| Bitolas | 1.490 e 1.520 mm | proporção do modelo |
| Peso com piloto | 660 kg | cupê publicado com 680 kg |
| Motor | VW AP, 150 kW, 225 Nm, 7.200 rpm | palpite para um AP 2.0 de corrida |
| Aerodinâmica e aderência | `aldee_spyder_spec()` em `native/src/car.h` | palpite, abaixo do MRX |

Triângulos: 150 mil na carroceria, 9.480 por roda. O banco do piloto é o do passageiro espelhado, porque no Tripo o piloto estava fundido nele.
