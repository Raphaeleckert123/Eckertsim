# Palio Fire 1.0, 2 portas (2001 a 2004)

Carro de rua do dono do projeto, prata, sem placa e sem logotipo. Id `palio_fire`, ficha 110, modelo `game/carros/turismo_palio/turismo_palio.glb`. Fica fora dos campeonatos.

## Modelo

Feito por superfícies em `tools/carros/palio.py` (base em `malha.py`, conferência em `ver3d.py`): `python3 tools/carros/palio.py` grava o GLB. Precisa de numpy, Pillow, shapely e mapbox_earcut.
As medidas saíram de 16 fotos do carro: as câmeras foram resolvidas juntas e a escala é o entre-eixos de fábrica. As fotos não entram no repositório.

- Faróis e lanternas em 3D: `concha` (refletor), `bulbo` (lâmpada) e `pris` (escamas da lente). Servem de base para os outros carros.
- Interior pelas fotos do dono, no nó `cabine`, para trocar fácil quando vier a fotogrametria. Sem banco de trás e com gaiola, a pedido. A gaiola e a chapa do porta-malas são desenho nosso. Os ponteiros de velocidade (0 a 200 km/h) e de combustível são os nós `ponteiro_vel` e `ponteiro_comb`, com o eixo no centro do mostrador; `Jogo::poe_carro` gira, e modelo sem esses nós não muda. Li o mostrador da esquerda como combustível: a foto está borrada ali.
- Piloto, capacete e mãos copiados de `turismo_celta.glb`.

## Ficha

| Dado | Valor | Origem |
|---|---|---|
| Peso | 915 kg, mais piloto e meio tanque | fábrica |
| Potência e torque | 55 cv a 5.500 rpm; 8,5 kgfm a 2.500 rpm | fábrica |
| Entre-eixos | 2.361 mm | fábrica |
| Bitolas | 1.430 e 1.404 mm | medidas nas fotos |
| Pneu | 165/70 R13 | fábrica |
| Arrasto | Cx 0,33 | fábrica; área estimada |
| Marchas | 4,273 / 2,238 / 1,520 / 1,156 / 0,872 x 4,357 | estimado |
| Aderência, centro de massa, inércias, molas, freio, direção | ver `palio_fire.h` | estimado |
| Som | emprestado do Minelli | provisório |

## Medido na simulação

- Tarumã, piloto automático: 1:46,7, com 144 km/h de máxima.
- Velocidade final calculada: 156 km/h (fábrica: 150).
- 0 a 100 km/h em 17,0 s no plano (fábrica: 16,3); antes eram 21. Causa: a roda leve e a relaxação longitudinal do pneu formam uma mola quase sem amortecimento em baixa velocidade (a única perda era `av`, que some com o carro parado), e a roda ia e voltava a uns 20 Hz até 30 km/h, com a força trocando de sinal. `amort_pneu` (s) na ficha amortece a carcaça. Só o Palio usa (.008); com 0 a conta é a mesma de antes, e Aldee, Minelli, MC40 e Vettore repetem a volta no centésimo.
- Som próprio (`SOM_PALIO`): 999 cm3, 70 x 64,9 mm, taxa 9,5; coletor, catalisador, dois abafadores e equilíbrio entre faixas são estimados. Nenhuma gravação foi usada. Ver docs/som.md.
- Caixa de roda traseira, calha do capô e canto da churrasqueira fechados com chapa escura. As chapas do porta-malas ficam uns 2 cm por dentro do forro, porque a malha simplificada do jogo encosta uma na outra.
- `silhueta_test` falha em "lado a lado, 4 cm dentro" também sem este carro.
