# IR-18 / DW12, configuração 2026: medidas usadas no modelo

Todas as medidas do modelo saem deste arquivo e das tabelas em `tools/blender/ir18_corpo.py`.
Cada número tem uma origem. As origens são quatro:

| Marca | Origem | Confiança |
|---|---|---|
| **R** | Regulamento da INDYCAR (edição de 9/10/2026, capítulo 14) | limite oficial, exato |
| **M** | Manual do Dallara IR18 V3 da iRacing | oficial do simulador, arredondado |
| **F** | Medido em foto, com a câmera calculada por fotogrametria | cerca de 1 cm |
| **E** | Estimado, sem documento nem foto que confirme | conferir quando aparecer fonte |

Regra: medida estimada fica marcada como **E** até ser trocada. Nada entra como fato sem origem.

## Eixos

- `f`: mm à frente do eixo dianteiro. `l`: mm para a esquerda do piloto. `z`: mm acima do chão.
- No Blender: `(-l, f + 1628,7, z)` em metros. No Godot: `(x, z, -y)`.
- Referência oficial (regra 14.3.3): a "linha O" fica em `f ≈ +546`. O zero de altura da regra ("0z") fica
  cerca de 53 mm acima do chão na asa dianteira e de 68 a 72 mm na traseira (**F**).

## Medidas gerais

A coluna "Modelo" foi medida no próprio modelo 3D, não copiada da regra.

| Medida | Regra (pol.) | Regra (mm) | Modelo (mm) | Situação |
|---|---|---|---|---|
| Entre-eixos | 117,500 a 121,500 | 2984,5 a 3086,1 | 3050 | dentro |
| Largura das rampas do pneu, speedway | 77,505 a 77,605 | 1968,6 a 1971,2 | 1970 | dentro |
| Largura das rampas do pneu, misto e oval curto | 78,040 a 78,140 | 1982,2 a 1984,8 | 1983,4 | dentro |
| Largura do assoalho | 78,500 a 79,000 | 1993,9 a 2006,6 | 2001,4 | dentro |
| Saída do assoalho, largura | 39,750 a 40,285 | 1009,7 a 1023,2 | 1018 | dentro |
| Rodas | 15 × 10 / 15 × 14 | 381 × 254 / 381 × 355,6 | igual | dentro |
| Comprimento | não tem | 5000 (manual) | 5080 a 5090 | 1,7% maior |
| Largura total, nos pneus da frente | não tem | 2011 (manual) | 2032 | 1% maior |
| Diâmetro dos pneus | não achei | | 650 / 706 | medido em foto |

Bitola: a regra manda de 75,750 a 76,750 pol. na frente e de 75,910 a 76,910 atrás (ovais), medida "na linha do eixo",
mas não diz entre quais pontos. No modelo, de fora a fora dos pneus, a traseira dá 1938 mm (dentro da faixa se a medida
for essa) e a dianteira dá 2032 mm (fora). A dianteira segue a foto. **Dúvida em aberto.**

O comprimento e a largura maiores que os do manual podem ser arredondamento dele ou erro de escala da foto, de 1 a 2%.
**Também em aberto.**

## Asas

| Medida | Regra (pol.) | Regra (mm) | Modelo (mm) | Situação |
|---|---|---|---|---|
| Traseira speedway, por fora | 52,200 a 52,300 | 1325,9 a 1328,4 | 1327,4 | dentro |
| Traseira speedway, corda | não tem | | 148 | medida em foto |
| Traseira misto, por fora | 44,650 a 44,800 | 1134,1 a 1137,9 | 1135,4 | dentro |
| Traseira misto, por dentro | 43,150 a 43,400 | 1096,0 a 1102,4 | 1098 | dentro |
| Traseira misto, espessura da placa | 0,690 a 0,730 | 17,5 a 18,5 | 18,4 | dentro |
| Traseira misto, bordo de fuga do plano até a linha O | 161,960 a 162,060 | 4113,8 a 4116,3 | 4115 | dentro |
| Dianteira misto, por fora | 76,400 a 76,600 | 1940,6 a 1945,6 | 1942 na frente, 1980 atrás | placa abre para trás |
| Dianteira misto, por dentro | 62,450 a 62,650 | 1586,2 a 1591,3 | 1644 | **27 mm por lado fora** |
| Dianteira speedway, por fora | 69,830 a 70,090 | 1773,7 a 1780,3 | 1777 | usada para calibrar a foto |

A distância por dentro da asa dianteira do misto não fecha com a foto (as pontas dos flaps aparecem em 824 mm). A regra não
diz em que altura medir, então o modelo segue a foto. **Dúvida em aberto.**

## Peças por versão em 2026

| Peça | Speedway | Oval curto | Misto |
|---|---|---|---|
| Asa dianteira | plano único, placa curva | plano + flap de baixo | plano + dois flaps |
| Asa traseira | plano único fino, sem placa | plano + flap | plano + dois flaps, placa grande |
| Aba na rampa do pneu (IR2202A075/76) | obrigatória | não | não |
| Filetes de estabilidade | altos, 12,4 mm ou mais | 9,5 mm ou mais | 9,5 mm ou mais |
| Tampa do buraco do assoalho | sim | não | não |
| Aletas na tampa dos amortecedores | não | não | opcional |
| Freios | prato de proteção | dutos | dutos |

## O que mudou de 2018 a 2026

- **2016:** flaps de segurança na traseira, para o carro não decolar de ré.
- **2018:** kit universal UAK18. Saem a tomada de ar no alto e as proteções atrás das rodas; a pressão passa a vir do
  assoalho. Atrás de outro carro a dianteira perdia pressão demais, e os pilotos reclamaram nos superovais.
- **2019 e 2020:** defletor frontal em Indianápolis. O aeroscreen entra em 2020 (26 kg no alto) e o carro sai de frente.
- **2021:** em Indianápolis, metade da frente do buraco do assoalho é fechada, com Gurney de 1 polegada, defletores e
  aletas opcionais.
- **2023:** filetes de estabilidade obrigatórios, suporte novo da asa traseira e atenuador novo com luz de chuva.
- **2024:** aeroscreen mais leve com aro de titânio impresso, placas traseiras novas, sistema híbrido (48 kg), asa
  traseira liberada até 9°.
- **2025:** volante Cosworth Mk3.
- **2026:** aba na rampa do pneu traseiro obrigatória em Indianápolis, freios PFC novos nos superovais, volta de Phoenix.

## Volante (Cosworth CCW Mk3)

Medidas em `tools/blender/ccw3_data.py`, lidas na folha 29D-641350-P (284 × 185 mm, erro de leitura de 0,3 mm).
A versão da IndyCar tem 300 mm de largura e aro de carbono nu. As cores dos botões vêm das fotos da Cosworth.

## Como conferir

A silhueta do modelo é projetada sobre três fotos de estúdio com a mesma câmera. O número é a quantidade de pontos do
modelo que passam para fora do carro da foto:

| Vista | Modelo antigo | Modelo novo |
|---|---|---|
| Lado | 15.076 | 1.333 |
| Frente | 12.061 | 2.227 |
| Três quartos | 27.980 | 5.449 |

Esse teste acusa peça grande demais. Ele não acusa peça faltando, porque a sombra no chão entra na máscara da foto; isso
foi conferido no olho, pela linha do contorno.

Três medidas entraram como dado para calcular as câmeras e por isso não servem de prova: entre-eixos 3050, meia largura
da rampa 984,6 e meia largura da placa dianteira 888,5.

As seções medidas passam por um alisamento que tira o ruído da leitura. O desvio médio é de 1,1 a 2,6 mm e o maior, 6,1 mm.

## Fontes

- [Regulamento INDYCAR, 9/10/2026](https://epaddock.indycar.com/docs/default-source/rules-regulations-and-policies/indycar-rulebook.pdf)
- [Capítulo 14 de 2017](https://cms.indycar.com/~/media/Files/2017/IndyCar/Rulebook2017/2017_Rulebook_Chp14.pdf?la=en)
- [Manual do Dallara IR18 V3, iRacing](https://s100.iracing.com/wp-content/uploads/2026/01/Dallara-IR18-V3.pdf)
- [Estudo CFD da ARC sobre andar no vácuo](https://www.arcindy.com/sites/www.autoresearchcenter.com/files/IndyCar_MBghac.pdf)
- [Mudanças técnicas de 2026, Racer](https://racer.com/2026/02/23/indycar-unveils-regulatory-technical-updates-ahead-of-2026-season)
- [Pacote de 2023, The Race](https://www.the-race.com/indycar/all-you-need-to-know-about-indycars-big-2023-upgrade-package/)
- [Aeroscreen de 2024, INDYCAR](https://www.indycar.com/News/2024/04/04-16-New-Aeroscreen)
- [Folha do volante Cosworth CCW Mk3](https://www.cosworth.com/media/plqfyrjk/29d-641350-p-7e-cosworth-carbon-wheel_mk3-ccw-mk3.pdf)
- [Volante da IndyCar, Cosworth](https://www.cosworth.com/news/cosworth-unveils-new-high-tech-steering-wheel-for-indycar-2025/)
- Fotos de estúdio da INDYCAR e desenhos ortográficos serviram só para medir; nenhuma imagem entrou no jogo.
