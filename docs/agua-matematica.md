# Água, chuva e secagem: a matemática

Conferido em 31/12/2026. `(E)` é estimativa sem medida.

| O que | Fórmula | Código | Conferência |
|---|---|---|---|
| Chuva de Porto Alegre | i = 812,9 T^0,1571 / (t + 6,6)^0,7486 (mm/h, anos, min; DMAE, 8º DISME) | referência da drenagem: 78 mm/h | 20 min, T = 2 anos: 78 mm/h; 1 h, T = 1 ano: 35 mm/h |
| Chuva torrencial | a mesma | 75 mm/h | 20 min, T = 2 anos: 78 mm/h |
| Lâmina no asfalto | Manning: h = (q n / S^0,5)^0,6 | n = 0,012 (faixa fina) e 0,014 (terreno) | contra Gallaway (1971), tabela abaixo |
| Evaporação (mm/h) | 0,11 (1 + 0,54 v) (es(T) - U es(ar)) | igual | Penman dá 0,1094 |
| Vapor saturado (kPa) | 0,6108 exp(17,27 T / (T + 237,3)) | igual | Tetens |
| Ponto de orvalho | inverso da anterior | corrigido (era ar - 21 (1 - U)) | erro antigo: até 0,8 °C |
| Calor do asfalto | 1,1e5 dT/dt = 0,92 sol - céu - (17 + 4v)(T - ar) - chuva - 2,45e6 E | corrigido (só metade da evaporação entrava) | ver abaixo |
| Gotas | N(D) = 8000 exp(-4,1 R^-0,21 D); v = 9,65 - 10,3 exp(-0,6 D) | igual | a soma das gotas devolve a chuva pedida com 5 a 20% a mais |
| Aquaplanagem | Horne: V = 6,36 p^0,5 (km/h, kPa) | rampa de 43 a 137 km/h, meio em 90 (E) | 170 kPa: 83 km/h |

## Lâmina (mm), água correndo 6 m com 2% de caimento, textura 0,8 mm

| Chuva | Manning (n 0,012) | Gallaway, total | Gallaway, acima do grão |
|---|---|---|---|
| 7 mm/h | 0,25 | 0,51 | 0 |
| 22 mm/h | 0,50 | 1,00 | 0,20 |
| 60 mm/h | 0,91 | 1,81 | 1,01 |

O código fica entre as duas leituras: um pouco cheio na chuva fraca, cerca de 10% raso na torrencial.

## Secagem só pelo ar (pista molhada, vento 3 m/s)

| Tempo | Asfalto molhado | Asfalto seco | Evapora |
|---|---|---|---|
| Verão com sol, 30 °C, 55% | 34 °C | 55 °C | 0,87 mm/h |
| Primavera com sol, 24 °C, 60% | 30 °C | 46 °C | 0,70 mm/h |
| Nublado, 20 °C, 80% | 21 °C | 25 °C | 0,17 mm/h |
| Noite, 15 °C, 92% | 12 °C | 12 °C | quase nada |

Filme de 0,3 mm: cerca de 20 min no verão, 26 min na primavera, 1 h 45 nublado. Escoamento e pneus encurtam isso.

## Velocidade x altura x declive
Manning: v = h^(2/3) S^0,5 / n. No asfalto, a 2% de caimento: 1 mm corre a 0,12 m/s; 3 mm, a 0,25 m/s; 10 mm, a 0,55 m/s. Na grama (n 0,10), 3 mm a 2% andam a 0,03 m/s. A vazão entre células resolve inércia, gravidade e atrito (Bates, 2010) e nunca passa da de Manning.

## Nota de drenagem (0 a 100)
Nota = parte da chuva de referência (78 mm/h) que valetas e bocas de lobo levam. O relevo e o caimento já entram na simulação, não na nota. **Nenhum autódromo publica a capacidade: as notas são (E)**, puxadas para baixo onde há relato de água parada. Raphael (31/12/2026): as pistas do RS são precárias nisso.

| Pista | Nota | Aguenta | Base | Confiança |
|---|---|---|---|---|
| Guaporé | 25 | 20 mm/h | 12 Horas de 2022 encerradas antes por acúmulo de água; há bueiros nos baixos (Blog do Passatão, Nobres do Grid) | média |
| Velopark | 30 | 23 mm/h | poças em alguns trechos (Hankook, 2025); largada atrasada em meia hora por chuva forte em 11/2026 | média |
| Tarumã | 35 | 27 mm/h | sem relato específico achado; pista antiga | baixa |
| Santa Cruz | 45 | 35 mm/h | sem relato de água parada achado; cancelamento de 12/2026 foi por vento e granizo; pista mais nova, reformada | baixa |
| St. Petersburg | 55 | 43 mm/h | rua com rede urbana; prova de 2010 adiada por chuva | baixa |
| Long Beach | 60 | 47 mm/h | rua com rede urbana | baixa |
| Indianápolis | 85 | 66 mm/h | sem busca; não corre na chuva no oval | baixa |

## Ainda estimado
Quanto cada pneu tira (45% da lâmina por passagem), infiltração do solo, água presa no grão, nota de drenagem de cada autódromo, textura do asfalto de cada pista.
