# Carro do Tripo para o jogo

O Tripo faz a forma; `tools/tripo/` limpa, mede e aprova. Nada entra no jogo sem o `confere.py` dizer APROVADO.

```
python tools/tripo/limpa.py carro.glb tools/tripo/carros/aldee118.json --partes    # lista as partes e desenha build/shots/tripo_partes.png
python tools/tripo/limpa.py carro.glb tools/tripo/carros/aldee118.json             # grava game/carros/aldee118/aldee118.glb
python tools/tripo/confere.py game/carros/aldee118/aldee118.glb tools/tripo/carros/aldee118.json
python tools/tripo/teste.py                                                        # prova os dois num carro de mentira, sem gastar credito
```

Precisa de `bpy`, `numpy`, `scipy`, `trimesh`, `embreex` e `pillow`.

## O que escolher no Tripo

Tirado da documentação deles em 27/12/2026; os nomes na tela podem mudar.

| Onde | Escolha | Por quê |
|---|---|---|
| Entrada | Multi-view, de 2 a 4 fotos: frente, esquerda, traseira e direita | mais vistas, menos invenção na traseira |
| Modelo | HD Model (Best Quality, série H), geometria no nível mais alto | Smart Mesh para em 50 mil faces; a redução é nossa e mede o erro |
| Limite de faces, se a tela oferecer | 400 mil | o arquivo cabe em 30 MB, o máximo que o app do Claude recebe; o script reduz o resto |
| Quads, Retopo, Low poly | desligado | o motor só usa triângulo, e o Retopo joga a textura fora |
| Segmentation | antes da textura, modo Custom por parte: `car body, front left wheel, front right wheel, rear left wheel, rear right wheel, windows, steering wheel, rear wing` | vidro e volante só separam assim; as rodas o script corta sozinho |
| Textura | PBR, 4K | o jogo usa só a cor, e 4096 é o teto daqui |
| Exportar | GLB, com texturas | FBX só quando houver quads; nunca com compressão da malha |
| Texture Resolution, na tela de Export | 2K se o arquivo passar de 30 MB | é o único ajuste documentado que alivia o arquivo sem gerar nada de novo |
| Retopology, só se ainda passar de 30 MB | triângulos, 50 mil faces (o máximo) | custa 5 créditos no modo comum e **perde a textura**, que precisa ser gerada de novo e gasta mais créditos |

Pelo plano grátis só dá para exportar o modelo H2.5.

## Fotos

As vistas têm de ser do mesmo carro: o Tripo mistura detalhe que se contradiz. Confira antes, lado a lado: vidro traseiro, lanternas, suportes da asa, para-choque, aberturas do capô.
Imagem gerada serve para detalhe e acabamento. Proporção vem de foto real ou de medida publicada, nunca dela.

Para refazer as quatro vistas no Nano Banana, anexe as fotos boas e cole, trocando a vista:

```
Same exact race car as in the attached photos. Orthographic FRONT view, camera level with the middle of the car, no perspective, whole car in frame and centered. Plain light grey background, soft even studio light, no shadows on the body, no reflections, no text, no sponsor logos, no driver. Do not add, remove or redesign any part: keep the same openings, lights, wing supports, mirrors and wheels. Front wheels straight.
```

Vistas: `FRONT`, `LEFT SIDE`, `REAR`, `RIGHT SIDE`.

## O que o jogo exige

| Item | Alvo |
|---|---|
| Arquivo | GLB único, PNG ou JPEG dentro, sem Draco nem meshopt |
| Eixos | y para cima, bico em -z, esquerda em -x, metros; origem no chão, sob o centro de massa (`frente_peso` na ficha, igual a `front` em `car.h`) |
| Rodas | nós `wheel_FL`, `wheel_FR`, `wheel_RL`, `wheel_RR`, com a origem no centro; sem elas o jogo não abre o carro |
| Volante | nó `steering_rim`, girando no próprio z; a inclinação de 18° é do motor |
| Outros nós | `helmet`, `headpad` e `piloto` somem na câmera de dentro; `mirror_glass_L/R` viram espelho; `wheel_display` e `wheel_leds` são telas |
| Material | cor (com textura), metal, aspereza e verniz. **Mapa de normal, metal e aspereza é ignorado** |
| Nomes | `livery` ganha verniz; `paint` com textura é trocado pela pintura da Indy nos rivais; `glass` com transparência é vidro |
| Triângulos | cerca de 180 mil no carro (MRX 139 mil, MC40 179 mil, IR-18 1,8 milhão), até 15 mil por roda |
| Níveis de detalhe | o motor faz sozinho ao carregar; não precisa de arquivo extra |
| Batida | caixa fixa de 5,05 m, igual para todos (`race.h`). Num carro de 3,87 m os rivais encostam uns 60 cm antes |

O menu e a física são outro passo: `CARROS` e `PISTAS` em `menu.cpp`, `Sim::carrega` em `sim.cpp`, a ficha em `car.h` e `sala.h` para o online. O ramo `modelo/mrx` mostra as cinco mudanças.

## O que a limpeza faz, na ordem

1. Põe o carro de pé e no eixo, acha os pneus pelo arco que encosta no chão e acerta o tamanho pelo entre-eixos.
2. Solda pontos, apaga farelo solto, apaga o que nunca se vê de fora nem do banco e vira as faces trocadas.
3. Tapa furos de até `furo` mm de contorno. Os grandes ficam e aparecem na conferência.
4. Simetria (`simetria` em mm, 0 desliga): aproxima os dois lados onde já são parecidos. Tomada de ar e volante ficam como estão, e os números da pintura não espelham.
5. Corta as rodas, arredonda a banda e centra. `roda_modelo: "FL"` copia a melhor para as quatro.
6. Reduz os triângulos e grava em cada ponto a normal da malha cheia, porque o jogo não lê mapa de normal.
7. Troca mapas de metal e aspereza pela mediana e limita a textura a 4096.

A escala é uma só para os três eixos. O script **não estica** o carro para passar: se o bico saiu curto, a conferência reprova, e o certo é gerar de novo ou decidir a correção à mão.

## Ficha do carro

Copie `carros/aldee118.json`. As réguas (`regua`) são o que garante a proporção: cada uma mede o ponto extremo dentro de uma caixa em mm (`f` à frente do eixo dianteiro, `l` para o lado, `z` do chão) e compara com o valor real. Escreva sempre a `origem`.
`partes` dá papel a cada parte da imagem numerada: `tira`, `volante`, `roda_FL`... `vidro` é a lista das partes de vidro. `olho` é onde fica a cabeça do piloto.

### Aldee 118

Entre-eixos 2350, comprimento 3870, largura 1720 e altura 1130 mm são [publicados para o cupê de corrida](http://blogdocarelli.blogspot.com/2023/04/aldee-o-fora-de-serie-das-ruas-que-fez.html), não para o 118. A foto de perfil do Aldee 45, na mesma página, bate: pela escala do entre-eixos dá 3868 de comprimento e pneu de 537.
Bico, traseira e tampa foram medidos nessa foto, de outro carro com a mesma carroceria; o para-choque do 118 pode ser diferente.

Nas três imagens geradas do 118:
- a traseira colorida tem lanterna de fora a fora, como o [Aldee de rua](https://lexicarbrasil.com.br/464/); a da folha cinza tem duas separadas, vidro com persiana e para-choque aberto. **Use a colorida.**
- a folha cinza encurta o bico em cerca de 13 cm perto do Aldee 45. Largura, teto e pneu ficam a menos de 3% do real.
- as [fotos](https://www.velocidadenosangue.com/2025/04/18/super-turismo-rs-niko-e-bidu-kreuz-faturam-a-abertura-em-taruma/) [reais](https://www.overtake.gg/downloads/overboost-motorsport-udrive-118-aldee-gt.71179/) mostram tirantes das pontas da asa até a carroceria e faróis quadrados no para-choque, que faltam nas geradas. Não achei foto real da traseira do 118.

## Ainda não provado

- Nenhum arquivo do Tripo passou por aqui ainda: o teste usa um carro de mentira. Roda fundida no para-lama é o caso com mais chance de pedir ajuste.
- Os scripts não fazem interior, capacete nem espelho: a conferência só avisa.
- O modelo limpo não foi aberto no motor.
- A conferência é para carro gerado. Os feitos à mão (MRX, MC40) falham em itens como peça solta, porque usam parafusos e forros separados.
