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

## Servidor reserva

Dois servidores dedicados com a mesma pista. O principal manda a corrida para o reserva dez vezes por segundo; se ele sumir por 1,2 s, o reserva assume e os jogos religam sozinhos.

1. Escolha uma chave com 16 letras ou mais e use a mesma nos dois. Ela nunca viaja pela rede: assina os pacotes entre os servidores e gera a senha do convite.
2. Reserva: `EckertServidor.exe --pista=taruma --par=CHAVE --sou-reserva --endereco=principal:24680,reserva:24680`
3. Principal: os mesmos `--pista`, `--par` e `--endereco`, mais `--reserva=reserva:24680`
4. Convide com o endereço que o **principal** mostra: ele já leva os dois servidores.

Quem perde a ligação continua pilotando. Na volta, a posição dele só vale se couber no que o carro podia andar naquele tempo; senão, fica a do servidor.

Ensaio com 30 jogadores, ida e volta de 8 a 120 ms, perda de até 1,9%: `native/tests/node_test.cpp`.
