# 12 Horas de Tarumã online com 50 carros

Tudo aqui vale também para 24 horas. O que o jogo precisa ter, o que já tem e o que falta. Medido em 25/12/2026 em um Ryzen 5700X com RTX 4060.

## Resumo

Dá para fazer. Física, imagem e internet cabem em computador comum. O que falta é quase todo de rede, regras e box, e o motor novo ainda não tem multiplayer: esse é o primeiro passo de tudo.

## Requisitos e situação

| Item | Precisa | Hoje |
|---|---|---|
| Carros | 50 | Trava em 33 no código e em 20 no menu de Tarumã |
| Física no servidor | 50 carros em tempo real, com folga | 33 carros custam menos da metade de um núcleo; 50 ainda não foi medido, mas a conta indica que cabe |
| Imagem | 60 quadros com pelotão cheio | 33 carros em 1080p, no detalhe mínimo: 90 por segundo no seco. Falta medir 50 carros, de noite e com chuva |
| Envio do servidor | 50 pessoas, 30 vezes por segundo | Cada pacote teria 1.505 bytes e passaria do tamanho seguro da internet (cerca de 1.200). Precisa ser dividido |
| Internet do servidor | cerca de 20 Mbit/s de envio, só para os pilotos | Calculado: 361 kbit/s por pessoa, mais o custo da rede |
| Contagem de voltas | 1.400 ou mais, para 24 horas | **Defeito:** para em 254. O recorde de 2018 foi de 591 voltas |
| Relógio da prova | milésimos durante 24 horas | **Defeito:** depois de 9 horas só anda de 4 em 4 milésimos, uns 20 cm de tremida a 200 km/h; depois de 18 horas, o dobro |
| Clima | igual para todos | Cada computador teria a própria chuva; precisa vir do servidor |
| Combustível, pneu e dano | seguem com o carro na troca de piloto e na volta de quem caiu | Ficam só no computador do piloto |
| Convite | válido por mais de 26 horas | 6 horas por padrão; já é ajustável |
| Teste de duração | 24 horas sem travar nem crescer na memória | Nunca foi feito |

## O que falta, em ordem

### 1. Base da rede
- [ ] Levar o multiplayer para o motor novo, com servidor sem janela e sem Godot (Windows e Linux)
- [ ] Limite de 50 carros; voltas e relógio em números maiores
- [ ] Pacote dividido: carros próximos 30 vezes por segundo, distantes 5 a 10
- [ ] Clima, água da pista e borracha vindos do servidor
- [ ] Teste com 50 clientes falsos, com atraso e perda de pacote

### 2. Servidor que não cai
Dois servidores sincronizados funcionam bem aqui, porque cada piloto já calcula o próprio carro. Se o servidor some, os carros continuam andando.
- [ ] O principal manda ao reserva uma cópia completa da prova a cada segundo e cada evento na hora (volta, punição, parada)
- [ ] Os pilotos ficam ligados aos dois. Sem resposta do principal por 1 segundo, o reserva assume
- [ ] Número de turno em cada comando: se o antigo voltar, vira reserva e não há dois no comando
- [ ] Cópia também em disco: se os dois caírem, a prova recomeça do último segundo salvo, sob safety car
- [ ] Os dois em internet e energia diferentes. No mesmo lugar, caem juntos
- [ ] Teste: desligar o principal de propósito várias vezes durante a prova

### 3. Voltar depois de cair
Hoje, 0,4 segundo sem sinal e o robô segura o carro. Quem volta assume um carro livre, não necessariamente o seu.
- [ ] Vaga presa à equipe por uma senha própria
- [ ] Volta com combustível, pneus, danos e voltas de antes
- [ ] Regra a decidir: o robô leva o carro ao box, ou continua em ritmo lento até o piloto voltar

### 4. Equipes e troca de piloto
- [ ] Equipe com vários pilotos no mesmo carro, um dirigindo e os outros assistindo com telemetria
- [ ] Esc só devolve o carro ao box se ele estiver parado; em movimento, fica bloqueado
- [ ] Troca só com o carro parado no box; o estado do carro passa inteiro para o próximo
- [ ] Tempo ao volante de cada piloto, com mínimo e máximo
- [ ] Box de Tarumã para 50 carros. O desenho atual tem 17 garagens, então são 3 carros por garagem
- [ ] Abastecimento, pneus, freio e reparo com tempo de serviço
- [ ] Desgaste de motor, câmbio e freio que faça sentido em 12 horas

### 5. Largada Le Mans e noite
- [ ] Carros na diagonal, do lado direito da reta, com 50 vagas marcadas
- [x] Carros na diagonal, pilotos já dentro (sem corrida a pé, por segurança), luz verde no PSDP
- [ ] Segunda opção: alinhamento Le Mans e saída atrás do safety car
- [ ] Da meia-noite ao meio-dia, com amanhecer. A luz já existe; falta conferir 12 horas seguidas
- [ ] Fogos de artifício na reta, junto da arquibancada, durante a primeira hora
- [x] Safety car, resgate e fiscais desenhados no motor novo

### 6. Direção de prova
- [ ] Painel do diretor: bandeira, safety car, punição, bandeira vermelha, mensagem às equipes
- [ ] Registro de incidentes ligado ao replay
- [ ] Depois da bandeirada os pilotos levam o carro ao box. A sessão fica aberta pelo menos 3 minutos, salvo se todos derem Esc. Já feito na corrida sozinho; falta levar para a rede
- [ ] Classificação geral e por categoria, com voltas e tempo ao volante

### 7. Replay
- [ ] Gravar a prova inteira, voltar, câmera lenta, trocar de carro e de câmera
- [ ] Salvar trechos em vídeo

A gravação de 50 carros por 12 horas daria cerca de 1,9 GB sem compactar; por 24 horas, 3,9 GB.

### 8. Transmissão
- [ ] Entrada de transmissão: convite próprio, sem carro, com atraso opcional para ninguém usar como spotter
- [ ] Câmeras de TV na pista, a bordo, helicóptero e livre, com corte manual ou automático na melhor disputa
- [ ] Controle remoto em página web, no celular ou em outra tela: escolher carro, câmera, replay e gráficos
- [ ] Gráficos separados da imagem, para o programa de transmissão: classificação, disputa, voltas, radar, piloto ao volante
- [ ] Mais de um operador ao mesmo tempo: cortes, replay e gráficos

### 9. Ensaios, nesta ordem
1. 50 clientes falsos por 1 hora
2. 10 pessoas por 1 hora, com uma queda provocada
3. Prova de 3 horas com troca de piloto e troca de servidor
4. 12 horas só com robôs
5. 24 horas só com robôs
6. 12 horas com público

## Livro de regras

O regulamento completo não foi encontrado. O que saiu na imprensa:

| Regra | Fonte |
|---|---|
| Largada à meia-noite, chegada ao meio-dia | Blog do Passatão, 2011 e 2013; imprensa, 2025 |
| Box abre 22:45, com passagem obrigatória por dentro; fecha 23:20; alinhamento Le Mans 23:30 | Blog do Passatão, 2013 |
| Em 2011 e 2013 o alinhamento era Le Mans, mas a largada era em movimento, com safety car em 2013 | Blog do Passatão |
| Classificação em grupos de 30 minutos no fim da tarde | Blog do Passatão, 2013 |
| Reunião obrigatória com todos os pilotos | Blog do Passatão, 2011 e 2013 |
| Edição 2026, em 19 e 20 de dezembro: protótipos P4 aspirados, Super Turismo (GT, TS, T1, T2, TR) e Turismo 1.4 | Blog do Passatão, 2026 |
| Parada técnica obrigatória em 2024: GT e TS 15 min; T1, T2 e TR 10 min; 1.4 5 min | resumo de busca; a página original saiu do ar, conferir |

**Falta confirmar com quem corre:** número de pilotos por carro, tempo mínimo e máximo ao volante, abastecimento junto com pneus, limite de velocidade no box, regra do safety car, voltas mínimas para classificar e punições.

O jogo só tem o MC40 para essa prova. Para um grid por categorias faltam pelo menos um Turismo 1.4 e um Super Turismo.

Fontes: [2011](http://www.blogdopassatao.com/2011/10/divulgado-regulamento-das-12-horas.html), [2013](http://www.blogdopassatao.com/2013/11/divulgado-o-regulamento-das-12-horas-de.html), [2026](http://www.blogdopassatao.com/2026/07/12-horas-de-taruma-definido-o-formato.html), [recorde de 2018](https://minamotographics.blogspot.com/2018/12/mc-tubarao-gets-commanding-win-at-12.html), [2025](https://www.abcmais.com/esportes/mc-tubarao-acelera-em-busca-do-sexto-titulo-nas-12-horas-de-taruma/).
