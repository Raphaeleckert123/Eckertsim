# Motor de som: diagnóstico e plano

Escrito em 25/12/2026, a pedido do usuário, depois de o som do MC40 piorar com ajustes locais.

## O que está errado hoje

1. **Faltam medidas.** O K20 tem 3 giros medidos com carga e 3 sem (5.700, 6.750 e 7.700 rpm) e a marcha lenta (1.730). Entre 1.730 e 5.700 rpm não há medida: ali é estimativa. O V6 tem 5 giros por condição, de 5.900 a 11.400.
2. **Três motores de som empilhados** em `native/src/som/sound.h`: explosão sintetizada, tabelas das onboards e simulação dos gases. Cada um tem curva própria, e a costura entre eles aparece ao subir o giro.
3. **O controle de volume final corrige sozinho** e esconde a diferença entre giro baixo e corte.
4. **Os testes olham giro parado.** Nenhum mede a subida inteira, que foi onde a 0.4 quebrou.

## O que a pesquisa mostrou

| Método | Situação |
|---|---|
| Gravação do carro cortada em grãos ou laços, com e sem carga | Comum em jogos. Exige gravação própria ou autorizada |
| Ordens do motor + faixas de ruído, com ganhos medidos por giro e carga | Em teste de escuta com 12 pessoas empatou com a gravação para leigos (61 a 61) e chegou perto para especialistas (71 a 76). Só ordens, sem ruído: 35 |
| Pulso de explosão + ressonância do escape | 5,7% melhor que ordens + ruído na medida dos autores, mas só testado com som sintético |

Fontes: [EONE](https://arxiv.org/html/2606.21521v1), [ordens medidas de gravação](https://arxiv.org/html/2603.07584v2), [pulso e ressonância](https://arxiv.org/html/2603.09391), [grãos e laços](https://www.boomlibrary.com/blog/the-car-engine-sound-primer-mike-caviezel/).
Os artigos têm licença não comercial: entram as ideias, não o código nem os dados deles.

## Projeto novo

Um motor só para todos os carros, em módulos separados:

- **Fonte:** ordens de 0,5 em 0,5 e faixas de ruído que pulsam com as explosões. Ganhos em tabela contínua de giro x carga, sem troca de método no meio.
- **Eventos:** corte, troca, redução, estouro, partida, turbo.
- **Escuta:** capacete, santantônio, atrás, beira da pista. A posição muda o caminho do som, nunca o motor.
- **Ambiente:** muro, arquibancada, vento, público.
- **Volume:** ganho fixo com limitador só no pico, para a subida de giro aparecer.

## Etapas

1. Medir a varredura inteira das onboards (subidas, trocas e reduções), com o giro seguido ao longo do tempo.
2. Montar as tabelas de giro x carga do K20; marcar o que não tiver medida.
3. Escrever a fonte nova ao lado da atual e comparar às cegas: antiga, nova.
4. Passar escuta, eventos e volume; depois apagar os três motores antigos.
5. Repetir com o V6 da Indy.

Critério para trocar: subida contínua de volume e brilho de 2.000 rpm ao corte, sem degrau; erro contra as gravações menor que o atual em todos os giros medidos; e o ouvido do usuário.

## Andamento

- **Etapas 1 e 2 (K20): feitas.** `tools/som/mede_onboard.js` segue o giro e mede notas e ruído; `data/som` guarda os números; `tools/som/make_motor.py` gera as tabelas. Três voltas a bordo e a oficina: marcha lenta em 1.700 a 1.800 rpm e 5.080 a 8.180 rpm, com e sem carga.
- **Etapa 3: fonte escrita** (`native/src/som/fonte_motor.h`), só no MC40 do jogador e a bordo. Liga com `--som-novo`; sem isso vale o som atual.
- **Escolha do usuário (25/12/2026):** ouvindo sem saber qual era qual, preferiu o som atual por dentro, com muito menos chiado. A fonte nova fica desligada: ganhou nas medidas e perdeu no ouvido.
- **Por fora:** o nivelador de volume quase não age mais; o carro cresce ao chegar e some ao ir embora (`native/tests/passagem_test.cpp`).
- **Continua sem gravação:** 1.800 a 5.080 rpm. As ordens e a ressonância são estimadas pelas pontas.
- **Volume por giro é estimado:** o celular nivela sozinho o que grava.
- **A verificar:** a busca do giro parava em 8.180 rpm e várias leituras encostaram ali. A troca real pode ser mais alta que os 7.900 rpm do jogo.
- Teste: `native/tests/confere_motor.cpp`.

## Gravação que resolveria o que falta

Um celular ou gravador, com autorização da equipe, carro parado e aquecido:

- 30 s em marcha lenta;
- giro firme por 5 s a cada 1.000 rpm, até onde a equipe permitir;
- três subidas lentas e três toques;
- repetir com o gravador no cockpit e a 2 m do escape, sem ganho automático.

Parado não há carga. O som com carga continua vindo das onboards, ou de dinamômetro se a equipe usar um.

**Dentro do MC40 contra a onboard do MC50.** O jogo tinha de 10 a 17 dB a menos de ruido entre 85 e 1.900 Hz ("puro demais"). `tools/som/compara_dentro.py` mede a diferenca e `tools/som/ajusta_cama.py` acha os ganhos (`cama`, em `sound.h`). Acima de 2,5 kHz o ruido fica abaixo da onboard de proposito: o usuario pediu pouco chiado. `--eco-antigo` toca o som da 0.4.1.

**Mesa de som.** `native/src/som/mesa.h` lista os 19 niveis. Em 100% a saida e identica bit a bit a de antes (`native/tests/mesa_test.cpp`). Um conjunto por carro; os setups ficam em `config/setups/<carro>/<som ou acerto>/`. O que o nivel do motor tira volta so para o nivelador (`falta_`), para ele nao subir o resto.

**Raspadas.** `native/src/carro/assoalho.h` calcula o vao do fundo do carro so para o som; a fisica nao muda. Altura parada estimada: 4,3 cm no MC40 e 4,5 cm no IR-18.

**Escape na camera externa (MC40).** `jato()` em `sound.h`: ruido do gas que pulsa com as explosoes, abaixo de 3 kHz para nao virar chiado. Niveis estimados.

## Onda própria por carro (01/01/2027, ramo `sons/motores`)

Antes, quase todos partiam da onda do K20. Agora 13 motores têm a sua: a ficha do motor (`fichas_gases.h`) passa pela simulação de gases e vira ordens em 12 giros, com e sem o pé (`native/tests/gera_ondas.cpp` -> `motores/ondas/<carro>.h`). Vale a bordo, de fora e na marcha lenta. MC40, GT40 P2, MR18, IR-18 e Vettore Hayabusa não mudam.

**Nenhuma onboard nova foi medida:** o YouTube não abre no ambiente do Duet. Só a cilindrada, o diâmetro e o curso vêm do motor; coletor, escape, admissão, nível da caixa e equilíbrio entre faixas são estimados (E). MRX P3 e Aldee miram medidas antigas anotadas nos arquivos deles.

| Carro | Etiqueta | O que o separa |
|---|---|---|
| Sigma | `SOM_SIGMA` | 1.9 turbo escuro, sopro grande, espirro longo |
| MRX | `SOM_MRX_TURBO` (nova) | 1.8 turbo, coletor desigual, espirro curto |
| MRX P3 | `SOM_MRX` | Duratec com admissão aberta, caixa cantando |
| AJR | `SOM_AJR` | V8 com um escape curto por bancada |
| Sigma V8 | `SOM_SIGMA_V8` | V8 de canos longos que se juntam, grave |
| Vettore | `SOM_VETTORE` | Duratec manso, cabine fechada |
| Aldee 118 | `SOM_ALDEE` | K20 aspirado, 4 em 1, sem turbina |
| Aldee Spyder | `SOM_SPYDER` | AP 2.0 com Weber, queima irregular |
| Minelli M3 | `SOM_MINELLI` | AP 1.6, 4 em 2 em 1 aberto |
| Techspeed | `SOM_TECHSPEED` (nova) | AP 1.6, 4 em 1 longo |
| Turismo 1.4 | `SOM_T14` (nova) | 1.4 8V anasalado, abafador |
| MBR2000 | `SOM_MBR` (nova) | 2.0 de curso longo, redondo |
| TNBR | `SOM_TNBR` (nova) | 2.0 16V aberto, Sadev cantando |
| MCR | `SOM_MCR` (nova) | VW AP 1.8 8V turbo, rouco e cheio, cockpit aberto |
| DTR-01 | `SOM_DTR01` (nova) | Honda K20 turbo, dois canos curtos, cabine fechada |
| Palio Fire 1.0 | `SOM_PALIO` (nova) | 1.0 8V de rua, catalisador e dois abafadores, caixa quase muda |

**Medido no jogo** (sintetizador, a bordo, pé embaixo, 88% do giro máximo; dB de cada faixa em relação ao total). Nenhuma coluna é de onboard.

| Carro | rpm | 80-400 Hz | 400-1k | 1-2k | 2-4k | 4-8k | 8-14k | Centro (Hz) |
|---|---|---|---|---|---|---|---|---|
| Sigma | 6952 | -3 | -4 | -15 | -28 | -35 | -48 | 381 |
| MRX | 6688 | -6 | -3 | -7 | -16 | -30 | -41 | 739 |
| MRX P3 | 6864 | -10 | -8 | -4 | -5 | -17 | -33 | 1679 |
| AJR | 6072 | -3 | -6 | -8 | -17 | -28 | -39 | 562 |
| Sigma V8 | 5984 | -0 | -12 | -21 | -29 | -39 | -51 | 256 |
| Vettore | 6160 | -1 | -7 | -17 | -32 | -44 | -55 | 306 |
| Aldee 118 | 7216 | -6 | -3 | -7 | -13 | -24 | -37 | 750 |
| Aldee Spyder | 6160 | -0 | -14 | -17 | -28 | -41 | -50 | 246 |
| Minelli M3 | 6160 | -2 | -6 | -9 | -20 | -37 | -47 | 458 |
| Techspeed | 6160 | -1 | -12 | -8 | -24 | -39 | -48 | 390 |
| Turismo 1.4 | 5896 | -7 | -2 | -8 | -20 | -35 | -45 | 745 |
| MBR2000 | 6072 | -0 | -17 | -26 | -40 | -50 | -61 | 214 |
| TNBR | 6424 | -2 | -10 | -7 | -9 | -24 | -37 | 823 |
| Palio Fire 1.0 | 5456 | -4 | -2 | -18 | -27 | -37 | -47 | 519 |
| MC40 (referência) | 6952 | -1 | -7 | -21 | -32 | -39 | -49 | 295 |

**Falta:** o ouvido do Raphael, gravar dentro do jogo e conferir contra onboard. O acerto de faixas é o `eq` em `fichas_gases.h`; depois de mudar, rode `gera_ondas`. Para ouvir sem o jogo: `native/tests/som_mostra.cpp`. O MC40, o GT40 P2, o MR18 e o Hayabusa saíram idênticos ao ramo de base.
