# MC Tubarão IX: carro novo, do zero (31/12/2026)
Decidido pelo Raphael: não usar o MRX do jogo. Base: fotos da internet. As fotos ficam fora do repositório, só para medir.

## Fatos (Blog do Passatão)
- Apresentado em abril de 2012. Dois santoantônios e barbatana longa até o aerofólio. Ford Duratec 2.0 16v turbo; ficha de 2016: cerca de 450 cv, carroceria própria em fibra de carbono e de vidro. Tarumã em 59 s, máxima de cerca de 240 km/h.
- Venceu as 12 Horas de Tarumã de 2018, com o nº 5 (Tiel Andrade, Júlio Martini, Matheus Stumpf), 591 voltas.
- O V8 é o **Tubarão X**: 7.0 LS7 de Corvette, 620 cv, shakedown em 14/11/2014 no Velopark (56 s, contra 54 s do IX), venceu os 800 km de Pinhais em 2015. Confirmado pelo Raphael em 31/12/2026 como a versão V8 a fazer.

## Nuvem de pontos: teste
- Fotos: 17 do nº 5 preto e vermelho (2017 e 2018), 9 do nº 78 azul e branco (2016), 6 do X V8 (2014 e 2015).
- Sem limitar a lente, a conta encaixa 14 fotos com distância focal impossível: forma errada. Com 5000 px fixos nas teleobjetivas e 1250 a 1500 nas fotos de perto, encaixa as 17, erro médio 0,97 ponto de imagem, 589 pontos.
- O lado de cima bate em quase todas. Três frontais (225, 228 e 239) caíram atrás do carro: erradas. 235 e 271 a conferir.
- Resultado: serve de esqueleto (adesivos, placas, faróis), não de superfície. Pintura preta e brilhante não gera ponto.

## Medidas (31/12/2026), `tools/carros/marcas_tubarao9.py`
19 pontos marcados à mão em 7 fotos do nº 5, resolvidos com a simetria do carro. Erro mediano de 3 a 5 pixels por foto, perto de 1 cm. Escala: entre-eixos do MRX, 2,76 m, por ordem do Raphael (E; no MRX ele tem 35 a 60 mm de incerteza). O círculo das rodas projetado cai em cima dos pneus nas fotos.
- Raio do pneu 0,258 m. Face da roda dianteira a 0,81 m do meio, traseira 0,80 m.
- Santoantônio 1,08 m de altura, 0,17 m para a esquerda, z 1,58. Barbatana z 1,88 a 3,56, topo 0,97 a 0,98 m.
- Asa: z 3,36 a 3,70, altura 0,70 a 0,86 m, meia largura 0,785 m. Farol: 0,66 m do meio, altura 0,30 m, z -0,51.
- Mais fracos: faróis e placa do nariz (até 20 px na foto 233), soleira dianteira.
Câmeras e pontos em `data/tubarao9/cameras.json`.

## Próximo
Carroceria do zero por cima destas câmeras, conferindo o contorno foto a foto. Depois rodas, cockpit e o Tubarão X V8. Fraco em foto: cockpit por dentro e traseira de perto (só a 235).

## Refeito no Blender (01/01/2027), `tools/blender/tubarao9/`
Pedido do Raphael: refazer no Blender. Substitui a forma de `tools/carros/*_tubarao9.py`. Ainda em cinza, sem pintura, fora do menu.
- `ix.py <saida.blend>`: malha de controle de poucos pontos sobre as medidas acima, com Mirror, Subdivision, Solidify, Boolean e Bevel. Casca fechada, 240 mil triângulos no total. `vista.py` fotografa, `cam.py` resolve a câmera de três fotos, `cmp.py` põe foto e modelo lado a lado, `exporta.py` gera o GLB. Os caminhos `/home/user` são da máquina de trabalho: trocar.
- **Lado do volante:** nos scripts antigos x é a esquerda do piloto; no jogo, x é a direita (`wheel_FL` fica em x negativo). Sem espelhar, o volante ia para a direita do carro. O GLB novo sai certo: piloto em x negativo, bico em z negativo.
- Fotos (só links): minamotographics.blogspot.com, 03/2017 (IMG_0267, IMG_0256) e 12/2018 (IMG_3662). Erro das câmeras: 0 a 6 pixels, uns 3 cm no pior caso. O Blog do Passatão estava fora do ar.
- Um santoantônio só, como nas fotos de 2017; as de 2018 mostram outro arranjo. **Estimados:** cabine por dentro, traseira, difusor, suportes da asa, desenho das rodas, grelhas.
- Tubarão X: fotos boas em nivelandoaengenharia.com.br/?p=5329 (MC Tubarão X V8: lado, frente, 3/4, chassi).

### Detalhe e materiais (01/01/2027, 14h)
Resposta do Raphael ao cinza: falta detalhe, principalmente materiais e laterais. Ainda sem pintura.
- **Visto em foto:** saída de ar atrás da roda da frente, tomada antes da roda de trás, boca no alto da lateral com a barra de metal, fileira de rebites na tampa do motor, topo escuro dos para-lamas da frente, bocas dos para-lamas de trás, caixa escura ao lado do piloto, rodas escuras.
- **Estimado:** lugar das linhas de painel e dos fixadores, telas, desenho das persianas, soleira, apoios da asa, a boca da lateral esquerda (só a direita aparece).
- A foto de 2018 mostra uma estrutura escura inclinada na frente do piloto e uma aleta no santoantônio; as duas de 2017 não têm. O modelo segue 2017.
- Materiais com os nomes do jogo (`livery`, `carbon`, `metal`, `rubber`, `rim`, `mesh`, `farol_capa`, `lampada`, `lanterna`, `suit_az`, `visor`...). `farol_refletor` e `espelho` conferir no motor. 369 mil triângulos, com telas de arame: reduzir antes de entrar no jogo. 104 arestas do corte a limpar.

### Pintura (01/01/2027)
`pinta.py`: aprovada a forma pelo Raphael. Preto na frente, vermelho atrás, listras inclinadas lidas na foto de lado de 12/2018, filete branco na base da lateral, lábios e borda da lâmina vermelhos. Sem número (o jogo sobrepõe) e sem logotipos. O lado esquerdo repete o direito (estimado). Cores por material, sem textura: `preto_b`, `vermelho`, `branco`, como no GT40 P2.

### No jogo (01/01/2027, 14h50)
Id `tubarao9`, ficha 103. Arquivos: `game/carros/tubarao9/tubarao9.glb` (montado por `tools/blender/tubarao9/jogo.py`, 377 mil triângulos, o GT40 P2 tem 421 mil), foto do menu, ficha, som, cockpit, rede, grade, campeonato, placa, silhueta.
- `carros_novos_test` em Tarumã: 61,12 s, 230 km/h, sem raspada e sem rodar (GT40 P2 62,20, MR18 62,66 no mesmo teste). O carro real: 59 s, perto de 240 km/h.
- **Visto rodando (15h40):** jogo inteiro compilado com mingw e aberto pelo Wine, em Tarumã. Direção certa, volante à esquerda, rodas no chão, espelhos, painel, faróis, lanternas e freio acesos.
- Braços animados e volante são os do GT40 P2, levados para a posição deste piloto.
- Os amortecedores do jogo furavam o capô. Agora o GLB pode trazer um nó vazio `susp_topo` (y = altura do amortecedor acima do cubo); sem o nó, vale a medida de antes (`jogo.cpp`).
- 392 mil triângulos (GT40 P2: 421 mil). O jogo já gera versões leves para os rivais (141, 94, 75 e 11 mil).
- **Não feito:** treinar os pilotos de IA (`tools/escola.py`); ouvir o som; fps em placa de vídeo real.
- Estimados: peso (760 kg com piloto), torque, relações, carga, arrasto, inércias e todo o som. P2 no campeonato é proposta.
