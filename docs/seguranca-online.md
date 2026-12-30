# Segurança do online

## O que protege (protocolo 10)
- **Versão**: vai no primeiro pacote (protocolo, versão e física). Diferente: recusado na hora.
- **Convite**: quem entra prova que tem a senha sem mandá-la. Antes disso o servidor não guarda nada.
- **Selo**: todo pacote leva número único e HMAC-SHA256 cortado em 8 bytes (`native/src/rede/selo.h`). Alterado, repetido ou de terceiro: descartado.
- **Identidade por sala**: a chave do jogador muda de sala para sala.
- **Dados de outro PC** nunca viram caminho de arquivo nem posição de memória sem conferência.

## O que não protege
- O selo não esconde o conteúdo: nomes e posições são legíveis no caminho.
- O código é aberto: quem tem convite pode usar um jogo modificado. Contra isso valem as conferências do servidor (ficha, bagagem, movimento), que não pegam tudo.
- Inundação que enche a internet de quem hospeda.
- Troca de piloto: a equipe é só um nome; quem está na sala pode escrever o nome da equipe de outro.

## Testes
`ataque_test game/pistas taruma` e `maus_tratos game/pistas taruma 0.6`. Rode ao mexer em `native/src/rede`.
