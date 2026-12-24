# MC40: medidas do modelo

Eixos: `f` à frente do eixo dianteiro, `l` para a esquerda, `z` para cima, em mm.
Origem: **M** medido em foto com a câmera calculada (4 fotos: duas de 2022, duas de 2026), **P** publicado pela equipe ou imprensa, **E** estimado.

| Item | Valor | Origem |
|---|---|---|
| Entre-eixos | 2503 ± 44 (modelo: 2500) | M |
| Largura da carroceria | cerca de 1950 (meia largura 965 a 997) | M |
| Bico | f 1050 a 1177, z 344 a 393 | M |
| Ponta do defletor | f 1120 a 1282 | M |
| Duto do capô | f 741 a 305, z 421 a 623 | M |
| Crista do para-lama dianteiro | f -33 a 166, z 691 a 737 | M |
| Crista do para-lama traseiro | f -2462 a -2656, z 787 a 809 | M |
| Base do para-brisa no centro | f -335, z 730 | M |
| Topo do para-brisa no centro | f -859, z 974 | M |
| Ponto mais alto do teto | f -1258, z 1063 ± 26 | M |
| Janela lateral | f -729 a -1605, z 706 a 977 | M |
| Barbatana, versão 2022 | topo f -1670, z 1230; base f -1455, z 1042 | M |
| Barbatana, versão 2026 | cerca de 250 mm mais atrás | M (uma foto) |
| Borda traseira | f -3190 a -3330, z 690 a 780 | M |
| Fim do difusor | f -3513 a -3594, z 100 a 140 | M |
| Placa da asa | f -3706, z 828 a 995, l ± 1022 | M |
| Asa, versão 2026 | cerca de 50 mm mais baixa | M (uma foto) |
| Pneus | raio 315 e 330, largura 270 e 300 | E |
| Bitolas | 1620 na frente e atrás | E |
| Rodas | BBS de 18 pol., porca central | P |
| Chassi, motor, câmbio | Metalmoro MR18, Honda K20 turbo, Sadev ST90 | P |
| Interior | todo | E |

## Como conferir

`bash build/tmp/car.sh 2026` refaz o modelo e grava `build/tmp/cmp_mc40.jpg`, com o contorno do modelo sobre as quatro fotos.
A foto de frente de 2026 tem a câmera menos precisa: retrovisores e asa saem deslocados nela e batem na foto lateral.

## O que melhoraria com fotos da equipe

Entre-eixos, bitola e medida dos pneus exatos; frente, lado, traseira e cima tiradas de longe com zoom; cockpit e volante;
suspensão; cofre do motor; e uma foto com trena ou medida conhecida.

Logotipos de marcas não entram no modelo.
