# Clima da região das pistas gaúchas e meteorologia real no jogo

Pesquisa de 29/12/2026 para o Eckert Motorsport Simulator (branch 0.6.1.2).
Só pesquisa e proposta: nada aqui está implementado.

Pedido do Raphael, nas palavras dele:

> "Análise de dados climáticos da região. Como vem a chuva, horário provável,
> volumes por hora. Tudo que for relevante. Buscar alguma forma de conectar
> com meteorologia real".
>
> "Meteorologia local gera a chuva chegando ou já presente baseado em satélite
> e radar, mas após isso o jogo baseado nos padrões observados vai direcionar
> pela engine".

Desenho em duas fases, que é o fio deste documento:

1. **Semeadura (antes da sessão):** a meteorologia real/local — API, radar,
   satélite — define o estado inicial: chuva já sobre a pista, ou célula
   chegando (distância, direção, velocidade de deslocamento).
2. **Evolução (durante a corrida):** a engine direciona sozinha, pelos padrões
   climáticos observados da região (seção 6). Sem polling, sem depender de
   rede ao vivo; se a rede cair, a corrida nem percebe.

**(E)** = estimativa/ordem de grandeza onde não há dado medido na fonte.
Cada fonte citada diz o que sustenta e o que não sustenta (seção 8).

## 1. As três pistas

Coordenadas de listagem de lugar (não levantamento oficial), boas o bastante
para grade de modelo de tempo (célula de km) e para tile de radar:

| Pista | Município | Lat | Lon | Altitude | Referência climática |
|---|---|---|---|---|---|
| Tarumã | Viamão/RS | -30.0504 | -51.0149 | baixa, ~30–60 m (E) | Porto Alegre (INMET), ~15 km |
| Velopark | Nova Santa Rita/RS | -29.8222 | -51.3200 | baixa, vale do Jacuí (E) | Porto Alegre (INMET), ~25 km |
| Guaporé | Guaporé/RS | -28.8453 | -51.8531 | cidade a 478 m | Serra: mais fria e mais chuvosa que POA |

Tarumã e Velopark estão na Depressão Central / Grande Porto Alegre: o clima
de Porto Alegre é o proxy direto. Guaporé fica na borda da Serra Gaúcha, a
478 m no centro do município (picos acima de 700 m): em média ~2 °C mais fria
e com bem mais chuva anual que a capital (seção 2.2). Não usar os números de
POA para Guaporé sem esse desconto.

## 2. Sazonalidade: temperatura, chuva, umidade

Clima subtropical úmido (Cfa), quatro estações marcadas na temperatura e
**chuva bem distribuída o ano todo, sem estação seca**. É o ponto mais
importante para o jogo: em qualquer mês chove; o que muda é o *tipo* de chuva
(seção 3), não a existência dela.

### 2.1 Porto Alegre — normais INMET 1991–2020 (proxy Tarumã/Velopark)

| Mês | Máx. média °C | Mín. média °C | Chuva mm | Dias ≥1 mm | Umidade % | Insolação h |
|---|---|---|---|---|---|---|
| Jan | 31,0 | 20,7 | 120,7 | 9 | 73 | 237,6 |
| Fev | 30,5 | 20,7 | 110,8 | 9 | 74,9 | 206,9 |
| Mar | 29,2 | 19,5 | 103,3 | 9 | 75,7 | 206,5 |
| Abr | 26,4 | 16,8 | 114,4 | 9 | 77,8 | 167,1 |
| Mai | 22,6 | 13,6 | 112,8 | 8 | 81,5 | 144,0 |
| Jun | 20,3 | 11,3 | 130,4 | 9 | 82,8 | 119,1 |
| Jul | 19,7 | 10,4 | 163,5 | 9 | 81,3 | 133,7 |
| Ago | 21,8 | 11,6 | 120,1 | 9 | 78,2 | 150,1 |
| Set | 22,8 | 13,3 | 147,8 | 10 | 77,4 | 149,6 |
| Out | 25,2 | 15,7 | 153,2 | 10 | 76,0 | 176,2 |
| Nov | 27,7 | 17,2 | 105,5 | 8 | 72,1 | 223,7 |
| Dez | 30,0 | 19,4 | 112,1 | 9 | 71,4 | 238,5 |
| **Ano** | **25,6** | **15,9** | **1.494,6** | **108** | **76,8** | **2.153** |

Fonte: normais climatológicas INMET 1991–2020, estação Porto Alegre (Jardim
Botânico), reproduzidas na tabela climática da Wikipédia e conferidas em
segunda fonte com os mesmos valores. Recordes da série longa: máxima 40,7 °C,
mínima −1,9 °C — ou seja, geada é rara na capital, calor de 38–40 °C acontece
quase todo verão.

Leitura para o jogo:

- **~9 dias de chuva por mês, todo mês** (108/ano): probabilidade de um dia
  qualquer ser chuvoso ≈ 30%. Chuva média por dia chuvoso ≈ 120/9 ≈ **13 mm**
  (conta nossa sobre a normal).
- Meses mais chuvosos: **julho (163,5 mm), outubro (153,2) e setembro
  (147,8)** — fim de inverno/primavera, chuva de sistema grande (frente,
  ciclone), não pancada de verão. Março é o menos chuvoso (103,3 mm), e mesmo
  assim passa de 100 mm.
- Umidade média alta sempre: 71–75% no verão, **acima de 80% em maio–julho**.
  Pista seca de manhã cedo no inverno demora a secar; sereno/orvalho é regra,
  não exceção (seção 5).
- Amplitude térmica diária ~10 °C no verão, ~9 °C no inverno.

### 2.2 Guaporé — modelo CHELSA 1981–2010 (não é estação INMET)

Não há normal INMET pública localizada para Guaporé nesta pesquisa; os
números abaixo são de grade modelada (CHELSA V2.1, 1981–2010), sem estação
NOAA a menos de 25 km para conferir. Servem como ordem de grandeza e para o
contraste com POA, não como medição.

| | Jan | Abr | Jul | Out | Ano |
|---|---|---|---|---|---|
| Máx. média °C | 27,9 | 23,4 | 17,4 | 23,3 | 22,9 |
| Mín. média °C | 17,4 | 13,6 | 8,1 | 12,9 | 13,0 |
| Chuva mm | 165 | 147 | 171 | 193 | **1.868** |

Segunda fonte modelada (Weather Spark, reanálise) dá o mesmo desenho:
máxima de janeiro 29 °C, mínima de julho 8 °C, outubro o mês mais chuvoso
(~173 mm), março o menos (~107 mm), fevereiro com mais dias de precipitação
(14,1 dias ≥1 mm). Embrapa (1999) cita 1.686 mm/ano para Guaporé. Faixa
honesta: **1.700–1.900 mm/ano (E)**, contra 1.495 mm de POA.

Leitura para o jogo: Guaporé chove mais, em mais dias (fevereiro ~14 dias
contra 9 em POA), é ~3 °C mais fria nas mínimas de inverno (geada comum,
neve ocasional segundo a descrição do município) e tem névoa matinal de
inverno frequente. Sessão de inverno de manhã em Guaporé: frio, úmido,
neblina — é o cenário típico, não o exótico.

### 2.3 Temperatura/umidade típicas por estação (POA; Guaporé −2 a −3 °C)

| Estação | Tarde típica | Madrugada típica | Umidade média | Caráter |
|---|---|---|---|---|
| Verão (dez–fev) | 30–33 °C, picos 38–40 | 20–22 °C | 71–75% (abafado) | calor + pancada de tarde |
| Outono (mar–mai) | 23–29 → 20–23 °C | 19 → 13 °C | 76–82% | frentes voltam, nevoeiro começa |
| Inverno (jun–ago) | 18–22 °C | 8–12 °C, geada rara em POA | 78–83% | frente + minuano, céu limpo frio |
| Primavera (set–nov) | 23–28 °C | 13–17 °C | 72–77% | meses mais chuvosos, temporais severos |

## 3. Como vem a chuva

Dois regimes, com transição clara no calendário (MetSul descreve exatamente
essa divisão para RS/SC):

### 3.1 Chuva de sistema grande — frente fria, ciclone, baixa pressão

- **Quando:** o ano todo, mas é o regime dominante de **abril a novembro**;
  no verão continua existindo, menos frequente.
- **Como vem:** vento norte/noroeste quente e abafado antes (o "abafamento"
  pré-frontal), nebulosidade engrossando, linha de instabilidade com
  temporais na passagem da frente, depois chuva estratiforme contínua por
  horas, e atrás dela o ar polar com vento sul/sudoeste (minuano, seção 4).
- **Horário:** qualquer um — frente não tem hora marcada; chega de madrugada,
  de manhã, à noite. Para o jogo: neste regime, o relógio da sessão **não**
  deve enviesar o início da chuva.
- **Duração:** chuva contínua de 3 a 12 h (E) num episódio típico; sistema
  travado (frente estacionária, ciclone lento) pode chover 1–3 dias.
- **Intensidade:** moderada e persistente, tipicamente 2–10 mm/h, com
  embutidos fortes de 10–30 mm/h na linha frontal (E, coerente com a
  classificação da seção 3.3).
- **Ciclone extratropical** perto da costa: o episódio mais violento do
  regime — temporais severos, granizo, rajadas de 90–100+ km/h e acumulados
  de 100–200 mm em poucos dias (exemplo corrente: previsão de 30/12/2026 com
  >120 mm num dia no oeste gaúcho e rajadas >90 km/h). Para o jogo é evento
  raro de cauda, não o padrão.
- **Primavera (set–nov)** é a estação de tempo severo organizado no RS:
  combinação de ar quente úmido de norte (jato de baixos níveis) com frente
  chegando gera linhas de temporal, granizo e vendaval — e são os meses mais
  chuvosos em POA. Temporal de primavera vem em linha (dezenas de km), não
  em célula isolada.

### 3.2 Chuva convectiva — pancada de verão

- **Quando:** principalmente **novembro a março, pico em janeiro** (MetSul).
  Fora disso, convecção diurna é fraca porque o aquecimento não basta.
- **Como vem:** manhã de sol e calor, cumulus crescendo no começo da tarde,
  célula isolada de poucos km com chuva forte e curta, às vezes granizo e
  rajada de saída (vento que sai da célula), e o céu abre de novo. Pode
  chover numa parte da cidade e fazer sol a poucos km — é o regime em que
  "chove numa curva e não na outra" é literal.
- **Horário provável:** **tarde para o início da noite**. Fontes gerais de
  convecção de verão no Brasil apontam 14h–18h/19h; MetSul diz "da tarde
  para a noite" para o RS. Pico prático para o jogo: **15h–18h (E)**.
  Manhã de verão com pancada convectiva é improvável; se chove de manhã no
  verão, quase sempre é sistema grande (3.1).
- **Duração da célula:** 30 min a 2 h de vida; chuva forte sobre um ponto por
  15–45 min (E).
- **Intensidade:** a mais alta dos regimes — pancada forte despeja
  **50–80 mm em uma hora** em casos intensos (fonte geral Brasil); MetSul
  registra precedentes de chover em meia hora/uma hora o equivalente a meio
  mês ou um mês de chuva no RS. Típico de pancada comum: 10–30 mm/h no pico
  (E).
- **Previsibilidade:** sabe-se que vai haver pancadas na região, não onde.
  Para a semeadura (seção 7), isso significa: radar mostra a célula que já
  existe; célula que ainda não nasceu não aparece em fonte nenhuma — quem a
  cria é a engine, pelo padrão de horário.

### 3.3 Volumes por hora — régua e o que é típico

Classificação de intensidade atribuída ao INMET (citada por várias fontes;
não localizada a página primária do INMET nesta pesquisa):

| Intensidade | mm/h | Na pista (leitura nossa) |
|---|---|---|
| Fraca | < 2,5 | garoa/chuva fina, pista úmida, spray leve |
| Moderada | 2,5–10 | poças, spray, pneu de chuva |
| Forte | 10–50 | enxurrada, visibilidade baixa |
| Violenta | > 50 | alagamento rápido, bandeira vermelha na vida real |

Avisos INMET: amarelo 20–30 mm/h (ou até 50 mm/dia), laranja 30–60 mm/h
(50–100 mm/dia), vermelho >60 mm/h (>100 mm/dia).

Volumes típicos por tipo de episódio (síntese; E onde indicado):

| Episódio | mm/h típico | Duração sobre a pista | Acumulado |
|---|---|---|---|
| Garoa/neblina com garoa | 0,2–2 | horas | 1–5 mm |
| Chuva frontal contínua | 2–10 | 3–12 h (E) | 10–50 mm |
| Linha de temporal (frente/primavera) | 20–60 no pico (E) | 20–60 min | 10–40 mm |
| Pancada convectiva de verão | 10–30, picos 50–80 | 15–45 min | 5–30 mm |
| Ciclone / sistema travado | 5–20 sustentado, picos >30 (E) | 1–3 dias | 100–250 mm |

Conferência com a normal: dia chuvoso médio em POA ≈ 13 mm — bate com chuva
frontal moderada por algumas horas, ou uma pancada boa. Dia de 50+ mm já é
evento forte (faixa laranja); 100+ mm/dia é extremo.

**Extremo de referência (não é padrão, é teto histórico):** abril–maio/2024.
Porto Alegre teve 539,9–564,8 mm em maio/2024 (fontes divergem no decimal;
ambas: maior mês da série, normal de maio = 112,8 mm), 690,3 mm de 27/4 a
31/5; Santa Maria 213,6 mm em 24 h; Caxias do Sul 266,2 mm num dia. Serve
para calibrar o teto do que a engine jamais deveria gerar sozinha: sessão de
corrida não é enchente histórica.

### 3.4 Comparação com o que a engine já faz

Lido de `native/src/pista/clima.h` (só leitura): `chuva_tipo` usa base de
1,4 mm/h (GAROA), 7 (CHUVA), 22 (TEMPORAL), 75 (TORRENCIAL); pancada isolada
nasce com pico de 8–68 mm/h, linha de temporal com 25–75 mm/h, núcleo de
2,5–6 km de raio. Isso já está dentro das faixas reais acima: garoa e chuva
contínua no ponto, temporal/pancada com pico forte-violento, torrencial como
cauda rara. O ajuste fino que a pesquisa sugere é de **frequência e horário**
(quando cada tipo pode nascer), não de intensidade.

## 4. Vento

- **Predominante no tempo firme:** leste/sudeste, fraco a moderado. Grade
  modelada (CHELSA) para POA: média de ~3,6–3,7 m/s (13 km/h) no verão,
  ~2,6 m/s (9 km/h) no inverno. Boletins da Defesa Civil de POA em dias
  comuns citam média de 10–20 km/h de L/SE com rajadas de 30–45 km/h.
- **Pré-frontal:** norte/noroeste, quente, pode soprar forte (média
  15–25 km/h, rajadas 40–65 km/h nos boletins). É o vento que traz a frente —
  e o que empurra a linha de chuva sobre a pista vinda de oeste/noroeste (E:
  direção de deslocamento típica de sistema frontal no RS é de O/SO para
  L/NE).
- **Minuano (pós-frontal):** vento frio e seco do quadrante sul (fontes
  divergem entre sudeste e sudoeste; na prática varia com a posição do
  ciclone/alta polar — registrar como **S a SO** para o jogo), típico de
  outono/inverno, logo após a passagem da frente fria. Rajadas de
  **40–60 km/h, às vezes >80 km/h**; duração de ~2 dias (algumas fontes
  2–4). Traz céu limpo, ar seco (umidade pode cair abaixo de 40%), queda
  brusca de sensação térmica e prepara geada na madrugada seguinte. Para o
  jogo: dia de minuano = seco, frio, vento forte e constante de sul — o
  oposto do dia de chuva, e é assim que ele deve entrar na cadeia de
  transições (depois da chuva, não antes).
- **Rajadas em temporal:** 60–100+ km/h nos episódios severos (avisos
  laranja/vermelho do INMET associam 61–99 e >100 km/h). Na sessão, rajada
  dessa ordem só junto de temporal/ciclone, nunca em dia limpo.
- **Vento que desloca a chuva (steering):** a célula anda com o vento de
  altitude (camada ~700–500 hPa), em geral mais forte que o de superfície e
  frequentemente de oeste/noroeste nos episódios frontais, mesmo com vento
  de superfície de outro quadrante (E). A engine já separa os dois:
  `ux()/uy()` = vento de cima que empurra as pancadas, oposto a `vdir`, com
  módulo `5 + 1,6·vbase` m/s. Para semeadura com dado real, o vento de
  altitude vem da API (seção 7.2).

## 5. Nevoeiro, sereno, geada

- **Nevoeiro em POA:** estudo com 21 anos de dados horários do aeroporto
  Salgado Filho (REDEMET): maior risco de **maio a julho**, ~30 h/mês com
  visibilidade ≤1.000 m e >50 h/mês entre 2.000–8.000 m, concentrado entre
  **5h e 8h**. Predominam nevoeiro de radiação (noite limpa, vento calmo,
  resfriamento) e de advecção sobre o Guaíba/lagoas. MetSul: dias de
  nevoeiro são muito comuns do meio do outono ao inverno na região
  metropolitana; episódio denso derruba a visibilidade a 100 m no aeroporto
  e molha o chão como garoa.
- **Guaporé:** névoa matinal de inverno descrita como comum, umidade alta,
  geada comum e neve ocasional (descrição do município). Serra + vale =
  nevoeiro de vale mais persistente que na capital (E).
- **Sereno/orvalho:** com umidade média de 71–83% e noites de céu limpo,
  orvalho forte é o normal de outono/inverno; pista amanhece úmida mesmo sem
  chuva, e seca depois que o sol pega (E: 1–3 h após o nascer do sol,
  dependendo de nuvem/vento).
- Para o jogo: sessão começando 6h–9h entre maio e julho tem chance real de
  largar com neblina/sereno e pista úmida que seca — cenário regional
  autêntico, sobretudo em Guaporé. Nevoeiro ao meio-dia ou no verão é o
  improvável (exceto advecção sobre a lagoa, raro e costeiro).

## 6. Tabela de padrões regionais para a engine evoluir

É a fase 2 do desenho: depois da semeadura, a engine anda sozinha por estes
padrões. Pesos/durações são proposta calibrada nas seções 2–5 sobre a cadeia
que já existe em `clima.h` (`fica()`: cada tipo fica 6–35 min; transições
entre vizinhos com mistura de 3–10 min). **Todos os pesos são (E)** — a
pesquisa sustenta o desenho qualitativo e as faixas, não probabilidades
medidas por tipo de tempo.

### 6.1 Regimes (o "personagem" da sessão, sorteado ou semeado)

| Regime | Meses | Horário de nascimento | Chuva | Vento | Duração do episódio |
|---|---|---|---|---|---|
| Convectivo de verão | nov–mar | célula nasce 14h–19h, pico 15h–18h | pancada isolada 10–30, pico até 50–80 mm/h | fraco L/SE; rajada de saída na célula | célula 0,5–2 h; tarde toda pode gerar 1–3 células |
| Frontal comum | ano todo, domina abr–nov | qualquer hora | contínua 2–10 mm/h, linha forte na passagem | N/NO antes → S/SO depois | 3–12 h (na sessão: entra, fica, abre) |
| Temporal de primavera | set–nov (e frentes fortes) | qualquer hora, pior à tarde/noite (E) | linha 20–60 mm/h, granizo possível | rajadas 60–100 km/h | linha passa em 20–60 min, chuva fraca atrás por horas |
| Pós-frontal / minuano | abr–set | após a chuva | seco | S/SO forte e constante, rajada 40–60 | 1–2 dias (na sessão: seco frio ventoso) |
| Nevoeiro/sereno | mai–jul (Guaporé: abr–ago, E) | 5h–8h, dissipa até ~10h | garoa 0,2–2 mm/h ou só umidade | calmo (<5 m/s) | manhã; pista seca ao longo da sessão |
| Ciclone (raro) | ano todo | qualquer hora | sustentada 5–20, picos >30 mm/h | rajadas 80–100+ km/h | dia inteiro ou mais — cauda, peso mínimo |

### 6.2 Transições sugeridas (por regime, não uma cadeia única)

A cadeia atual mistura tudo numa tabela só; a proposta é a tabela depender do
regime/mês/hora da sessão. Exemplos de leitura (pesos E):

- **Verão, tarde:** LIMPO/PARCIAL → (prob. crescente depois das 14h)
  PANCADAS → PARCIAL/LIMPO. CHUVA contínua longa é improvável sem frente;
  TEMPORAL só como célula forte, curta. Manhã de verão: PANCADAS quase não
  nasce.
- **Frontal:** NUBLADO → GAROA/CHUVA → (linha) TEMPORAL curto → CHUVA →
  NUBLADO → PARCIAL com vento virando para sul e temperatura caindo
  (minuano). A queda de temperatura e a virada do vento são a assinatura —
  a engine já anda `base_alvo_`/`vbase_alvo_` a cada troca; falta amarrar a
  direção à sequência N/NO → S/SO.
- **Pós-frontal:** LIMPO/PARCIAL frio e ventoso não volta para chuva na
  mesma sessão, salvo nova frente (horas depois). Geada/sereno na madrugada
  seguinte.
- **Nevoeiro de manhã:** GAROA/neblina → PARCIAL → LIMPO ao longo da manhã,
  pista secando; não vira TEMPORAL.
- **Temperatura:** alvo por mês/hora a partir da normal (seção 2), com queda
  de 3–8 °C atrás da frente (E) e pico às ~15h (a engine já modela o ciclo
  diário em `alvo_ar()`).
- **Umidade:** base 0,7–0,85 na região (não 0,5); sobe a >0,9 com chuva/
  nevoeiro, cai a <0,5 no minuano (E).

### 6.3 Intensidade por tipo (manter a atual, com teto regional)

| Tipo na engine | mm/h hoje | Faixa regional | Veredito |
|---|---|---|---|
| GAROA | 1,4 | 0,2–2,5 | ok |
| CHUVA | 7 | 2–10 contínua | ok |
| PANCADAS (pico da célula) | 8–68 | 10–30 típico, 50–80 extremo | ok; pico >50 deve ser raro (hoje a distribuição quadrática já ajuda) |
| TEMPORAL (linha) | 25–75 | 20–60 | ok, teto um pouco alto (E) |
| TORRENCIAL | 75 | >50 violento | só como cauda de ciclone/temporal severo; peso atual de 2% no sorteio inicial é alto para a região (E: <0,5% das sessões) |

Sorteio inicial sem meteorologia real (modo ALEATORIO/offline): os pesos
atuais (LIMPO 25%, PARCIAL 25%, NUBLADO 15%, GAROA 8%, CHUVA 12%, TEMPORAL
5%, TORRENCIAL 2%, PANCADAS 8%) somam 35% de tempo molhado — perto dos ~30%
de dias com chuva da normal. Ajuste sugerido (E): peso depende de mês/hora
(pancada só à tarde de verão; garoa/nevoeiro só de manhã de inverno;
torrencial quase zero).

## 7. Conectar com meteorologia real: semeadura

### 7.1 Fontes e acessibilidade real (verificado nesta pesquisa)

| Fonte | O que dá | Chave/cadastro | Formato | Serve para semear? |
|---|---|---|---|---|
| **Open-Meteo Forecast API** | current + hourly até 16 dias: temperatura, precipitação mm/h, prob. de chuva, vento/rajada/direção, nuvem, umidade, código de tempo | **sem chave** no uso não comercial (limite 10.000 chamadas/dia, 5.000/h, 600/min; dados CC BY 4.0, exige atribuição) | JSON via GET | **Sim — fonte principal.** Estado atual + próximas horas na coordenada da pista |
| **RainViewer Weather Maps API** | mosaico global de radar: frames das últimas 2 h a cada 10 min, tiles PNG (zoom máx. 7) | **sem chave** no tier público (uso pessoal/educacional/pequena comunidade; comercial exige acordo) | JSON (manifesto) + PNG | **Sim — é o radar acessível.** Dá célula chegando/já presente e vetor de deslocamento |
| REDEMET/DECEA (portal) | radar (Santiago, Canguçu etc.), satélite GOES, METAR/TAF | portal livre sem cadastro p/ maioria dos produtos; **API exige `api_key` solicitada ao DECEA** | web; API JSON/imagem | Radar oficial do RS, mas API com chave e termos restritivos de uso das imagens — não é caminho sem fricção para jogo distribuído |
| INPE/CPTEC DSAT/DSA | imagens GOES (visível/IR/vapor), produtos derivados | gratuito, acesso web imediato | imagem/tile, dados binários | Satélite mostra nuvem, não taxa de chuva; pesado de processar. Útil como confirmação visual, não como semente numérica |
| CPTEC/INPE (serviço XML / BrasilAPI) | previsão diária por município (condição, mín/máx, UV), METAR de aeroporto | aberto, sem chave | XML/JSON | Diário demais: sem mm/h, sem célula. Não semeia chuva |
| Cemaden (mapa interativo) | pluviômetros, radares da rede, satélite | web pública | mapa web | Sem API pública documentada localizada; não contar |
| INMET (avisos) | avisos de tempo severo por área | web pública | página/JSON de aviso | Contexto ("hoje tem alerta laranja"), não estado da pista |
| Open-Meteo Archive (ERA5) | histórico horário desde 1940 (reanálise, grade ~0,25°) | sem chave, mesmos limites | JSON | Não é tempo real; serve p/ calibrar pesos da seção 6 com décadas de dado da coordenada exata |

Cobertura de radar no RS: os radares que enxergam as três pistas são os da
REDEMET (Santiago e Canguçu, no sul/oeste do estado) e, desde set/2024, o
radar banda C de Porto Alegre (Morro da Polícia, operado pela Climatempo
para a Defesa Civil estadual; rede estadual em expansão — Alegrete montado
no fim de 2026, Soledade e Pelotas a caminho). O mosaico do RainViewer agrega
radares de terceiros (no Brasil, em grande parte REDEMET/Cemaden); **se o
radar de POA entra no mosaico e qual a qualidade sobre Guaporé (borda de
cobertura, serra) não foi verificado (E)** — a própria API publica máscara
de cobertura, que a implementação deve consultar antes de confiar no tile.
Tile zoom 7 ≈ 1 km/pixel na latitude das pistas (E): resolve célula de
pancada (5–12 km) e linha frontal, não resolve detalhe de curva — e nem
precisa, porque quem detalha é a engine.

### 7.2 Open-Meteo: endpoint e variáveis

```
GET https://api.open-meteo.com/v1/forecast
  ?latitude=-30.0504&longitude=-51.0149        (Tarumã; trocar por pista)
  &current=temperature_2m,relative_humidity_2m,precipitation,weather_code,
           cloud_cover,wind_speed_10m,wind_direction_10m,wind_gusts_10m
  &hourly=temperature_2m,relative_humidity_2m,precipitation,
          precipitation_probability,cloud_cover,wind_speed_10m,
          wind_direction_10m,wind_gusts_10m,weather_code
  &forecast_days=2&timezone=America%2FSao_Paulo
```

- `precipitation` hourly = soma da hora anterior, em mm — é o mm/h médio da
  hora, não o pico instantâneo. Pancada de 15 min a 40 mm/h aparece como
  ~10 mm na hora. Mapear com isso em mente (seção 7.4).
- Vento de altitude para deslocamento da célula: a API também expõe vento em
  níveis de pressão/alturas (ex. `wind_speed_80m`, `wind_direction_80m` e
  níveis hPa nas variantes de modelo). Proposta: pedir 850/700 hPa quando
  disponível e usar como `ux/uy` inicial; se não vier, estimar do vento de
  superfície (módulo ×1,5–2, direção rodada ~20–30° — E).
- `weather_code` (WMO) distingue garoa/chuva/pancada/trovoada — ajuda a
  escolher o regime da seção 6.1 (código de trovoada + tarde de verão =
  convectivo; chuva contínua + vento virando = frontal).
- Limites e licença: sem chave só para uso **não comercial**; jogo gratuito
  MIT se enquadra; se um dia houver venda/ads, precisa plano comercial
  (endpoint `customer-api` com chave) ou auto-hospedar (servidor é AGPLv3).
  Atribuição "Weather data by Open-Meteo.com" (CC BY 4.0) na tela de clima/
  créditos. Sem garantia de disponibilidade no tier grátis — mais um motivo
  para a fase 2 não depender dele.

### 7.3 RainViewer: radar sem chave

```
GET https://api.rainviewer.com/public/weather-maps.json
→ { host, radar: { past: [ {time, path}, ... 13 frames / 2 h ], nowcast: [] } }
Tile: {host}{path}/512/{z}/{x}/{y}/{color}/{options}.png   (z ≤ 7)
```

Uso proposto na semeadura (uma vez, na abertura da sessão):

1. Baixar o manifesto e os tiles zoom 7 que cobrem ~100×100 km em volta da
   pista, dos últimos 3–4 frames (30–40 min).
2. Decodificar a cor do tile para refletividade aproximada (esquema de cor
   documentado) e daí taxa de chuva pela relação Z–R clássica
   Z = 200·R^1,6 (E: relação genérica, erro fácil de fator 2 — basta para
   classificar fraca/moderada/forte).
3. Achar as manchas de chuva no raio de ~60 km: centroide, raio, pico
   estimado de cada célula/linha.
4. Vetor de deslocamento: deslocamento do centroide entre frames ÷ tempo;
   conferir com o vento de altitude do Open-Meteo e fundir os dois (radar
   manda na direção da célula que existe; vento de altitude é o reserva).
5. Entregar para a engine como células semeadas (7.4). Depois disso, rede
   desligada para o clima: sem polling durante a corrida.

Se o tile vier vazio/sem cobertura: ou não chove na região, ou não há radar
— distinguir pela máscara de cobertura e pelo Open-Meteo (precipitation/
weather_code). Na dúvida, vale o Open-Meteo; radar vazio nunca deve apagar
chuva que a API indica, nem vice-versa sem critério.

### 7.4 Como semear as pancadas da engine

Estado atual de `clima.h` (leitura): `Pancada {x, y, r, pico, id, vida,
larga}` em metros no mapa da pista; células andam com `ux()/uy()` (vento de
cima); `nasce()` cria a célula a barlavento a uma distância tal que ela
chega em `chega` segundos, com `r` de 2,5–6 km, `larga` 1–2,2 (pancada) ou
4–8 (linha de temporal), pico 8–68 mm/h (pancada) ou 25–75 (linha), vida =
chegada + travessia + 600 s; `onde()` já semeia duas células em PANCADAS/
TEMPORAL (uma a ~1–5 min, outra a ~50–80 min). Ou seja: **a engine já sabe
receber "célula chegando daqui a X minutos"** — a semeadura é alimentar esse
mecanismo com dado real em vez de sorteio. Proposta (não implementada):

| Dado real | Vira na engine |
|---|---|
| Chuva já sobre a pista (radar/Open-Meteo) | tipo inicial GAROA/CHUVA/TEMPORAL conforme mm/h (tabela abaixo); célula semeada com centro sobre a pista (`chega ≈ 0`, `id` já no meio da vida) e pista já molhada no Piso |
| Célula a D km, deslocando a V km/h rumo à pista | `Pancada` a barlavento com `chega = D/V` (descontado o raio), `r` e `pico` do radar, `larga` pela forma da mancha (redonda = pancada; alongada = linha) |
| Linha frontal a caminho | célula `larga` 4–8 + tipo destino CHUVA atrás dela (chuva contínua depois da linha) |
| Sem chuva no radar, mas prob. alta/tarde de verão | regime convectivo armado: primeira célula nasce pelo padrão de horário (14h–19h), não pelo radar |
| `temperature_2m` / umidade / nuvem | `base`, umidade inicial, `nuvem` inicial |
| `wind_speed/direction_10m` + rajada | `vbase` (m/s) e `vdir` (converter: API dá direção **de onde vem**, em graus; `vdir` interno é radiano no mapa x=leste/y=norte — mesma convenção de `rumo()`); rajada calibra a amplitude de `raj_` |
| Vento 850/700 hPa ou vetor do radar | `ux/uy` iniciais (hoje derivados de `vdir`/`vbase`; semeadura pediria campo próprio ou ajuste da fórmula) |
| `weather_code` de trovoada/granizo | regime temporal; granizo como flag visual/sonora futura (E) |

Mapeamento mm/h (média horária da API) → intensidade da sessão:

| precipitation (mm na hora) | Leitura | Tipo inicial |
|---|---|---|
| 0 | seco (conferir radar p/ célula chegando) | LIMPO/PARCIAL/NUBLADO por `cloud_cover` |
| 0,1–1 | garoa/chuva fraca ou pancada perto | GAROA ou PANCADAS armada |
| 1–5 | chuva moderada ou pancada sobre a pista | CHUVA fraca / PANCADAS |
| 5–15 | chuva forte ou pancada intensa | CHUVA / TEMPORAL |
| >15 | episódio severo | TEMPORAL; TORRENCIAL só com radar confirmando núcleo >50 mm/h |

Radar manda no pico instantâneo da célula; API manda no estado médio. Os
dois juntos evitam os dois erros clássicos: API diz 0 porque a pancada ainda
não chegou na coordenada (radar vê ela a 20 km), e radar mostra célula que
vai passar ao lado (vetor de deslocamento resolve).

### 7.5 Desenho de integração (proposta, outra etapa)

1. **Na abertura da sessão** (menu/escolha de pista, fora do loop de
   corrida): thread assíncrona busca Open-Meteo (1 chamada) e, se o modo
   "meteorologia real" estiver ligado, manifesto+tiles do RainViewer.
   Timeout curto (3–5 s); a sessão não espera a rede para abrir — começa com
   o procedural e, se o dado chegar antes da largada, semeia; se não
   chegar, segue procedural.
2. **Cache em disco** por pista: última resposta com timestamp; validade
   ~30–60 min para current/radar, ~3 h para hourly. Reabrir sessão na mesma
   pista não refaz chamada. Cache velho (>6 h) só serve como último recurso
   rotulado, nunca como "tempo real".
3. **Fallback offline total:** sem rede, sem cache ou fonte fora do ar →
   clima dinâmico procedural atual (ALEATORIO com pesos por mês/hora da
   seção 6.3). Nenhum erro visível, nenhuma tela de espera.
4. **Durante a corrida:** zero rede. A evolução é da engine (seção 6). Se a
   sessão for muito longa (endurance), no máximo re-semear num pit stop/
   pausa — e mesmo isso é opcional (E: provavelmente desnecessário).
5. **Determinismo/multiplayer:** a semente da sessão (células semeadas +
   regime + vento) viaja como dado da sessão, igual ao `semente()` atual —
   todos os clientes evoluem o mesmo céu sem cada um consultar a API.
6. **Privacidade/licença:** só vão coordenadas fixas das pistas (nada do
   jogador); atribuição Open-Meteo (CC BY 4.0) e RainViewer na tela de
   clima/créditos; uso não comercial enquanto o jogo for gratuito.
7. **Rótulo honesto na UI:** "tempo real de Tarumã agora" só quando a
   semeadura veio de dado fresco; "baseado no tempo real, evoluindo no jogo"
   depois da largada — porque é exatamente isso que acontece.

## 8. Fontes: o que cada uma sustenta e o que não sustenta

- **Normais INMET 1991–2020 via tabela climática da Wikipédia (Porto
  Alegre)** — sustenta médias mensais de temperatura/chuva/umidade/dias de
  chuva e recordes. Não sustenta: horário da chuva, mm/h, vento, nem
  Guaporé/Velopark/Tarumã diretamente (proxy declarado).
  https://pt.wikipedia.org/wiki/Predefini%C3%A7%C3%A3o:Tabela_clim%C3%A1tica_de_Porto_Alegre
- **MetSul Meteorologia** (artigos de regime de chuva de verão no RS) —
  sustenta a divisão convectivo (nov–mar, tarde/noite, pico em janeiro) vs
  sistema grande (abr–nov), pancada localizada forte com volumes de meio
  mês em <1 h, e o caráter do nevoeiro regional. É fonte jornalística
  especializada, não série de dados.
  https://metsul.com/calor-vai-inaugurar-a-temporada-de-chuva-de-verao/
  https://metsul.com/dinamica-da-atmosfera-e-de-verao-no-rio-grande-do-sul/
  https://metsul.com/por-que-o-maior-nevoeiro-do-ano-foi-tao-intenso/
- **Estudo de nevoeiro no Salgado Filho (Rev. Bras. de Meteorologia, dados
  REDEMET 2003–2024)** — sustenta maio–julho, 5h–8h, ~30 h/mês ≤1.000 m.
  Aeroporto ≠ pista, mas é a melhor série horária da região.
  http://www.scielo.br/j/rbmet/a/XScRvfzxksNdNZLTtmN4jMk/?format=pdf&lang=en&ilang=en
- **CHELSA/ClimaClue e Weather Spark (Guaporé, POA)** — grade modelada;
  sustenta contraste e ordem de grandeza (Guaporé mais fria/chuvosa, vento
  médio), não valores de estação.
  https://climaclue.com/climate/brazil/guapore/
  https://pt.weatherspark.com/y/29715/Clima-caracter%C3%ADstico-em-Guapor%C3%A9-Rio-Grande-do-Sul-Brasil-durante-o-ano
- **Classificação mm/h atribuída ao INMET** (via fontes secundárias
  convergentes) — sustenta a régua fraca/moderada/forte/violenta e faixas de
  aviso; página primária do INMET não localizada nesta pesquisa.
  https://climabr.com/guias/milimetros-de-chuva/
- **Minuano (Wikipédia e guias)** — sustenta direção do quadrante sul,
  rajadas 40–60 (>80) km/h, ~2 dias, pós-frontal de outono/inverno. Direção
  exata (SE vs SO) diverge entre fontes — tratado como S–SO.
  https://pt.wikipedia.org/wiki/Minuano_(vento)
- **Enchente de 2024 (MetSul/INMET citados)** — sustenta os extremos
  históricos citados como teto. Não é padrão de sessão.
  https://metsul.com/quando-acontecera-a-proxima-grande-enchente/
- **Open-Meteo (docs e termos)** — sustenta endpoint, variáveis, sem chave
  no não comercial, limites 10.000/dia, CC BY 4.0, arquivo ERA5 desde 1940.
  Não sustenta disponibilidade garantida nem uso comercial gratuito.
  https://open-meteo.com/en/docs
  https://open-meteo.com/
- **RainViewer (docs da Weather Maps API)** — sustenta manifesto público sem
  chave, frames de 2 h/10 min, tiles zoom ≤7, uso pessoal/educacional.
  Não sustenta cobertura/qualidade sobre cada pista (verificar máscara) nem
  uso comercial.
  https://www.rainviewer.com/api/weather-maps-api.html
- **REDEMET/DECEA** — portal público; API com `api_key` solicitada
  (documentação da API mostra autenticação obrigatória). Sustenta que radar
  oficial existe e é visível; não sustenta integração sem chave.
  https://ajuda.decea.mil.br/artigos/api-redemet-mensagem-meteograma
- **INPE/CPTEC (DSAT/DSA, serviço de previsão)** — imagens GOES gratuitas e
  previsão diária aberta; não sustenta taxa de chuva por célula nem mm/h.
  https://www.gov.br/pt-br/servicos/acessar-gratuitamente-dados-e-produtos-derivados-de-satelites-radares-e-instrumentos-meteorologicos-correlatos
- **Coordenadas das pistas** — listagens de lugar dos autódromos (endereço +
  "exact location"); sustentam coordenada aproximada para API/radar, não
  levantamento topográfico.
  https://www.autodromodetaruma.com.br/ · http://www.velopark.com.br/ ·
  http://autodromodeguapore.com.br/index.php?c=sobre&sub=autodromo
- **`native/src/pista/clima.h` (leitura)** — sustenta os parâmetros atuais da
  engine citados (tipos, mm/h, pancadas, `ux/uy`, transições). Nenhum código
  foi alterado para este relatório.

## 9. Resumo executivo

- Chove o ano todo (~1.495 mm em POA, ~1.700–1.900 mm em Guaporé; ~9 dias/
  mês em POA, mais em Guaporé). O que muda é o tipo: **pancada convectiva de
  tarde no verão (nov–mar, 14h–19h, pico 15h–18h, 10–30 mm/h com picos de
  50–80)** e **chuva de frente/ciclone no resto do ano (qualquer hora,
  2–10 mm/h por horas, linha forte na passagem)**, com primavera como
  estação de temporal organizado e dos meses mais chuvosos (set–out) junto
  de julho.
- Vento firme de L/SE fraco-moderado; N/NO quente antes da frente; **minuano
  de S/SO depois dela, rajadas de 40–60+ km/h, céu limpo e frio** por ~2
  dias. Nevoeiro/sereno é cenário de manhã de maio–julho (5h–8h), mais forte
  em Guaporé.
- A engine atual já tem intensidades e tamanhos de célula dentro do real; o
  ganho está em **regime por mês/hora** (quando cada tipo nasce) e na
  sequência frontal completa (abafamento → linha → chuva → minuano).
- Meteorologia real viável sem chave: **Open-Meteo** (estado + próximas
  horas) + **RainViewer** (radar das últimas 2 h) semeiam a sessão —
  chuva presente ou célula chegando com distância/direção/velocidade — e a
  engine evolui sozinha pelos padrões da seção 6, sem rede durante a
  corrida, com cache e fallback procedural total. REDEMET é o radar oficial
  mas a API pede chave; satélite INPE/CPTEC é imagem de nuvem, não taxa de
  chuva. Implementação é etapa separada, fora deste relatório.
