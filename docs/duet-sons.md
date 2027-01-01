# Pedido para o Duet: som próprio de cada carro

Escrito em 01/01/2027, a pedido do Raphael ("tá faltando som dos carros, tá ficando tudo genérico"). O Claude fica com MC40, GT40 P2 e MR18. **O resto é seu.**

## Por que soa tudo igual

Quase todos partem da mesma onda do K20, em `native/src/som/sound.h`, e mudam só os números de `native/src/som/motores/<carro>.h`. O que separa um carro do outro de verdade é a função `receita()` (um caso por motor) e, nos turbos, `sopro()` e `apito()`.

## Carros, nesta ordem

| Carro | Motor | Etiqueta hoje | O que precisa |
|---|---|---|---|
| Sigma | Audi 1.9 turbo | `SOM_SIGMA` | turbina e alívio próprios, diferente do GT40 P2 |
| MRX | ver `mrx.h` | `SOM_SIGMA` | usa o som do Sigma: conferir o motor e dar etiqueta própria |
| MRX P3 | Duratec aspirado | `SOM_MRX` | grito e câmbio Hewland |
| AJR | V8 LS3 6.2 | `SOM_AJR` | V8 cruzado, restritor; separar do Sigma V8 |
| Sigma V8 | V8 | `SOM_SIGMA_V8` | separar do AJR |
| Vettore | Duratec | `SOM_VETTORE` | cabine fechada |
| Vettore Hayabusa | moto 1.3 | `SOM_VETTORE_HAYABUSA` | já é o mais diferente: só conferir |
| Aldee 118 | K20 aspirado | `SOM_ALDEE` | separar do MC40 turbo |
| Aldee Spyder | VW AP 2.0 8V | `SOM_SPYDER` | AP rouco |
| Minelli M3 e Techspeed | Fórmula 1.6 | `SOM_MINELLI` | os dois dividem a etiqueta |
| Turismo 1.4, MBR e TNBR | ver `turismo.h` | `SOM_MINELLI` | três sons, um por categoria: dentro de cada uma todos os carros usam o mesmo motor (Raphael, 01/01/2027) |

Confira o motor de cada um em `native/src/carros/<carro>.h` e `docs/` antes de mexer.

## Método (funcionou no GT40 P2 em uma tarde)

1. Ache uma onboard do carro real; se não houver, de outro com o mesmo motor. Anote o link e a data no arquivo do carro.
2. Meça, não copie: giro (fogo = giro / 30 em quatro cilindros; giro / 15 em V8), tons finos que se destacam do fundo e energia por faixa (80-400, 400-1000, 1000-2000, 2000-4000, 4000-8000, 8000-14000 Hz), com e sem o pé.
3. Escreva o caso do carro em `receita()` e os números em `motores/<carro>.h`, cada um com a origem: medido ou (E) estimado.
4. Grave a mesma situação no jogo e meça igual. Ajuste até as diferenças entre faixas ficarem dentro de uns 3 dB.

Exemplo medido: GT40 P2, [onboard da classificação em Guaporé](https://www.instagram.com/reel/DV57HuYDmUA/), 14/03/2026. giro até 7.200 rpm. O assobio é da turbina e tem embalo próprio, não segue o giro: sobe de 6 para 9,3 kHz em meio segundo, cai devagar ao tirar o pé e acima de 9,6 kHz vira chiado largo. Um tom puro preso ao giro soou falso ao Raphael.

Gravar no jogo, sem som no PC:

```
build/motor.exe game --mudo --carro sigma --carros 2 --pista guapore --hora 11 --tempo 0 --tam 1280 720 --vista 1 --dura 14 --video saida.mp4
```

## Regras

- **Nenhum áudio de terceiros no jogo nem no repositório**, nem trecho, nem laço, nem som de outro simulador. Só números medidos.
- Não mexa em `SOM_MC40`, `SOM_GT40_P2`, `SOM_MR18` nem no IR-18. O MC40 foi aprovado de ouvido.
- Não mexa em peso, potência, giro máximo ou aderência. Se a medida mostrar giro diferente da ficha, anote em `docs/som.md`. Etiqueta nova exige trocar só `c.som` na ficha.
- Turbo do MC40 é discreto; quem apita alto é GT40 P2 e MR18.
- Redução: o GT40 P2 e o MR18 já têm pancada de gases (`gases_reducao()`, campo `gases` do perfil). Nos outros, meça a redução do carro real antes de ligar; não copie o valor.
- Teste só o que mudou: `native/tests/som_carros_test.cpp`, com uma linha por carro novo.
- Ramo novo `sons/motores`, saído de `teste/junta-0701`. Um commit por carro. Não junte na main, não crie release.

## Entrega

Ramo enviado, tabela em `docs/som.md` (carro, onboard usada, medido contra jogo por faixa, o que é estimado) e um vídeo curto de cada carro para o Raphael ouvir. Quem aprova é o ouvido dele.
