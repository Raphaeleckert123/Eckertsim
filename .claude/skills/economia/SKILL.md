---
name: economia
description: Regras do dono do projeto para gastar poucos tokens no Eckert Sim. Use no começo de qualquer tarefa neste repositório (código, pista, carro, som, teste ou publicação), antes de ler arquivos, testar ou criar branch.
---

# Economia: como trabalhar neste projeto

## Modelo
- Opus só na modelagem 3D (carro, pista, peça, pintura).
- Código, testes, notas e publicação: Sonnet em esforço baixo, com instrução curta (arquivo, o que mudar, como saber que terminou).
- IA de 3D por MCP: só o necessário, para a forma bruta, uma vez por peça. A limpeza da malha é do Duet enquanto ele tiver saldo (`docs/duet-limpeza-3d.md`); conferência e encaixe no jogo são do Claude.

## Testes
- Testar só o recurso novo, uma vez. Passou, entrega.
- Sem bateria completa, sem repetir sementes ou medições por precaução.
- Outro problema visto no caminho: avisar em uma linha e não ir atrás sem pedido.

## Leitura e imagens
- Ler só o trecho necessário. As linhas do código são longas: usar busca e corte, nunca o arquivo inteiro.
- Sem prints em série. Cada foto ou satélite se olha uma vez.
- Para retomar um assunto, ler só a nota dele em `docs/` (ex.: `docs/guapore.md`).

## Git
- Uma branch só: continuar na `versao/...` aberta, sem criar outras. Nome de branch e número de versão: skill `nomes`.
- `git fetch` antes de mexer: mais de um assistente trabalha aqui.
- Pedido novo entra em `docs/ROADMAP.md`; decisão do dono entra na nota do assunto.
- Nada de malha, textura ou som de outro jogo no repositório: servem só para medir.

## Resposta
- Em português, curta, dizendo o que passou, o que falhou e o que não foi testado.
