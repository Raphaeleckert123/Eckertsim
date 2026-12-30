# Netcode estável/permissivo e escala endurance (100 carros, 5 pilotos, espectadores)

Pedidos do Raphael (29/12/2026): online estável e fluido estilo iRacing, permissivo
para disputas porta a porta estilo AMS1/rF2/LMU, endurance com 100 carros no grid,
até 5 pilotos por carro, espectadores, equipe podendo inscrever 2 carros em
categorias diferentes com os mesmos 5 pilotos, e piloto entrando/saindo como
espectador para assumir qualquer carro da própria equipe.

## Desenho (conceito público, sem copiar código de ninguém)

- Carro próprio é local: volante nunca espera rede. Remotos são interpolados entre
  snapshots com buffer adaptativo ao jitter (regra prática: atraso ≈ 2–3 intervalos
  de envio + jitter), Hermite com velocidade para não saltar, extrapolação curta
  (teto 0,25 s) com decaimento quando o pacote atrasa — nunca teleporte.
- Contato permissivo: carro remoto é cinemático na máquina local; força rígida
  contra ele catapulta o carro local quando há jitter. Por isso contato com remoto
  tem folga (3,5 cm lateral, 2 cm longitudinal), rigidez menor, mais amortecimento
  e teto de força — encostar porta a porta empurra, não lança. Roda com roda remoto
  sobe muito menos.
- Escala: a entidade replicada é o carro (100), não o piloto (500). Interest
  management por distância: perto 30 Hz, médio 12 Hz, longe 5 Hz, fora 2 Hz;
  espectador em taxa menor. Sem isso o custo é clientes × carros.
- Equipe: elenco de até 5 por carro; troca só parado no box; equipe pode ter 2
  carros se as categorias forem diferentes, com o mesmo elenco; quem está como
  espectador **inscrito** (registrado no servidor, no elenco da equipe) pode
  assumir qualquer carro da própria equipe — só da própria equipe; visitante
  solto assiste e não assume; ninguém dirige dois
  carros ao mesmo tempo. Modelo em `native/src/rede/netcode.h` (`Equipe`,
  `EquipeEndurance`), testado; ligação completa ao protocolo/menu é o próximo passo.
- Espectador em massa pede relay: o servidor emite um stream e relays fazem
  fan-out com atraso; espectador não deve conectar direto no servidor da corrida
  em número grande.

## O que entrou nesta branch

- `native/src/rede/netcode.h`: buffer de interpolação adaptativo, Hermite,
  extrapolação com teto, contato remoto permissivo, faixas de interesse/taxas,
  estimativa de banda, `Equipe` (5 pilotos, troca no box) e `EquipeEndurance`
  (2 carros, categorias diferentes, espectador assume qualquer carro da equipe).
- `rede.inc`: snapshot anterior + aceleração estimada; cliente renderiza remoto em
  `clock - atraso` interpolando; servidor segue extrapolando ao presente para
  bots/contato/direção de prova. `manda_lista` para pacotes parciais.
- `servidor.h`: broadcast por interesse/distância em vez de todos a 30 Hz.
- `race.h`: `MAX` 40 → 100; contato usa força permissiva quando há remoto.
- `sala.h`: Tarumã aceita 100; limites de grid/compostos 64 → 128.
- Correções de comentários engolindo código em `servidor.h` (impediam compilar).

## Números (estimativa declarada, não medição entre casas)

- Modelo de banda: 40 carros/40 pilotos ≈ 5,2 Mbit/s de saída do servidor;
  100 carros/100 pilotos + 400 espectadores/co-pilotos ≈ 109,8 Mbit/s — isso pede
  servidor dedicado/relay, não servidor caseiro.
- Teste local `rede_test` (8 jogadores, 60 ms, 3% de perda, 25 s): erro no
  servidor médio 0,07 m, máximo 0,41 m; entre telas máximo 16,27 m (inclui o
  atraso de interpolação em velocidade; conferir entre casas).
- `online_test` compila, mas neste ambiente os clientes não conectaram ao
  servidor local (UDP localhost do sandbox); não é prova de quebra nem de sucesso.

## Auditoria de escala: onde quebra (medido/lido)

- Cliente desenhava só 40 corpos: menu/PISTAS e título corrigidos para 100 em
  Tarumã; FPS com 99 corpos rivais ainda não medido.
- CPU de bots a 1 kHz em thread única (VM compartilhada): 40 carros = 0,716
  ms/passo; 100 carros = 1,810 ms/passo — grid cheio de robôs anda em câmera
  lenta. Com 100 humanos o servidor não simula os remotos e o custo despenca.
- Admissão: teto de conexões 80 → 1.200; mas ainda é 1 pessoa por carro no
  servidor — equipe/espectador inscrito estão no modelo, não no fluxo de entrada.
- Sala a 2 Hz com contagem u8 estoura em 255 pessoas; prova/piso unicast para
  500 pesam (~195 Mbit/s com interesse). Bump de protocolo e delta: próximo passo.

## Teto honesto / bancada do Claude e servidor dedicado

- Sem teste entre casas não dá para afirmar "igual iRacing". Falta: teste real
  2+ casas, orientação interpolada entre snapshots, atraso por faixa de interesse,
  fluxo completo de espectador (entrada sem carro, câmera/relay, limite), troca de
  piloto completa no protocolo (roster, pedido/aceite, mala/estado, tempo ao
  volante, reconexão por equipe), grid/box/largada de 100 validados, CPU de
  100 bots físicos no servidor, NAT traversal/TURN, matchmaking, anti-cheat além
  do fiscal atual, autoridade completa de contato/rollback de input.
- 100 carros humanos com servidor arbitrando é plausível em banda com interesse;
  100 bots com física completa no servidor é outra conta e precisa medição.

## Fontes

- Snapshot interpolation e jitter: https://gafferongames.com/post/snapshot_interpolation/
- Snapshot compression: https://gafferongames.com/post/snapshot_compression/
- Interpolação/extrapolação (Unity Netcode): https://docs.unity3d.com/Packages/com.unity.netcode@1.3/manual/interpolation.html
- Interest management/relevancy: https://calculator-toolbox.com/apps/learn/game-networking/interest-management/
- Unreal Replication Graph (escala de clientes): https://www.unrealengine.com/tech-blog/replication-graph-overview-and-proper-replication-methods
- Troca de piloto iRacing (timer, fair share, conexões por equipe): https://solox.gg/iracing-daytona-24h-guide/
- Troca de piloto LMU: https://solox.gg/le-mans-ultimate-driver-swaps-guide/
- Papéis driver/engineer/manager LMU: https://traxion.gg/le-mans-ultimate-new-lmgt3s-lusail-and-much-requested-features-release-next-week/
- Escala via splits no LMU: https://www.overtake.gg/news/lmu-qatar-6-hours-over-5-800-drivers-compete-in-first-online-driver-swap-race.3479/
