---
name: nomes
description: Regra de nomes do Eckert Sim para número de versão, branch, etiqueta e commit. Use antes de criar ou renomear branch, de escolher o número da próxima versão, de criar etiqueta e de juntar trabalho na próxima versão.
---

# Nomes: versão e branch

Pedido do dono (31/12/2026): o número tem de subir devagar e branch não pode ter nome solto. Vale daqui para a frente; versão publicada e etiqueta antiga não mudam de nome.

Conferir sempre com `python3 .claude/skills/nomes/nomes.py`:

- `proxima`: diz o número da próxima versão pelas etiquetas do repositório.
- `ramo <nome>`: diz se o nome serve.

## Número da versão

Quatro casas, no formato da 0.6.1.3: `A.B.C.D`.

| Casa | Sobe quando | Quem decide |
|---|---|---|
| D | toda versão publicada, seja correção, carro, pista ou física | é o normal |
| C | fecha uma etapa inteira do `docs/ROADMAP.md` | só o dono, por escrito |
| B | muda a geração do jogo | só o dono, por escrito |
| A | jogo pronto, 1.0 | só o dono, por escrito |

- Na dúvida, sobe D. Tamanho da mudança não é motivo para subir C.
- Quando uma casa sobe, as da direita voltam a zero, e o zero do fim não se escreve: 0.6.6.4 → 0.6.7 → 0.6.7.1.
- D não tem limite: depois de 0.6.6.9 vem 0.6.6.10. Nunca pular número.
- Nunca voltar nem repetir. A 0.6.6 já saiu, então a próxima é 0.6.6.1, e não 0.6.1.4.
- O número só sobe quando se publica. Trabalho novo entra na versão aberta, sem abrir outra.
- Versão de teste: `0.6.6.1-beta`, `0.6.6.1-beta2`. O `-` faz o GitHub publicar como pré-lançamento.
- Etiqueta: `v` e o número (`v0.6.6.1`), igual a `VERSAO_JOGO` em `native/src/rede/sala.h`; se diferir, o GitHub recusa. Trocar `VERSAO_JOGO` só na hora de publicar.

## Branch

| Nome | Para quê |
|---|---|
| `main` | o que está publicado |
| `versao/0.6.6.1` | a próxima versão; existe uma só |
| `carros/<carro>` | um carro ou uma família: `carros/mr18`, `carros/turismo` |
| `pistas/<pista>` | `pistas/velopark` |
| `fisica/<assunto>` | `fisica/pneu-medida` |
| `som/<assunto>`, `rede/<assunto>`, `tela/<assunto>`, `motor/<assunto>` | som, online, menu e painel, desenho e desempenho |
| `conserta/<defeito>` | defeito da versão publicada: `conserta/farol-mrx` |
| `projetos/<assunto>` | parado ou bruto, fora da próxima versão |

- Minúsculas, sem acento, palavras com hífen, até três palavras depois da barra. O nome diz o assunto.
- Proibido no nome: número de versão (só em `versao/`), data, nome de assistente (claude, duet, muse, gpt), código sorteado (`je7bye`) e palavra vazia (`teste`, `novo`, `final`, `tudo`, `ajustes`).
- Não usar `beta/...`: esse nome dispara a montagem do pacote no GitHub.
- Se a ferramenta criou a branch sozinha com outro nome, renomear antes do primeiro envio: `git branch -m <nome certo>`.

## Caminho do trabalho

1. `git fetch` e ver se já existe branch do assunto. Existe: continuar nela.
2. Coisa pequena vai direto na `versao/...` aberta. Branch própria só para trabalho de mais de um dia ou de outro assistente ao mesmo tempo, sempre saindo da `versao/...`.
3. Ficou pronto e o dono aprovou: junta na `versao/...` e a branch do assunto vira candidata a apagar.
4. Publicou: a `versao/...` entra na `main`, recebe a etiqueta, e abre-se a próxima com o número de `nomes.py proxima`.
5. Apagar branch: mostrar a lista ao dono e esperar o sim. Antes, `git branch -r --merged origin/versao/<numero>` tem de listar a branch; se não listar, dizer quais commits se perdem.

## Commit

Começa pelo assunto e diz o que mudou para quem joga ou programa: `MR18: vidros e faróis refeitos pelas fotos`. Sem "ajustes" nem "correções" sozinhos.
