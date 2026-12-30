# Passagem dos carros gerados no Tripo (30/12/2026)

Trabalho parado aqui a pedido do dono e passado ao Claude Code. Esta pasta guarda modelos brutos: nada dela entra no jogo (`tools/pacote.py` não leva `projetos/`).

| Pasta | Arquivo | Situação |
|---|---|---|
| `mr18` | `mr18-tripo.glb` | bruto; já montado no ramo `carros/mr18` |
| `ajr-gaucho` | `ajr-tripo.glb` | só gerado, montagem não começada |
| `gt40-p2` | `gt40-p2-tripo.glb` | só gerado, montagem não começada |
| `techspeed` | `techspeed-tripo.glb` | só gerado; forma vista e aceita, montagem não começada |

Todos: Tripo HD v3.5, sem textura, cerca de 990 mil triângulos, uma geração cada, comprimidos com `EXT_meshopt_compression` (abre com `tools/tripo/descomprime.mjs`). MR18, AJR e GT40 têm a frente em +X e Y para cima. Eixos do Techspeed não anotados. Crédito do Tripo só é gasto com o ok do dono, a cada geração.

O dono quer usar os materiais do jogo e refazer pintura e números, sem logotipos.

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
