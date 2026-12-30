# Sigma V8 nº 121

Pedido do Raphael (30/12/2026): "Reutilizar o Sigma 12 para fazer o outro Sigma azul V8 que andava que era um g5 capado".

## Qual carro
**Sigma P1 G5 nº 121 da Tech Force**, azul, chassi G5-4, de Jindra Kraucher. Foi o primeiro chassi feito já como G5 e vice-campeão do Endurance Brasil de 2023 [1]. No Gaúcho de Endurance correu com Ricardo Haag e Gerson Zarpelão Jr. em 2025 [2][3] e com Marcelo Vianna e parceiros em 2026 [4].

| Item | Valor | Origem |
|---|---|---|
| Motor | V8 Chevrolet 6.8 da Audace, da Stock Car | publicado [1] |
| Classe | P1 nos resultados de 2025 e de agosto de 2026; [1] fala em P2 | publicado, divergente |
| "Capado" | sem barbatana e sem asa móvel nas fotos; motor mais manso que o V8 de 7 litros do G5 nacional [5] | leitura nossa: nenhuma fonte usa a palavra nem lista o que foi tirado |

**Ponto em dúvida:** a análise da 3ª etapa de 2025 [3] trata os dois Sigma como turbo. A lista de chassis da própria Sigma [1], de 2026, diz V8 no nº 121. O V8 pode ter entrado depois.
O outro V8 de Kraucher (G5-6, nº 21) é branco, verde e amarelo [1]: não é este.

## O que muda em relação ao nº 12
Fotos: 1ª etapa de 2025 em Tarumã [2] e o retrato do chassi [1].
- Asa preta de dois elementos presa em dois pescoços de metal, com placas laterais altas que descem até a rabeta
- Aletas largas no pé do bico, lâmina de carbono, venezianas em cima dos para-lamas dianteiros
- Rodas pretas de dez raios, azul mais vivo, número em quadro preto. Sem logotipo de marca
- Sem foto de trás, do cofre nem da cabine: a traseira é a do nº 12, e motor, escapes e cabine são estimados. Medidas da asa lidas a olho, erro de uns 5 cm

## Física e som
Publicado: só o motor. **Estimado:** 450 cv, 600 Nm, 6.800 rpm, 1.010 kg com piloto, carga, arrasto e marchas.
Alvo: o ritmo do nº 12, porque em Tarumã, em 16/08/2025, os dois andaram muito próximos, com 1:01,237 na melhor do 12 e 215 a 220 km/h de reta [3]. No teste de volta (`carros_novos_test`) o V8 faz 1:03,9 e o 12 faz 1:03,8, com 218 e 214 km/h. Em prova de 8 carros: 1:01,87 e 1:01,58. Em Guaporé, com o robô: 1:10,2 e 1:11,1.
Carga aerodinâmica 37% na frente: com 41%, a do 12, ele rodava ao aliviar na curva 1.
Som: V8 de virabrequim em cruz, tirado da simulação de gases que o jogo já tem. Sem gravação.

## Como refazer
`python tools/blender/sigma_v8_pintura.py`, depois `python tools/blender/sigma_v8.py` (bpy, shapely). Som: `native/tests/gera_v8.cpp`.

## Fontes
1. dailysportscar.com, 28/08/2026
2. curvados.com.br, maio de 2025 (Haag e Zarpelão Jr.)
3. nivelandoaengenharia.com.br, 30/08/2025, e curvados.com.br, 17/08/2025
4. curvados.com.br, agosto de 2026, etapa do Velopark; expansao.co, etapa de Guaporé
5. nivelandoaengenharia.com.br/?p=5199
