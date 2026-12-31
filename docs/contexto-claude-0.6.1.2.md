# Contexto pro Claude — branch 0.6.1.2 (reanalisar)

Base: `beta/0.6.1-com-055` (`ed8d837`). Ordem do Raphael: "Implementar tudo depois o
Claude reanalisar" — física que faltava + visuais seguros + farol/lanterna como fonte
de luz real do carro ("As fontes de Luz não estão sendo exatamente as luzes do carro").
Main intocada. **Não compilado no Windows, sem prints**: o foreground do PC recusou
controle mesmo depois de encerrar a sessão do AnyDesk (processo segue rodando, janela
em primeiro plano não listável). Validar no olho/volante é do Raphael/Claude.

## Física (valores todos (E), estado no `Car`, ficha `CarSpec` sem mudar layout — o fiscal serializa via memcpy)

- `native/src/fisica/freio_termico.h` — temperatura por roda, calor = torque × giro,
  duto ∝ velocidade (abafado no ar sujo, spray esfria), mordida fria 0,80 → 1,0 em
  250–560 °C → fade até 0,58. Reset morno 320/285 °C (calibração inicial intacta).
- `native/src/fisica/amortecedor.h` — bump/rebound separados por velocidade; baixa
  velocidade 0,82·c/1,18·c (média = cf/cr da ficha), joelho 0,15 m/s, alta digressiva.
- `native/src/fisica/pneu_dano.h` — desgaste por setor (média preservada em
  `gasto[i]`), graining (−10% máx., limpa quente) e blistering (−14%, quase não
  volta) separados.
- `native/src/fisica/motor_termico.h` — lag de turbo (25% do torque vem da pressão,
  regime cheio = 1; aspirado sem lag), água/admissão térmicas, radiador abafado
  atrás de outro carro, corte acima de 112 °C de água.
- `native/src/fisica/aero_mapa.h` — `AeroStall` com histerese (−28% carga dianteira,
  −22% traseira, +18% arrasto no stall).
- Estado público novo no `Car`: `freio[4]`, `dano_pneu[4]`, `motor`, `stall_aero`
  (pronto pra HUD/telemetria, ainda sem HUD).
- Teste: `native/tests/fisica_0612_test.cpp` → `FISICA_0612_OK` (g++ -std=c++20).
  Jogo inteiro não compilado; `car.cpp` só `-fsyntax-only`.

Ressalvas: limiar de stall 0,045 m conferir em pista (só zebra/fundo, não curva
normal); turbo perde um pouco em pé parcial/saída de curva (ritmo pode cair décimos
contra aspirado); freio esfria em reta longa de oval, primeira freada morde ~0,85–0,90.
Fora: HUD dos estados, dano permanente de freio/motor, óleo separado, stall por
ângulo de asa do acerto.

## Luz real do carro (`engine/src/jogo/jogo.cpp`, `ilumina()`)

Antes: 1 fonte centrada em x=0 (farol) e lanterna genérica atrás. Agora a fonte é a
lente, força total repartida: farol de fábrica 2 fontes em (±lf.x, lf.y, lf.z);
rack perto 4 fontes (meio = longa 30% cada, fora = curva 20% cada), rack longe 2;
lanternas 2 fontes em (±lt.x, lt.y, lt.z) com fator de freio; luz central (IR-18)
fonte única; sem lanterna medida não inventa fonte. Novo: freio de dia derrama luz
vermelha das lanternas reais, com emenda contínua no limiar da noite.

`engine/src/desenho/desenho.cpp`: seleção das 20 lâmpadas por peso estimado na tela
(distância, alcance, cor, bônus cabine) em vez de distância − alcance; sem efeito
com ≤20 lâmpadas.

## Visuais (`engine/shaders/cena.hlsl`, cbuffer `Quadro` intacto)

Já existia: GGX, verniz, oclusão de contato, bloom, spray, poça SSR, neblina.
Novo: Fresnel no especular das lâmpadas (farol risca asfalto molhado de raspão,
teto 0,25); neblina de noite/chuva na cor exata do horizonte; asfalto só úmido com
rugosidade procedural e grão abafado; reflexo de céu com nuvem em superfície lisa
com contraste caindo com a aspereza. Cache `.cso` recompila sozinho pelo hash.

Fora: sombra própria do farol, cutoff duro do cone, neblina por altura, farol de
dia. Conferir no olho: risco Fresnel no molhado, pools duplos perto do para-choque,
respiro do freio diurno em garagem.

## Água à noite, cantos da zebra e disco de freio (2026-12-29, ordem do Raphael)

"A noite a chuva/água no asfalto não fica visível nas câmeras internas. Precisa
melhorar a distribuição de poças, incluir acúmulo fora da pista, no pitlane, na
grama, na terra/brita" + "Principalmente nos cantos, próximo a zebra. Efeito
visual nos discos de freio".

- **Piso vivo** (`piso.h`/`track.cpp`): fora da pista não apaga mais metade a cada
  passo — infiltração por solo (`solo`: grama/terra τ=750 s saturam e seguram
  poça, brita τ=150 s drena, classe do mapa de pavimento). Valeta de canto no
  relevo da água: rebaixo gaussiano de até ~4,5 mm a ~0,55 m da borda (zebra) e
  ~2,5 mm a 1,8 m, dos dois lados. `sorteia_agua` ganhou poças de canto
  (1 a cada ~130 m, encostadas na zebra, dentro e fora). Aquaplanagem lê a mesma
  lâmina: canto molhado agora segura água de verdade — conferir se não virou
  armadilha exagerada em temporal (teste: valeta 8,0 mm vs asfalto 3,6 mm após
  ~10 min de temporal).
- **Shader** (`cena.hlsl`): risca alongada do farol na lâmina em `lampadas()`
  (alinhamento horizontal luz×olho, de raspão — é o que a câmera interna vê);
  poça aparece com menos lâmina à noite (limiar 1,05→0,55 mm por `nf.w`, contraste
  sem clarear a cena); lâmina base do molhado geral (`amb_c.w`) cobre pitlane/
  apron fora do mapa do piso + baixos procedurais por mundo; acúmulo fora da
  pista em grama/terra/brita (tipo 2), zebra (11), cidade (15) e IMS fora (8):
  poça nos baixos com normal achatada, rugosidade 0,10 e especular — entra na
  mesma risca de farol e no SSR de poça existente.
- **Disco de freio**: material `disc` vira tipo 17; temperatura por roda da
  física (`Car::freio[w].t` → `CarroTela::disco` → `Modelo::disco` → `m[3][3]`
  da matriz da roda, que não entra na posição → `Sai::disco`). Brilho térmico
  420 °C começa, 700 °C laranja forte, contido de dia (×0,25) e cheio à noite.
  Carro de apoio (disco fora do nó da roda) fica sem dado e não acende.
- Teste: `native/tests/agua_0612_test.cpp` → `AGUA_0612_OK` (temporal ~10 min:
  asfalto 3,62 / grama 3,57 / brita 3,00 / valeta 8,03 mm). Física 0.6.1.2
  segue `FISICA_0612_OK`. Shader/jogo não compilados no Windows, sem prints
  (foreground do PC segue recusando, processo AnyDesk rodando).

## Renderização andando junto do carro + chunks (2026-12-29)

Raphael: "Nos vídeos do meu insta dá pra ver a renderização andando junto com o
carro, e isso tá bem ruim" + "Já tem sistema de chunks? É válido?".

**Chunks: não tem streaming.** Tudo carrega de uma vez; o que existe é culling
por frustum + LOD por distância ao olho (`Desenho::lotes`), plantas instanciadas
com troca por distância (`Planta::troca`, árvore com dither 62–100%), ladrilhos
de grama 4/8 m ancorados no mundo em volta da câmera (`Desenho::grama`, mapa do
chão preso à grade de 4 m com histerese de 9 m em `Desenho::chao`) e telhas de
luz 16×9 da tela (`Desenho::telhas`). Pra pista desse tamanho, chunk streaming
não é válido agora: traria popping de carga sem ganho; o certo é estabilizar os
raios que já existem.

**Causa do artefato** (quadros dos vídeos do @eckertmotorsports + código):
fronteiras duras centradas na câmera — cascata de sombra trocava de faixa sem
mistura a 14/55/190 m (`sombra()` em `cena.hlsl`, anel de qualidade andando com
o carro), LOD de modelo sem histerese (9/26/85 m em `lotes()`), detalhe
adaptativo mexendo o raio de LOD quadro a quadro e lâmina de grama cortando
seca na borda do anel interno de 24 m (`relva.hlsl` só encolhia no anel externo).

**Correção:** `sombra()` mistura as duas cascatas nos últimos 18% antes da
fronteira e a rotação do PCF ficou presa à grade do mundo (0,125 m); LOD de
modelo com histerese de 15% por modelo (`Desenho::lod_`); detalhe adaptativo
4× mais lento e com zona morta (só mexe fora de 0,78–1,05× a meta); lâmina de
grama encolhe na borda dos dois anéis. Texel snapping da cascata já existia
(esfera presa à grade do mapa em `Desenho::quadro`).

Ressalva: shader/jogo não compilados no Windows aqui; validar no olho se o anel
sumiu e se a mistura de cascata não custou fps (amostra dobrada só na faixa de
mistura). Árvore já tinha dither; planta sem `raio` (pessoa/poste) ainda troca
seca na distância — próximo passo se o popping delas incomodar.

## Física dos simuladores de referência + chuva em veios + borracha (2026-12-29)

Raphael: "Pesquise sobre a física de demais jogos e junte o que falta aqui" +
"A chuva deve ser mais veios finos, sem aquelas poças imensas ocupando a pista
inteira. Aquaplanagem, tinta e zebra tá bem imperceptível" + "E a parte da
borracha na pista também". Só conceito público, nada de código/asset alheio:
iRacing (pneu térmico/pressão que muda a parede e o grip), ACC (contato em
vários pontos, pressão quente, freio/duto), rFactor 2 (carcaça/patch
termomecânico, flat spot, pista dinâmica), Le Mans Ultimate (freio térmico,
calor do aro pro pneu, RealRoad, híbrido), AMS2/SETA (carcaça + banda +
transferência de calor freio/aro/carcaça, driveline elástica).
Fontes: iracing.com/a-decidedly-unofficial-guide-to-iracing-part-ii;
simracingmanual.com/sims/rfactor2; automobilista2.wiki.gg/wiki/Features;
racesimcentral.net (LMU v1.4: brake thermals, rim heat, punctures).

**Já tinha** (não duplicado): Pacejka combinado, termo por setor/camada,
pressão pela carcaça, flat spot, graining/blistering/desgaste por setor,
freio térmico/fade/duto, amortecedor por curva, turbo lag + motor térmico,
stall aero, drivetrain elástico + embreagem térmica, geometria viva,
piso vivo (borracha/bolinhas/água escorrendo), aquaplanagem, tinta/zebra.

**Entrou** (`native/src/fisica/referencia.h`, valores (E), nominal = 1):
distribuição de pressão no patch (pressão ótima sobe com a carga; setor
cozido perde aderência — antes só a média contava); comprimento do patch na
relaxação; calor disco→aro→carcaça (sobe pressão sem escorregar, spray
corta); resistência ao rolamento variável (murcho/frio/carregado); batente
progressivo (livre até 52 mm); diferencial rampa potência 1,18 / coast 0,72;
migração de bias pelo fade (teto ±3%); ciclo térmico do pneu (−0,8%/ciclo,
teto −3,5%). Estado novo: `Car::ciclo[4]`, ficha sem mudar layout.
Fora e por quê: carcaça FEA/brush de verdade e patch em 5 pontos (custo e
recalibração inteira — o fator de distribuição é a aproximação honesta);
flexão de chassi e terceiro elemento/heave (mexe no acerto calibrado);
estratégia híbrida/regen por mapa (só IR-18 usa, sem dado); slosh de
combustível e giroscópico (efeito pequeno perto do risco).

**Chuva em veios finos**: poças sorteadas menores e menos (1/150 m, até
5×1,05 m), valeta de canto só em trechos da volta (não contínua), veio
sorteado vira fio de 1–2 faixas serpenteando ao atravessar (antes sulco na
largura inteira), escoamento concentra no veio aberto (Manning mais rápido
onde já corre). Shader: veio mais fino e forte, poça só com lâmina maior,
baixos sorteados menores. Cantos da zebra mantidos.
**Aquaplanagem perceptível**: entra com 0,12 mm (antes 0,25) e 12 m/s
(antes 20), perda de mu 92% (antes 82%), relaxação 2,6× (pneu flutua e
demora a responder) e volante alivia até 55% — sensação, não só número.
IA (`confia`) acompanha. **Tinta/zebra**: perda 64/72% (antes 52/58) com
limiar menor; shader espelha a tinta da zebra molhada mesmo sem poça.
**Borracha perceptível**: seco traçado +4,3% / limpo −3,8% / bolinhas
−17% (neutro em b=0,5, calibração seca intacta); molhado traçado −42%
(0,58) contra limpo 0,96 — manda sair da linha. Visual: traçado escuro com
brilho próprio no seco; no molhado película escura espelhada em riscas.
Teste `native/tests/referencia_chuva_test.cpp` → `REFERENCIA_CHUVA_OK`
(borracha seco 1,043/0,962/0,826; molhado 0,582/0,956). `FISICA_0612_OK` e
`AGUA_0612_OK` seguem; `car.cpp`/`track.cpp` só `-fsyntax-only`.
Ressalvas: conferir no olho/volante se aquaplanagem não virou armadilha em
temporal, se o traçado molhado não pune demais a IA e se o ciclo térmico
não conta ciclo em safety car curto. Shader não compilado no Windows.

## Patch em 5 pontos + acerto corrigido + traseirada progressiva (2026-12-29)

Raphael: "Patch em 5 pontos", depois "Corrige acerto" e "buscar traseiradas
ainda tá muito 'Iracing' (difícil até demais)". Novo
`native/src/fisica/patch5.h`, conceito de contato multiponto do zero:
cruz centro/interno/externo/frente/trás, cada ponto com carga (cambagem,
pressão, tração/freio), pressão local, temperatura do setor e superfície
próprias, integrando fx/fy/Mz. Guinada varia o escorregamento por ponto.
`contato_fator` e o `liso_` global saíram do mu: pressão/setor cozido e
tinta/zebra agora vivem por ponto — zebra sob meio pneu derruba só os
pontos nela (fator 0,856 com 1 ponto de 5, não 0,28). Nominal (pressão 1,
carga 1, cambagem 0, setores parelhos, superfície 1) reproduz EXATAMENTE
o um-ponto, Mz 0: régua MC40 1:07,13 Tarumã preservada por construção.

**Acerto corrigido** contra as réguas reais (MC40 1:07,13; Sigma 1:00,5;
MRX ~1:05,8; Aldee ~1:06,5; Spyder ~1:10,7; Vettore ~1:13,0): medido o
custo do patch em curva típica (carga/cambagem/temperatura por carro),
correção de mu só onde passa do ruído: Sigma 1,48→1,484 (+0,26%),
MRX P3 1,40→1,402 e turbo 1,50→1,502 (+0,13%), Aldee 1,34→1,341
(+0,07%). MC40 (1,43), Spyder (1,28) e Vettore (1,29) sem mexer —
correção ≤0,07% é ruído e a régua não se mexe. Tempos-alvo inalterados;
não rodou volta completa aqui, validar no volante/IA.

**Traseirada progressiva**: traseira com queda pós-pico 18% mais suave
(`traseira_sy_suave`, pico e limite nominal intactos; fy a sy=2 sobe
3.925→3.981 N) e `RecuperaTraseira`: contraesterçando/aliviando com a
deriva caindo, fy volta em rampa até +10%, sem bônus escorregando
estável. Sensação: dá pra buscar a traseira e ela volta progressiva,
sem morder de uma vez nem virar arcade.

Teste `native/tests/patch5_test.cpp` → `PATCH5_OK` (neutralidade nominal,
cambagem, pressão cheio/murcho, setor cozido, zebra parcial, Mz de
guinada, recuperação). `FISICA_0612_OK`, `REFERENCIA_CHUVA_OK`,
`AGUA_0612_OK` seguem; `car.cpp` só `-fsyntax-only` (includes
pista/base/carro). Ressalvas: meia-largura do patch fixa 0,14 m (ficha
não tem largura de pneu); Mz somado direto no eixo z do carro; validar
no olho/volante se a recuperação não ficou fácil demais em carro de
rua/P4 e se zebra parcial não tirou o susto que o Raphael pediu.

## Carro/pista livres + categoria pelo pneu (2026-12-29)

Raphael: "O jogo tá restringindo carro e pista. Pneus liberados devem levar
em conta a categoria escolhida pelo usuário para os spyder/vettore, se
escolher Slick p3, se escolher de rua p4, não sendo alteravel na corrida".

Causas: `PISTAS[].carros` em `menu.cpp` limitava o carro por pista (e trocar
de pista resetava o carro); campeonato barrado no oval e sem ficha de prova;
tempo/pneu travados no IMS; classe do Spyder/Vettore fixa P4 na tabela; e na
parada `parada.pneu=3` era "não trocar", então pneu de rua nunca entrava no
box (robô de P4 largava de slick).

Correção: todo carro em toda pista (menu, sala online e servidor), campeonato
em qualquer pista/carro (sem classe = convidado), chuva e pneu liberados no
oval. Regra em `campeonato.h`: `pneu_define_classe` (só Spyder/Vettore
Duratec), `classe_de(k,id,composto)` slick=P3/rua=P4 no Endurance, chuva não
redefine categoria, `composto_liberado` trava a troca na corrida (categoria
rua: rua/chuva; slick: duro/chuva (macio saiu, ver abaixo)). Escolha seca guardada em
`inicio.pneu_rua` (menu de condições e boxes de treino/classificação ainda
trocam; na corrida o pedido de parada só cicla dentro da categoria).
`parada.pneu`: 3=rua, 4=não trocar (HUD atualizado). Inscrição carrega o
composto; robô de pneu de rua larga de rua na P4.

Teste `native/tests/categoria_pneu_test.cpp` → `CATEGORIA_PNEU_OK`.
Ressalvas: hora da noite segue pedindo farol/suporte; online a categoria
do pneu ainda não viaja no protocolo (servidor inscreve pela ficha, P4);
menu/jogo não compilados no Windows aqui.

## Largada configurável + sem macio no Gaúcho/CGST + oponentes customizados (2026-12-29)

Raphael: "Tipo de largada configuravel pra qualquer carro sempre, largada
le Mans em tarumã"; "Remover opção pneu macio do gaúcho de
endurance/cgst. Cria opção customizado pra oponentes".

Largada: a escolha lançada/Le Mans aparece em Tarumã para qualquer carro,
com ou sem campeonato (menu offline, criar sala online, servidor e sim —
caíram as travas `c == "mc40"`, `spec == 1`, `m->faz != mc40_spec`,
`if (cp) mans = 0` e `if (camp) mans = false`). As vagas diagonais são
geometria de Tarumã, então fora dela o formato segue não existindo; grid
Le Mans capado nas 31 vagas no menu, no servidor e em `Race::setup`
(`n = clamp(n, 1, mans ? MANS_N : MAX)`). Treino/classificação seguem
sem largada Le Mans (é formato da corrida).

Sem macio: `sem_macio(camp)` / `composto_do_regulamento(camp, composto)`
em `campeonato.h` (CGST e Endurance; corrida comum mantém o macio).
Menu virou mapa opção→código (`Menu::escolha_pneu`): a opção macio some
sem renumerar chuva (2) e rua (3), nas condições e nos boxes de
treino/classificação. Parada na corrida e serviço no sim passam o
campeonato a `composto_liberado(..., camp)`; inscrição saneia macio
pedido para duro. Categoria pelo pneu e trava na corrida intactas
(slick P3 = duro/chuva; rua P4 = rua/chuva).

Oponentes customizados (offline): Adversários ganha "customizado"
(`corrida.camp = 3`, não oferecido online) com contagem por modelo
(`corrida.op.<id>`, padrões em `config.cpp`). `rede::grade_customizada`
mistura em rodízio, corta o excesso e completa com o carro do jogador;
`rede::inscreve_customizado` monta as fichas sem classe/pontos e o sim
recebe a grade com `s_camp_ = -1`. Corpos 3D do grid acompanham as
contagens (`corpos_do_grid`).

Testes: `categoria_pneu_test` estendido (sem macio nos dois
campeonatos, grade customizada) → `CATEGORIA_PNEU_OK`; `mans_test`
aceita carro (`mans_test <trk> carros semente [carro]`): Sigma com 40
pedidos capou em 31, todos saíram da vaga, 0 presos/batidos; Vettore
20 idem. Ressalvas: menu/jogo não compilados no Windows aqui;
customizado não viaja pro online (servidor segue com campeonato ou
carro único); validar no olho a página de contagens e a largada Le
Mans com grid misto de campeonato.

## Pacote final 0.6.1.2 (29/12 à noite): dimensões, online, suspensão, FFB/onboard, gráficos, vento, spray

### Dimensões do pneu na ficha/física/termodinâmica
`CarSpec` ganhou `larg_f/larg_r/perfil_f/perfil_r` no fim da struct
(diâmetro já era `rf/rr`). Nominal neutro: largura 0,28 m, perfil 0,45,
raio 0,315 m — no nominal nada muda da calibração. Por carro (E) onde não
há fonte: IR-18 0,254/0,368 perfil 0,55/0,50 (10"/14,5"); MC40
0,28/0,30; MRX 0,24/0,26; Sigma 0,30/0,32; Aldee 118 0,24/0,26; Spyder
0,205/0,225 (rua P4); Vettore 0,225/0,245 (rua P4, Hayabusa herda).
Física: rigidez vertical escala `sqrt(larg/0,28)·(0,45/perfil)^0,3`;
aquaplanagem `sqrt(larg/0,28)` (largo aquaplana antes); relaxação lateral
`(0,28/larg)^0,3` clamp 0,8–1,25; relaxação longitudinal `sqrt(r/0,315)`;
patch5 recebe meia-largura real e meio-comprimento pelo raio; amostras de
superfície a ±0,4·largura; desgaste divide por `sqrt(larg/0,28)`.
Termodinâmica: `TermoPneu::passo` ganhou `escala` (massa térmica ∝
largura·raio, condução entre setores ∝ sqrt), calor de flexão ∝
`sqrt(perfil/0,45)`, resfriamento ∝ `sqrt(dim·r/0,315)`. Teste novo
`dimensoes_pneu_test` → `DIMENSOES_PNEU_OK`. Ressalva: larguras/perfis dos
gaúchos são (E); validar no volante e contra as réguas de volta. Fiscal
compara a struct inteira: cliente/servidor precisam da mesma build.

### Categoria pelo pneu no online (protocolo 6)
`PROTOCOLO` 5→6 (`sala.h`): cliente/servidor antigos não conversam.
Composto viaja no recado `K` e no `O`; servidor guarda `Gente.composto`,
inscreve com `rede::inscreve_compostos` (saneia sem macio, classe pelo
composto) e a `Largada` leva `compostos` por lugar (validado na leitura).
Sala: Spyder/Vettore ganham linha "Meu pneu" slick (P3)/rua (P4). Robô de
rua no servidor agora larga de rua (antes o loop forçava slick). Teste em
`categoria_pneu_test` (roundtrip da Largada incluso). Ressalva: sem teste
online real entre duas máquinas.

### Animação de suspensão conectada à física
Roda já seguia o curso real (`wh.u`); agora `Wheel` expõe `cam/toe`
efetivos do passo, `Pose`/`CarroTela` interpolam curso+cambagem+
convergência, e `poe_carro` gira a roda com cambagem (sinal por lado) e
convergência somada ao esterço. Nós `braco*`/`amort*` do modelo acompanham
metade do curso da roda (geometria absoluta nos GLBs, sem pivô conhecido:
translação parcial, não rotação). Física intocada. Ressalva: sinal da
cambagem visual e metade do curso conferem no olho (Windows).

### Inventário 3D (requisito: "temos que ter os 3d")
Próprios: MC40 e MC40 2022 (~250 nós, com braços/amortecedor), Sigma
(198 nós, `braco_d/t` por roda), MRX (236 nós, sem suspensão modelada;
turbo e P3 reusam o mesmo modelo), Aldee 118/Spyder/Vettore (21–22 nós,
rodas + braços do piloto, sem suspensão; Hayabusa reusa o GLB do Vettore
sem pintura própria), IR-18 road/short/speedway (modelo por variante),
apoio (ambulância/pace/resgate). Faltam/reusam: variante MRX por motor sem
3D distinto, Hayabusa sem modelo/pintura, suspensão modelada em
MRX/Aldee/Spyder/Vettore/IR-18, braços animados completos do piloto no
MC40. Variantes futuras exigem 3D próprio; modelagem fina é bancada
Claude/Tripo — nada genérico foi gerado aqui. Variantes do MRX mapeadas em
`docs/referencias-telemetria-mrx-spyder-aldee.md`, sem criar variante nova
("por enquanto não"). CFD realtime foi pedido e descartado pelo Raphael:
"o Claudinho cuida disso" — CFD/3D ficam pro Claude, não implementar aqui.

### FFB: mais opções e zebra viva
Zebra estava morta porque só entrava a diferença de velocidade vertical
filtrada. Agora `ffb_zebra` (ffb.h): impacto pela altura da ranhura
(`pista.rib`), velocidade e fase pela distância (passo ~0,45 m, E), sinal
pelo lado da roda dianteira que está na zebra (uma roda puxa pro lado
dela), filtro ~25 Hz no carro e teto macio tanh de 7 Nm no canal de
textura (sem clipping nem serrilha). Opções novas (config→menu Volante→
`Sim::ffb`, defaults neutros): `ffb.zebra` 0–3, `ffb.textura` 0–3
(grama/brita/flat spot), `ffb.curva` 0,4–2,5 (expo), `ffb.minimo` 0–0,3
(força mínima contra zona morta). Sensação final é validação no volante.

### Menu de ajustes onboard restaurado (tecla V)
Diagnóstico: o painel a bordo do Godot não migrou pra engine DX12 (só
existia pausa e painel de parada). Restaurado como painel HUD "AJUSTES A
BORDO" (V abre/fecha, setas escolhem/ajustam, não pausa o mundo — online
segue correndo; com ele aberto as setas não dirigem no teclado, volante/
controle seguem). Itens: distribuição de freio (bias dentro do acerto
±0,05 que o fiscal confere, migração por fade por cima), ABS/TC do carro
só quando a ficha tem de fábrica (Sigma sim; MC40/MRX/Aldee/Spyder/
Vettore não), FFB força/zebra/textura/detalhe ao vivo. Valores salvos na
config. Ressalva: % do bias mostrada pode atrasar um toque (lê a tela do
quadro anterior); navegação por controle ainda não ligada no painel.

### Resolução e filtragens
Gráficos ganhou: resolução da janela (1280×720 a 3840×2160, aplicada via
`Janela::tamanho` quando não está em tela cheia; padrão 1920×1080 — quem
usava outro tamanho vai ver a janela redimensionar uma vez), MSAA 2x/4x/8x
(`graf.msaa`, `amostras_` variável: alvo HDR, profundidade, retrovisor e
canos refeitos em `ajusta`; sem opção 1x porque DSV/SRV são TEXTURE2DMS)
e anisotrópico 1x–16x (`graf.aniso`, raiz+canos extraídos pra
`monta_canos()` e refeitos na troca). Escala da cena e tela cheia já
existiam. Custo: MSAA 8x e aniso 16x pesam em GPU de entrada; validar fps.

### Árvores laserscan, vento na grama/copa, chuva e spray local
O que faltava pras árvores: vento e fundo de copa. Copa (tipos 3/4/5)
balança com o vento da sessão (`bafo.yz`, já chegava ao shader) por
altura, com rajada por instância; tronco quase não mexe; sombra acompanha
(mesmo `mexe`). AO barato no fundo da copa escaneada por altura local.
Translucidez de folha e mistura pontilhada de LOD (agora também na sombra,
zona 50–100%) já existiam. Teto declarado: sem variação de cor por
instância nova nem alpha-to-coverage novo; tabua de longe não balança.
Grama: dobra pelo vento real da sessão (direção/força), rajada viajando
na direção do vento e inclinação média a favor — antes era direção fixa
(0,8/0,6). Massas de chuva já eram empurradas pelo vento de cima
(`Clima::ux/uy`, células nascem a barlavento e andam com ele): conferido,
nada a fazer. Spray: já era por roda, mas com portão pela água no centro
do carro; agora cada pneu lê a lâmina local (máximo de 3 amostras ao
longo do caminho da roda) sem portão global — veio/poça/canto da zebra
levanta spray, trecho seco não, coerente com aquaplanagem/piso vivo.

### Telemetria e clima (relatórios)
`docs/referencias-telemetria-mrx-spyder-aldee.md`: referências por
variante com links e o que cada fonte sustenta. Destaques: MRX é chassi
(#28 Audi turbo histórico ~0:59; #65 Duratec aspirado; P3 atual
1:05,238), Spyder P4 1:10,708 é teto da classe e o regulamento prevê
slick (conflito com rua=P4 do jogo registrado, não mexido), Aldee #118
AP 8v 1:07,257 em 2021 e K20 atual sem tempo de Tarumã público. Nenhum
onboard com overlay de telemetria achado. Acerto não foi mexido a partir
do relatório. Clima regional e meteorologia real em
`docs/clima-regiao-e-meteorologia-real.md` (desenho: API/radar semeia a
chuva chegando/presente, engine evolui pelos padrões regionais sem API ao
vivo na corrida; conexão não implementada nesta branch).

Testes do pacote (Linux): `CATEGORIA_PNEU_OK`, `DIMENSOES_PNEU_OK`,
`PATCH5_OK`, `FISICA_0612_OK`, `REFERENCIA_CHUVA_OK`, `AGUA_0612_OK`;
`car.cpp` em `-fsyntax-only`. Engine/shaders não compilados no Windows
aqui; prints/baseline seguem sem sair (foreground/AnyDesk). Vários
comentários que engoliam código em linhas densas foram achados e
corrigidos na revisão do diff (specs dos carros, poe_carro, CarroTela,
lotes) — conferir com atenção em review.

## Pacote "tudo" (2026-12-29, noite)
- **Meteorologia real em duas fases**: Open-Meteo + RainViewer sem chave
  semeiam a sessão na abertura (chuva presente ou célula chegando com
  distância/direção/velocidade), cache/fallback offline, zero rede na
  corrida; engine evolui por regime mês/hora + sequência frontal
  (convectivo verão tarde, frontal/ciclone, minuano pós-frontal, nevoeiro
  manhã inverno). `native/src/pista/meteo.h`, `engine/src/jogo/meteo_real.*`,
  teste `meteo_test` ok. sizeof(Clima) mudou: mesma build pra todos.
- **Gráficos**: TAA/upscaling temporal com liga/desliga (padrão desligado,
  sem vetores de movimento — teto declarado), spray em meia resolução,
  variação de cor por instância de árvore.
- **Aero pré-CFD**: efeito solo não-linear, guinada saturante, vento
  lateral com CP único (rolagem+guinada), rajada espacial determinística,
  esteira derivando com vento lateral, asa cedendo acoplada. Nominal
  neutro; CFD segue do Claude.
- **Painel/telemetria/replay**: painel a bordo (V) navegável no
  controle/volante (B fecha); tecla T exporta amostra em
  `config/telemetria.csv` (volta/pneu/freio/água); F câmera livre, G foto
  em `config/foto-replay.png`. Replay da corrida inteira não existe ainda.
- **Pneu frio/cobertores**: cobertor ligado sai quente, desligado sai na
  temperatura ambiente+4 (frio de verdade). Menu Condições: global +
  P1/P2, P3, P4/rua, GT. Servidor: `--cobertores=0|1` e
  `--cobertor-classeN=0|1` (índice em classes do campeonato). Teste
  `cobertor_test` COBERTOR_OK (80 vs 28 °C).
- **Metodologia de pistas**: `docs/metodologia-pistas-claude.md` — skill de
  contexto pro Claude (fontes/precisão declarada, centerline, banking,
  zebra/escape, pit lane, validação anti-loop). Modelagem fina, CFD, 3D e
  variantes seguem bancada do Claude/Tripo, registrados, não implementados
  aqui.
Ressalvas: engine/shaders não compilados no Windows aqui; validar TAA
(ghosting), spray meia-resolução, meteorologia real (tile/cobertura radar)
e sensação do pneu frio no volante.

## Netcode/escala, dano visual, IA e bandeiras (29/12/2026, noite)

Relatórios: `docs/netcode-online-escala.md` e `docs/ia-e-bandeiras.md` (fontes lá).
- Netcode: buffer de interpolação adaptativo ao jitter + Hermite + extrapolação com
  teto (`native/src/rede/netcode.h`, `rede.inc`); contato com remoto permissivo
  (folga, rigidez menor, teto) para disputa porta a porta sem catapulta; servidor
  manda por interesse/distância (30/12/5/2 Hz, espectador menor); `Race::MAX=100`,
  Tarumã 100, limites de grid 128. Banda estimada: 100+400 espectadores ≈
  109,8 Mbit/s de saída — servidor dedicado/relay. Sem teste entre casas: não
  afirmar "igual iRacing". `online_test` compila; clientes não conectaram neste
  sandbox. `rede_test` 8 jogadores/60 ms/3%: erro servidor médio 0,07 m.
- Equipe endurance (modelo testado em `netcode.h`): até 5 pilotos/carro, troca só
  parado no box, equipe com 2 carros só em categorias diferentes com o mesmo
  elenco, espectador **inscrito** assume qualquer carro **só da própria equipe**,
  visitante não assume, ninguém dirige dois carros. Ligar ao protocolo/menu,
  relay de espectadores, troca completa e grid/box de 100: bancada Claude/servidor
  dedicado.
- Dano visual estilo iRacing (não BeamNG, correção do Raphael): deformação contida
  por região no shader a partir de `amassado[4]` (`dano_visual.h`, `cena.hlsl`).
  Soft-body de verdade: bancada Claude/Tripo.
- IA: personalidade por piloto (agressividade/consistência/defesa/erro) em
  `native/src/corrida/ia.h`, ligada a headway/bias/fome; ataque só com
  sobreposição, defesa única. Bandeiras padrão Brasil/Europa (FIA/CBA): azul
  Sprint cede, azul Endurance mantém linha; branca FIA = carro lento, EUA =
  última volta; neutralização VSC/FCY vs full course yellow. Ligar azul ao
  comportamento completo da IA/direção de prova: próximo passo com teste.
- Correções: comentários engolindo código em `servidor.h` que impediam compilar.
- Testes: `NETCODE_OK`, `IA_OK`, `DANO_VISUAL_OK`, `rede_test` ok no cenário acima.
- Auditoria de escala: cliente só desenhava 40 corpos (menu corrigido p/ 100, FPS com 99 não medido); bots 100 a 1 kHz = 1,810 ms/passo nesta VM (40 = 0,716); admissão ainda 1 pessoa/carro, sala u8 estoura em 255, prova/piso unicast p/ 500 ≈ 195 Mbit/s. Detalhe em docs/netcode-online-escala.md.

## Pitbox, parada mínima, ghost, aquecimento, térmico, freio e leitura humana (29/12/2026, noite)

Pedidos do Raphael nesta ordem: pitbox compartilhado + tempo mínimo de parada +
ghost no pit multiplayer opcional estilo iRacing; voltas de aquecimento;
simulação de interno e carcaça ("poupamos o Claudinho" — feito aqui);
física/declarações humanamente compreensíveis; troca de disco de freio de
10 min de pit opcional em endurance + alerta de desgaste excessivo.

Regras implementadas (padrões entre parênteses):
- **Pitbox compartilhado** `carros_por_box` 1–4 (2): carros consecutivos do grid
  dividem a vaga (`Race::vaga_de` em `box.inc`); só corrida, treino/classificação
  mantém vaga individual; um em serviço por vaga, robô espera atrás e jogador
  não inicia serviço com a vaga ocupada (HUD avisa). Se faltam vagas, grupos
  reusam por módulo.
- **Tempo mínimo de parada** `tempo_min_parada` s (0; menu 0–180 de 5 em 5,
  servidor/protocolo 0–600): mínimo **estacionário de serviço**, vale o maior
  entre serviço e mínimo, robô e jogador. Janela obrigatória de campeonato é
  regra separada (zona do pit) e pode exigir mais.
- **Ghost no pit** `ghost_box` (desligado): só multiplayer (papel != 0 e carro
  remoto), sem contato só com os dois na via/vaga do box; na pista contato
  normal. Sem translucidez visual (material compartilhado) — físico atravessa,
  HUD/sala indicam a regra.
- **Voltas de aquecimento** `voltas_aquecimento` (0; menu 0–5, protocolo 0–10):
  só corrida. Lançada mista forma a ritmo reduzido com serpenteio, verde após N
  voltas e desconto de N no progresso; Le Mans sai da vaga e forma antes da
  verde; oval pace car só sai depois das voltas. Cobertor ligado sai quente,
  desligado sai frio e esquenta pela física. Medido em Tarumã, pneu frio:
  verde em 120,1 s, progresso −40 m após desconto, superfície 28→34 °C em uma
  volta (interno ~30 °C): uma volta de formação não põe o pneu em regime.
- **Térmico interno/carcaça** (`termo_pneu.h`): três camadas por setor
  (superfície `tb`, interno `ti`, carcaça `tc`); pressão pelo gás interno
  `0,62·interno + 0,38·carcaça`; nominal neutro (camadas iguais = médias e
  pressão de antes; capacidades interno+carcaça = antiga carcaça; condutâncias
  em série reproduzem a antiga). Patch5 segue nos setores de superfície.
  Medido 60 s de trabalho: superfície 86,0 / interno 54,1 / carcaça 39,8 /
  gás 48,7 °C. Telemetria CSV (tecla T) ganhou interno/carcaça/pressão.
- **Desgaste e troca de disco** (`freio_termico.h`): `desgaste` 0..1 por roda,
  pela energia de freada (vida frente 700 MJ / trás 900 MJ (E), disco quente
  gasta mais); alerta de desgaste excessivo ≥0,75, crítico ≥0,90 (mordida cai
  acima de 0,85). HUD: ALERTA DE FREIO / FREIO CRÍTICO + linha "Discos de
  freio" no painel da parada (tecla 5). `troca_disco` (ligado no menu) só vale
  em endurance (tempo ≥1 h ou ≥80 voltas): serviço de 600 s parado, discos
  novos e frios (180 °C). IA para para trocar se crítico em endurance.
- **Leitura humana**: `docs/fisica-leitura-humana.md` traduz a ficha e as
  camadas (unidade, efeito, onde mora); `CarSpec` ganhou cabeçalhos de seção
  em português. Sem mudança de comportamento calibrado.
- Opções em menu Corrida, config (`corrida.box_compartilhado`,
  `corrida.parada_minima`, `corrida.ghost_box`, `corrida.aquecimento`,
  `corrida.troca_disco`), sala online e CLI do servidor (`--carros-por-box`,
  `--parada-minima`, `--ghost-box`, `--aquecimento`, `--troca-disco`).
  Protocolo 6→8; bagagem online leva `ti` e temperatura/desgaste do freio:
  online exige a mesma build em todos.
- Correções de comentários engolindo código achadas nesta fila: fim do serviço
  do jogador e linha do conserto no pedido (`sim.cpp`/`jogo.cpp`) e `hz` do
  envio por interesse (`servidor.h`). Conferir linhas densas com comentário
  inline antes de entregar pacote.
- Testes: `pit_aquecimento_termo_test` → PIT_AQUECIMENTO_TERMO_OK (térmico,
  cobertor, mínimo, pitbox, ghost, aquecimento lançado/Le Mans, roundtrip do
  protocolo, desgaste/alerta/troca/endurance); correlatos CATEGORIA_PNEU_OK,
  COBERTOR_OK, PATCH5_OK, FISICA_0612_OK; servidor dedicado compila sintaxe.
  Engine (hud/menu/sim/jogo) é Windows/DX12 e não compilou neste Linux:
  validar no Windows/volante/online entre casas.

## Toda a física legível (29/12/2026, noite)

Pedido do Raphael: "Toda a física legível". Só documentação e comentários,
sem mudança de comportamento calibrado:

- `docs/fisica-leitura-humana.md` expandido de 126 para ~1.050 linhas, 24
  seções: mapa de arquivos, convenções/unidades/eixos, passo de 0,5 ms,
  `CarSpec` completo por grupo (unidade, efeito, onde mexer), estado vivo,
  chassi/suspensão, pneu inteiro (Pacejka, patch5, térmica 3×3, dano,
  compostos, cobertor), piso vivo/superfícies/água, aero, motor/câmbio/
  diferencial, freio, eletrônica × ajudas, direção/FFB, danos/muros/
  barreira/destroços, clima/meteorologia, pista, contato local/remoto/ghost,
  box/pitbox/parada mínima/aquecimento, acerto/presets, IA, o que não é
  física, limites/teto e receitas de calibração.
- Cabeçalhos "GUIA DE LEITURA" em português em 39 arquivos de código:
  `native/src/fisica/*.h` (15), `carro/car.h` + `car.cpp` (seções do passo),
  pista (`clima/meteo/piso/track`), carro (`ajudas/assoalho/pecas/pneus/
  dano_visual`), base (`vec/spray`), fichas `carros/*.h`, `corrida/race.h`
  (contato/pitbox/ghost/aquecimento) e `engine/src/interface/setups.cpp`.
  Verificação: diff de código = 733 linhas adicionadas, 0 removidas, 100%
  linhas próprias de comentário `//` — nenhum valor, ordem ou layout mudou.
- **Achado registrado, não corrigido:** nas fichas Sigma, Aldee e MRX P3, a
  linha do `c.mu` tem `//` no meio e engole o resto da linha. No Sigma,
  `cla/cda/abs/tc/som/tanque` etc. não executam (valem os da base) apesar da
  intenção de ABS/TC; no Aldee, `cla/cda/freio`; no MRX P3, `cla/cda` valem
  os do turbo. Descomentar muda comportamento: só com recalibração contra a
  volta real. Avisos nos cabeçalhos das fichas e na seção 22 do guia.

## Telemetria completa MoTeC (29/12/2026, noite)

Pedido do Raphael: "Sistema de telemetria completa e exportavel,
compativel com motec", "Separacao de freio, tc, ABS, e acelerador na
telemetria", "Telemetria de todos os parametros do carro".

- `engine/src/jogo/telemetria.h/.cpp`: log contínuo **138 canais** float32
  a 50 Hz (config `telemetria.hz` 10/20/50/100, `telemetria.liga=0`
  desliga), grava sozinho ao entrar na pista, exporta ao sair pro menu
  ou na tecla T pra `config/telemetria/<carimbo>_<pista>_<carro>.ld` +
  `.ldx` (beacons de volta em µs, melhor volta). O CSV de amostra da
  tecla T saiu; o log contínuo substitui.
- Pedais separados: Throttle/Brake Pedal (pedido do piloto, capturado em
  `Sim::passo` antes das ajudas em `pedido_`) × Applied (depois de
  ABS/TC/limitador); ABS/TC Active/Cut/Setting separados. `Tela` ganhou
  `pedido/abs_corte/tc_corte/abs_luz/tc_luz`.
- Todos os parâmetros: tempos, posição, motor, G/giro, FFB, clima, danos
  e por roda temperatura 3 camadas, pressão, desgaste, disco, Fz/Fx/Fy,
  kappa/deriva/slip, amortecedor, cambagem/convergência. Lista em
  `docs/telemetria-motec.md`. 1 h a 50 Hz ≈ 99 MB RAM/disco.
- Formato .ld reverso público (cabeçalho 1762 B, evento 1154 B, meta
  124 B/canal). Teste `telemetria_test` → TELEMETRIA_MOTEC_OK (roundtrip
  de cabeçalho/canais/beacons). Engine não compilou neste Linux (includes
  Windows); validar no Windows e abrir num MoTeC i2 de verdade.

## Replay iRacing + análise ingame + compartilhamento + triple/VR (29/12/2026, noite)

Pedidos do Raphael: "Sistema de replay inspirado no Iracing com todos os
features", análise ingame, compartilhamento via servidor com piloto
selecionado, "Suporte múltiplas telas e VR". Detalhe em
`docs/replay-analise-telas-vr.md`.

- `engine/src/jogo/replay.h` (portátil, testado): grava sessão a 20 Hz,
  incidentes (contato/rodada/saída), tocador play/pause/seek/velocidade
  0,25x–8x e reverso, pulo pra incidente, foco por carro, câmeras
  TV/cockpit/perseguição/livre, tabela de tempos, salvar/carregar
  `.ecrpl` v1. Integração em `replay.cpp` + hooks mínimos em
  `jogo.cpp` (quadro/teclas/poe/camera) e overlay com linha do tempo.
  Teclas Y/K/J/L/,/./U/O/I/C/H. Teto: filme dos estados, não
  re-simulação; validar no Windows.
- `engine/src/jogo/analise.h`: voltas pelos beacons, séries por
  distância, stats, delta entre voltas, % ABS/TC; tela ingame na tecla
  A com gráficos velocidade/pedais/ABS-TC.
- Compartilhamento opt-in: Shift+A com `telemetria.piloto` selecionado;
  relay `W` em `rede/cliente.h`+`servidor.h` repassa só pro nome
  selecionado, receptor remonta (`RecebeCompartilha`) e salva
  `.ecshare`; offline gera arquivo. Nada sai sem mandar.
- `engine/src/jogo/telas.h`: matemática triple (FOV por tela/total,
  moldura, ângulo, guinada por tela) e VR (IPD, FOV/olho, detecção de
  loader OpenXR/SteamVR). Menu Gráficos → TELAS E VR; câmera cockpit
  usa FOV físico no triple. Teto honesto: vista larga única hoje —
  3 viewports e submissão OpenXR ao compositor são bancada
  Claude/Windows com hardware; não afirmar VR rodando sem headset.
- Teste `native/tests/replay_analise_test.cpp` → REPLAY_ANALISE_OK.

## Toca ficha: fichas, equipe/espectador, azul, ghost e engolidos (29/12/2026, noite)

- **Fichas Sigma/Aldee/MRX P3** descomentadas e recalibradas por delta contra o
  MC40 no piloto do `carros_novos_test` (Tarumã): Sigma mu 1,66, cla 3,0,
  abs/tc 0,8/0,7, som/tanque certos, 63,81 e reta 214; MRX P3 mu 1,45,
  cla 1,70, cda 1,12, 69,10; Aldee mu 1,45, cla 2,00, potência 202 kW (E),
  69,85. `CARROS_NOVOS OK`. Régua é delta no teste, validar no volante.
- **Equipe/espectador no servidor** (protocolo 9): cliente declara equipe e
  papel (0 piloto, 1 espectador inscrito, 2 visitante); admissão por papel
  (pilotos até o grid, total até 1.200), sala com contagem u16 e equipe/papel
  por pessoa; espectador inscrito assume com recado `A` só carro da própria
  equipe parado no box, piloto anterior vira espectador inscrito. Sem teste
  entre casas; menu de inscrição ainda não expõe equipe/papel.
- **Bandeira azul ligada**: detecção em `Race::think` (mais rápido atrás com
  volta de vantagem ou classe mais rápida, `ia::decide_azul` testado); Sprint
  cede (abre linha, alivia na reta), Endurance mantém linha sem atacar;
  HUD mostra BANDEIRA AZUL com a instrução certa.
- **Ghost translúcido**: alfa 0,4 por desenho no passe de mistura, só quando
  a regra de contato atravessa; sombra sólida. Validar no Windows/DX12.
- **`tools/engolido.py` zerado**: todos os códigos engolidos por comentário
  foram desenterrados (desenho, menu, online, sim, race, servidor etc.) —
  comportamento pretendido voltou; conferir no Windows, em especial menu e
  desenho, que ganharam linhas que não executavam.

## Luz volumétrica, reflexos e refração (31/12/2026, branch `motor/luz`)
- `engine/shaders/volume.hlsl`: marcha em meia resolução (16 ou 32 passos), sol com a sombra dele e faróis pela lista por pedaço da tela; alisa 4x4 e compõe antes do brilho. Neblina rasa (`Desenho::nevoa`): manhã fria e noite úmida, só imagem, a física não lê. Força, fase e neblina são (E).
- Reflexo (`espelha`, em `cena.hlsl`): procura no quadro anterior. Vale para pintura, vidro e película de água do asfalto; a lanterna desce em risca com três raios.
- Refração: a cena é copiada antes do vidro (`Pos::fundo`), do quadro atual. Usam: gotas paradas (lente invertida), água que corre, vidro visto de fora. A poça desloca o grão do fundo. Gotas na pintura: `perolas`.
- Menu Gráficos, LUZ: `graf.volume`, `graf.reflexo`, `graf.refracao`; na primeira vez seguem o nível do jogador (baixa: tudo desligado).
- Visto em Wine com desenho por software, Tarumã, MRX e Sigma: dia, manhã fria, chuva de dia, noite com chuva e temporal. Falta: medir na RTX 4060 (`--mede`), outras pistas e recompilar `game/bin/EckertSim.exe`.
- Limites: farol sem sombra própria (o facho atravessa carro e muro); reflexo só do que está na tela.
- O modo `--foto` não lê os ajustes do menu sem `--qualidade`.
