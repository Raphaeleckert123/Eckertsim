# Passagem dos carros gerados no Tripo (30/12/2026)

Trabalho parado aqui a pedido do dono e passado ao Claude Code. Esta pasta guarda modelos brutos: nada dela entra no jogo (`tools/pacote.py` não leva `projetos/`).

| Pasta | Arquivo | Situação |
|---|---|---|
| `mr18` | `mr18-tripo.glb` | bruto; já montado no ramo `carros/mr18` |
| `ajr-gaucho` | `ajr-tripo.glb` | só gerado, montagem não começada |
| `gt40-p2` | `gt40-p2-tripo.glb` | só gerado, montagem não começada |
| `techspeed` | `techspeed-tripo.glb` | só gerado; forma vista e aceita, montagem não começada |
| `polo` | `polo-tripo.glb` | só gerado (31/12), limpeza não começada |
| `ka` | `ka-tripo.glb` | só gerado (31/12), limpeza não começada |
| `corsa` | `corsa-tripo.glb` | só gerado (31/12), limpeza não começada |
| `celta` | `celta-tripo.glb` | só gerado (31/12), limpeza não começada |
| `etios` | `etios-tripo.glb` | só gerado (31/12), limpeza não começada |
| `onix-sedan` | `onix-sedan-tripo.glb` | só gerado (31/12), limpeza não começada |
| `onix-hatch` | `onix-hatch-tripo.glb` | só gerado (31/12), limpeza não começada |

MR18, AJR, GT40 e Techspeed: Tripo HD v3.5, sem textura, cerca de 990 mil triângulos, uma geração cada, comprimidos com `EXT_meshopt_compression` (abre com `tools/tripo/descomprime.mjs`). MR18, AJR e GT40 têm a frente em +X e Y para cima. Eixos do Techspeed não anotados. Crédito do Tripo só é gasto com o ok do dono, a cada geração.

O dono quer usar os materiais do jogo e refazer pintura e números, sem logotipos.

## COMECE AQUI: Turismo 1.4 pintada, trabalho parado em 31/12/2026 às 11:51

O dono passou os sete carros para uma sessão nova do Claude Code. O que está nesta seção vale por cima da seção "sete carros limpos" abaixo. Nada foi juntado ao main nem etiquetado. Imagem do estado atual: `turismo14-pintura.png`.

**Pedidos dele, com as palavras dele:** "Precisa ser da 1.4"; "1 modelo de cada"; "Usa de rua depois conversamos se for o caso"; "Não esqueça do rollcage"; "Interior de carro de corrida do tipo padrão pra todos"; "São os de 2 portas" (Corsa e Celta); "Continua, 2002" (Corsa); "Os carros precisam ser colados por ajuste de suspensão no chão igual real"; "Acerta os detalhes"; "Números no para brisa é comum"; "Faltou modelar faróis e luzes do carro"; "Pintar" (resposta a: pintar os sete com as cores de carros reais da 1.4). Pintura sem logotipo nem patrocinador. Créditos do Tripo só com o ok dele. Ele ainda NÃO viu esta pintura.

| Carro | Copia o carro real | Estado | Conferência automática |
|---|---|---|---|
| polo | nº 117, verde-limão | pintado | passou nesta versão |
| ka | nº 01, branco, azul e vermelho | pintado; faixas laterais ESTIMADAS pela foto de 3/4 | passou nesta versão |
| etios | nº 02, laranja e verde | pintado | passou nesta versão |
| onix-hatch | nº 55, branco com faixas | pintado | passou nesta versão |
| onix-sedan | nº 12, branco, vermelho e preto | pintado; traseira preta ESTIMADA | NÃO rodou (interrompida) |
| celta-2p | nº 29, prata azulado e laranja | pintado; faixa lateral inventada no lugar do patrocínio | NÃO rodou |
| corsa-2p | nº 125, branco com para-choque preto | pintado | NÃO rodou |

**Consertos já feitos, a olhar de perto:** borda de baixo do Ka e dos dois Onix trocada por peça nova reta (`labio` em `acaba.py`); manchas pretas do para-choque do Celta pintadas; número do Corsa saiu do friso da porta e foi para o vidro lateral traseiro (em todos); calombo sob o vidro traseiro do Corsa alisado, ainda com uma marca leve; refletores dos faróis menos espelhados.

**Falta:**
1. Rodar `checa.py` no Onix sedã, Celta e Corsa, e de preferência o `confere.py` com embreex nos sete.
2. Conferir de perto o farol do Onix hatch e a ponta do spoiler do Corsa, apontados como defeito e não revistos.
3. Número lateral: a placa no vidro tem 27,5 cm, mas os algarismos têm uns 15 cm ou menos. O regulamento pede 22 cm. Falta também a letra da classe (P, E ou M).
4. Corsa com frente e traseira do Chevrolet 2002: a foto do nº 125 abaixo mostra a frente Chevrolet, mas pode ser de outro ano.
5. Entrada no jogo (física, som, menu), não pedida ainda. Os arquivos nunca foram abertos no jogo.
6. Luzes acesas: depende de `LuzCarro` em `menu.h`.

**Regra do número:** regulamento desportivo 2026 da CBA, art. 7: para-brisa com pelo menos 30 cm, branco; laterais traseiras com pelo menos 22 cm, fora da porta. https://cba.org.br/upload/downloads//855/turismo-1-4-regulamento-desportivo-2026-.pdf

**Fotos (só links, nenhuma no repositório):**
- Onix 55, Onix sedã 12 e Etios 02, de lado: https://www.turismo14br.com.br/pilotos
- Polo 117: https://www.turismo14br.com.br/portfolio-collections/temporada-2025/o-melhor-de-2025
- Celta 29 e Corsa 125: https://racingonline.com.br/wp-content/uploads/2021/09/leal-2.jpg
- Ka 01: https://racingonline.com.br/wp-content/uploads/2021/09/leal-4.jpg

**Pintura:** `pinta.py` desenha cada carro em metros e grava `num/<carro>/pintura.png` (4096 x 3136: lados, teto, frente e traseira), material `livery`. Trocar essa imagem troca a pintura; `numero_parabrisa.png`, `numero_lado.png` e `faixa_parabrisa.png` trocam os números e a faixa. O número grande na porta do Onix 55 e do Celta 29 fica dentro da pintura.

**Como rodar** (Python com bpy, numpy, scipy e Pillow, dentro de `turismo14-scripts/`):
1. Copiar `corpo/*.npz` para essa pasta e compilar `ras.c` como `ras.so` (`gcc -O3 -shared -fPIC ras.c -o ras.so`).
2. Trocar o caminho `FERR` no começo de `turismo14.py` para `tools/tripo` do ramo `carros/mr18`. As fontes do `pinta.py` são Inter ExtraBold; acertar o caminho.
3. `python turismo14.py <carro> <saida.glb> <carro>.blend` monta um carro; `bash tudo.sh "polo ka" 34,lado` monta e fotografa; `python checa.py <carro>` confere (lê `<carro>.json`, que é a ficha `<carro>-limpo.json`).

## MR18 (Metalmoro, nº 4, Audi 20V turbo)

- **Ramo `carros/mr18` (e1f235d):** carroceria, vidros, cabine, piloto, luzes, ficha, som, menu e oponentes. Contém também `carros/sigma-v8` e a versão antiga do Minelli M3, recusada pelo dono e substituída pelo que estiver em `carros/minelli-m3`.
- **Testado:** `carros_novos_test` em Tarumã deu 65,08 s (Sigma 63,81 s). Compilou e andou em Tarumã no Wine. Os últimos ajustes (posição do piloto, braço do limpador, número) não foram vistos no jogo.
- **Falta:** borda interna dos vidros laterais, restos no para-lama traseiro, ouvir o som, provar no PC.
- **Publicado:** chassi tubular 4130, push-rod nos dois eixos, rodas de 18 polegadas, Hewland FTR-200, Audi 20V turbo nos carros 4 e 91; o nº 110 (K20 turbo) fez 59,542 em Tarumã em 2016.
- **Estimado:** 940 kg com piloto, 265 kW, 385 Nm, entre-eixos 2.554 mm, aerodinâmica, aderência e som (gerador do Sigma). Detalhes em `docs/carros_tripo.md` do ramo.
- **Fotos:** https://nivelandoaengenharia.com.br/en/blog/2025/03/13/metalmoro-mr18-2/ (Metalmoro_MR18_05, 06 e 07).

## AJR, versão Gaúcho de Endurance

- **Forma:** a mais limpa das três, com asa e suspensão dianteira. Há restos de chapa embaixo das rodas.
- **Referência:** carro cinza de 2017, sem asa móvel e com um flap por lado na frente, como pede o regulamento gaúcho.
- **Regra P1 2025, lida na tabela:** turbo até 2.4, 880 kg sem restritor; V8 GM (JL Spec 1), 1.000 kg e 44 mm; Audace, 1.000 kg e 41 mm; Ford 5.0 a 5.2 32v, 1.000 kg e 45 mm. Tempos-alvo: Tarumã 1:00,00, Guaporé 1:06,00, Velopark 0:53,00. Asa de um elemento e um flap, sem parte móvel.
- **Não definido:** qual motor usar. Potência citada na Wikipedia, sem o restritor gaúcho: V8 593 hp, K20 turbo 585 hp.
- **Falta:** montagem inteira, ficha e som.
- **Fotos:** https://nivelandoaengenharia.com.br/en/blog/2020/05/23/metalmoro-jlm-ajr-2/ (AJR_01 frente, AJR_03 lado, AJR_05 traseira).
- **Regulamento:** https://nivelandoaengenharia.com.br/en/blog/2025/03/21/updates-to-the-2025-regulations-for-the-campeonato-gaucho-de-endurance/

## GT40 P2 (MC Tubarão, nº 5)

- **Forma:** silhueta boa. A saída de ar do capô veio como caixa aberta (nas fotos tem aletas) e há hastes soltas em cima dos para-lamas. A foto de frente usada era pequena.
- **Pinturas:** azul e Yokohama (preta e vermelha), mesma silhueta segundo o dono.
- **Lido:** chassi do primeiro MR18, Audi turbo, Hewland TMT, push-rod, carroceria cerca de 20 cm mais larga que a do MR18, para-brisa mais baixo, asa de dois elementos. Que o motor seja o mesmo 20V do MR18 é inferência.
- **Pedido do dono:** apito de turbina bem forte.
- **Não achado:** peso, potência, turbina e vídeo com o apito.
- **Falta:** montagem inteira, ficha e som.
- **Fotos:** site Curvados (matéria "MC Tubarão contará com três carros", mar/2026, e a das 2 Horas de Guaporé, 14/03/2026). Endereços exatos não anotados.

## Techspeed (Fórmula 1.6)

- **Forma:** boa segundo o dono. Ele quer a montagem depois do Minelli M3.
- **Falta:** as duas asas traseiras feitas à mão (a das fotos e a simples, de dois apoios no centro), rodas do jogo, alisar a lataria, ficha e som.
- **Carroceria:** o nº 33 e o nº 17 têm o mesmo corpo do eixo dianteiro para trás; o bico do 33 é outro. O modelo usa o bico do 17 e 18. O F1.8 vinho de 2000 é outro corpo.
- **Regulamento FGA 2017, art. 6, p. 7:** desenho da asa livre. Traseira até 90 cm de largura, 95 cm do chão e 80 cm atrás do semieixo; dianteira até 140 cm. O desenho mostra a asa em dois apoios no centro; não há foto de um Techspeed com ela.
- **Referência de tempo:** recorde da F1.6 em Tarumã, 1:07,277 (30/06/2013).
- **Fotos:** nº 17 e 18 em speedracing.com.br (2008/2009, Fórmula São Paulo); nº 33 enviadas pelo dono; F1.8 no Lexicar; Tarumã 2013 em nacarrerapneus. Endereços exatos não anotados.

## Turismo 1.4: sete carros limpos (31/12/2026)

- **Arquivos:** `<carro>/<carro>-limpo.glb` (abre direto no formato que `docs/tripo.md` pede) e `<carro>-limpo.json` (ficha com as medidas e de onde vieram). Imagem dos sete: `turismo14-limpos.png`. Os brutos continuam ao lado.
- **Corsa e Celta são de 2 portas** (pedido do dono): usar `corsa-2p` e `celta-2p`. As pastas `corsa` e `celta` (5 portas) ficam só como histórico.
  - Corsa: geração nova no Tripo (45 créditos), Corsa B antigo. Fotos: https://www.carsized.com/en-us/cars/opel-corsa-1997-3-door-hatchback/ (lado, front e rear). É a versão Opel; frente e traseira podem diferir do Chevrolet 2002.
  - Celta: não achei foto reta de lado do 2 portas. A porta longa e a janela traseira foram refeitas à mão no modelo de 5 portas (`dois.py`), olhando https://carzin.com.br/comprar/carros/chevrolet/celta/373466.html. Posição da coluna ESTIMADA pelo Corsa B, que tem o mesmo entre-eixos.
- **Feito em todos:** escala pelas medidas publicadas, metade esquerda espelhada, vidros lisos e separados, faróis, lanternas e grades com material próprio, sem emblema, placa, antena ou textura; rodas 14 com pneu 185/60 (raio 289 mm), caixas de roda, gaiola de seis pontos em tubo de 40 mm, banco concha, painel reto, volante, pedais, câmbio, chaves, rádio, extintor, tanque, piloto e espelhos.
- **Rebaixados:** carroceria desce em relação às rodas (valor em `rebaixado_mm` na ficha) até o pneu encostar no para-lama. Menor vão até o chão: 70 mm (Polo, Ka e Onix hatch), 141 mm no Celta. Cambagem não está no arquivo: o jogo aplica a dele. Física, som e entrada no menu NÃO foram feitos.
- **ESTIMADO:** `frente_peso` (0,63 nos hatches, 0,62 no sedan), altura e posição do piloto, desenho da gaiola e do painel (iguais em todos, sem foto de cabine real).
- **Luzes:** farol com lente transparente (material `lente`, mistura), fundo escuro, dois refletores e lâmpadas por lado; lanterna com lente vermelha (`lanterna`), fundo e refletor; neblina no Ka e no Etios, que têm o encaixe. Desenho interno dos refletores é genérico, não copiado de foto. São só modelo: acender no jogo depende de `LuzCarro` em `menu.h`, não feito.
- **Números:** materiais próprios `numero_parabrisa` (branco, lado do passageiro) e `numero_lado` (laterais traseiras), com recorte por transparência. Trocar a imagem do material troca o número sem mexer no modelo (como `muda["paint"]` faz com a pintura da Indy); as imagens são 1024 x 640 em `turismo14-scripts/num/`. O 14 é só exemplo. Regulamento desportivo 2026 da CBA (https://cba.org.br/upload/downloads//855/turismo-1-4-regulamento-desportivo-2026-.pdf, art. 7): para-brisa com pelo menos 30 cm em branco, laterais traseiras com pelo menos 22 cm. Falta a letra da classe (P, E ou M).
- **Para-choques:** borda de baixo coberta por faixa lisa na frente do Ka e dos dois Onix; assoalho fechado por baixo em todos. Escapamento do Corsa e do Celta refeito simples, de um lado só (posição ESTIMADA).
- **confere.py:** os sete passam em tudo. As duas provas que precisam do embreex (área escondida e normais para fora) rodaram com mapa de profundidade próprio (`checa.py`), não com o embreex: convém repetir no PC. Área escondida fica como aviso (até uns 20%). O teto do Ka e do Etios ficou 3% abaixo do publicado, dentro dos 4% que a ficha aceita.
- **Em aberto:** Corsa com frente e traseira do Opel 1997: não consegui abrir foto de um Chevrolet 2002 (anúncio com fotos: https://carrosp.com.br/comprar/hatch/chevrolet/corsa-hatch/1.0-mpfi-wind/2002/7764345/). Calombo pequeno sob o vidro traseiro do Corsa. Os arquivos ainda não foram abertos no jogo.
- **Scripts:** `turismo14-scripts/` (ordem: `base.py`, `meio.py`, `filtra.py`, contornos em `f/`, `faz.sh`, `turismo14.py` (usa `acaba.py`), `foto.py`, `checa.py`). Usam `tools/tripo` e `tools/blender` do ramo `carros/mr18`; o caminho está fixo no começo de cada arquivo.

## Turismo 1.4: sete carros brutos (31/12/2026)

- **Pedido do dono:** um modelo de cada, sem pintura, na resolução máxima; carro de rua da mesma geração que corre ("Usa de rua depois conversamos se for o caso"). Ok para limpar dado em 31/12 às 09:35.
- **Geração:** Tripo HD v3.5, geometria "detailed", sem textura, uma geração por carro, 45 créditos cada pela tabela do Tripo (315 no total; saldo não conferido). Cerca de 5 milhões de triângulos, 20 a 21 MB cada, `EXT_meshopt_compression`. Frente em +X, Y para cima, comprimento perto de 1 (falta pôr em escala).
- **Limpeza que falta em todos:** pôr em escala, reduzir a malha para o jogo, separar vidros, rodas e faróis (veio uma peça só, com vidros fechados), tirar logotipos, placa, antena e limpadores, trocar as rodas pelas do jogo (regulamento: 14 polegadas, pneu 185/60-14).
- **Proporção:** medida no modelo com o comprimento de fábrica. Medidas de fábrica do Polo, Ka e Corsa conferidas no carsized.com; as dos outros são de memória e precisam ser conferidas.

| Pasta | Carro | Corre na 1.4? | Proporção | A corrigir |
|---|---|---|---|---|
| `polo` | VW Polo 2018, 5 portas | sim, nº 53 | largura 0%, entre-eixos -1% | riscos leves no capô |
| `ka` | Ford Ka 2018 (versão europeia Ka+) | sim, nº 48 e 78 | largura -7%, altura -6% | alargar; conferir para-choques com o Ka brasileiro |
| `corsa` | Corsa C, 5 portas | só visto no grid gaúcho, sem foto que confirme a geração | largura -1%, entre-eixos 0% | emblema e frente de Opel; conferir com o Chevrolet |
| `celta` | Celta 2013 a 2015, 5 portas | só visto no grid gaúcho, sem foto que confirme a geração | largura -4%, entre-eixos -3%, altura +3% | corrigir as proporções |
| `etios` | Etios hatch 2018 | sim, nº 02 e 96 | largura -5%, entre-eixos -1% | alargar |
| `onix-sedan` | Onix Plus | sim, nº 12, 188 e 189 | largura -3%, entre-eixos 0% | rodas dianteiras viradas, aba solta embaixo |
| `onix-hatch` | Onix hatch (segunda geração) | sim, a maior parte do grid | largura -3%, entre-eixos -1% | roda dianteira direita virada para fora, rodas lisas (trocar pelas do jogo), nervuras no teto a conferir |

- **Fotos (só links):**
  - Polo: https://www.carsized.com/en/cars/volkswagen-polo-2018-5-door-hatchback/ (lado, front e rear)
  - Ka: https://www.carsized.com/en/cars/ford-ka-2018-5-door-hatchback/ (lado, front e rear)
  - Corsa: https://www.carsized.com/en/cars/opel-corsa-2000-5-door-hatchback/ (lado, front e rear)
  - Celta: https://www.car.blog.br/2012/08/celta-lt-2013-fotos-consumo-preco.html (frente e traseira) e https://www.autoo.com.br/chevrolet/celta/fotos/1280_960/40_3.html (lado)
  - Etios: https://www.autoo.com.br/teste-toyota-etios-x-13-2019/ (frente e traseira) e https://www.autoo.com.br/toyota/etios/fotos/1280_960/387_16.html (lado)
  - Onix sedan e hatch: https://autopapo.com.br/noticia/onix-plus-surpreendente/ (frente e traseira); lado pelos carros de corrida nº 12 (sedan) e nº 55 (hatch), galerias de turismo14br.com.br

## CGST: 20 carros brutos, nenhum gerado

- **Meta do dono:** 20 carros, um modelo bruto por pasta; a limpeza fica para depois.
- **Critério:** fotos de todos os ângulos do mesmo carro. Carros de carroceria de rua dividem um modelo (exemplo: Onix 1.4); carros radicais, com trabalho do dono do carro, têm modelo próprio.
- **Fora da lista:** MCR 71, DTR e a Lamborghini dos Lemke.
- **Fotos completas:** Audi RS3 LMS TCR, https://caricos.com/cars/a/audi/2017_audi_rs3_lms/ (4, 6, 7 e 8); Onix novo hatch branco no Wikimedia Commons, "At São Paulo 2023 002" a "006" (vistas só em miniatura; não conferido se o Onix novo do grid é o hatch).
- **Fotos parciais:**
  - Gol 2 portas 2013: https://caricos.com/cars/v/vw/2013_volkswagen_gol_2-door/
  - Mercedes CLA 45 Racing: https://caricos.com/cars/m/mercedes-benz/2013_mercedes-benz_cla45_amg_racing/
  - Celta 3 portas 2006 a 2011, Gol 2009 a 2012 (frente e traseira) e Fiat Linea: Wikimedia Commons.
  - Gol 2016 em diante: só frente e quase lado. Onix antigo: frente e traseira de carros diferentes. Corsa B hatch: nenhum conjunto completo.
- **Modelos citados no grid:** Onix antigo e novo, Gol (G2 a 2016), Voyage, Celta, Corsa B, Corsa Classic, Linea, Fiesta, Focus, Peugeot 206, Uno, Fusca, Opala, Maverick 1975, Sonic Stock, Cruze Marcas, Corolla, BMW 120i, BMW 135i GTR, Mercedes CLA 45 e C250, Audi RS3 LMS, Maserati Trofeo, Fuspyder.
- **Números vistos por carroceria (2024 a 2026):** Onix antigo 22, 74, 80, 88, 96, 97, 110, 801; Gol 18, 33, 115, 50; Celta 111, 153, 725; Corsa hatch 12, 95, 112; Onix novo 89, 122; Linea 12, 15, 65, 77, 88.
