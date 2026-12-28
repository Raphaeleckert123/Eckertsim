# Contexto pro Claude — organização, física nova e carros novos (branch `organizacao/carros-fisica-som`)

Feito pelo Muse a pedido do Raphael em 2026-12-28. Main intocada. Testes de compilação só no CI do GitHub (`.github/workflows/compilacao.yml`).

## Auditoria (estado anterior)
- Física: `CarSpec` + fichas `short_spec/road_spec/mc40_spec` todas dentro de `native/src/car.h`; tire model era curva simplificada `sin(1.5*atan(1.732*rho))` em `car.cpp`; `pneus.h` é barreira de pneus, não pneu do carro.
- Som: `sound.h` (V6 Indy), `fonte_motor.h` + `motor_k20.h` (gerado por `tools/som/make_motor.py`), `rodagem.h`, tudo solto em `native/src/`.
- Conteúdo: `game/models/*.glb` (828 MB em `game/`), `game/data/*.trk/.box`, `game/sons`, `game/audio` (legado Godot), `data/` (fontes), `tools/blender|som|geo`.
- Assinatura da física online em `build.py:assina()` — qualquer arquivo novo de física **precisa** entrar na lista, senão online mistura física diferente.

## O que mudou nesta branch
1. **Física por carro**: `native/src/carros/{ir18,mc40,sigma,vettore,spyder,aldee,mrx}.h`, incluídos por `car.h`. Números dos carros existentes intactos, exceto itens 5–6.
2. **Som por carro/motor**: `native/src/som/fonte_motor.h`, `som/motores/k20.h` (gerador atualizado), `som/rodagem.h`. Arquivos antigos viraram pontes de compatibilidade (`#include` pro novo) — remover quando nenhum include apontar pra eles.
3. **Pacejka completo** (`native/src/fisica/pacejka.h`): B/C/D/E por eixo + cambagem, combinado pela direção do escorregamento. Padrão B=1,732 C=1,5 E=0 reproduz **exatamente** a curva antiga (pico 1 em rho=1, rigidez 2,598) — calibração não muda até alguém mexer nos coeficientes por carro (`c.pacejka_f/r`).
4. **Camadas que faltavam**, todas com fator 1 / estado neutro no ponto nominal:
   - `fisica/aero_mapa.h` — altura dianteira/traseira, arfagem, guinada; ar sujo por asa já existia.
   - `fisica/suspensao.h` — cambagem/convergência dinâmicas por curso e rolagem.
   - `fisica/termo_pneu.h` — 3 setores × 2 camadas; média segue a equação antiga, setor carregado esquenta mais.
   - `fisica/drivetrain.h` — eixo elástico (regime = torque pedido) + temperatura da embreagem com perda de capacidade acima de 280 °C (E).
   - Testes em `native/tests/fisica_test.cpp` (equivalência ponto a ponto + comportamento fora do nominal).
5. **MC40 sem ABS e sem TC** (`c.abs=0, c.tc=0`) — ordem do Raphael.
6. **Pneu do MC40 recalibrado pelo feedback do Arthur Gama** (piloto do carro real): stint de 1h40 nas 12 Horas com queda de só 2 décimos, gasta pouco, pouca geração de temperatura por pouco arrasto lateral, leve subviração de saída com os 4 iguais. Diagnóstico do superaquecimento: `esquenta=1,9` + janela estreita (7 °C) + queda rápida (15) = pneu de qualy; traseira inguiável porque passava da janela e perdia aderência de repente. Novo: `t_bom 86→92, janela 7→14, queda 15→35, esquenta 1,9→0,9, gasta 2,5→0,8, aero_front 0,42→0,40`. Antes/depois do fator de temperatura: a 110 °C, 0,717 → 0,997; a 120 °C, 0,700 → 0,965. Geração de calor cai a 47%, desgaste a 32%.
7. **Carros novos** (lançamento quarta 30/12): fichas propostas com fonte por dado publicado e (E) no resto — Sigma G5 Evo (980 kg, LT 6.2 450 hp mapa corrida, tanque 100 L, cla 5,44 do downforce publicado de 1.000 kgf a 200 km/h), Vettore P4 (só motor Duratec 2.0 publicado; resto (E)), Spyder (AP 2.0 205 cv/279 Nm, pneus 225/265-540 R13, tanque 100 L regulamento), Aldee GT (K20 aspirado, mín. 800 kg regulamento), MRX aspirado (660 kg vazio, Duratec 2.1 +300 hp, Hewland 6, tanque 92 L). **Não registrados** em `menu.cpp`/`sala.h` ainda: faltam modelos .glb no repo e calibração contra volta real. Fontes principais: nivelandoaengenharia.com.br (Sigma/Spyder/Vettore), ncracing.webnode.page (MRX), regulamentos FGA 2022/2019, dailysportscar.com (Sigma). Entre-eixos/bitolas/torque onde usados são (E) de referência AMS2, marcados no código.

## Proposta de organização (padrão iRacing/ACC/rFactor2/LMU: conteúdo por carro/pista)
```
native/src/
  carros/<carro>.h        física (ficha) por carro      [feito]
  fisica/                 modelos (pacejka, aero, suspensao, termo, drivetrain) [feito]
  som/motores/<motor>.h   som por motor                  [feito: k20]
  som/                    rodagem, fonte, eco, mesa
game/
  carros/<carro>/         modelo .glb + pinturas         [proposto, não movido: binário + caminhos fixos no engine/Godot .import]
  pistas/<pista>/         .trk/.box/.glb/texturas        [proposto, idem]
```
Migração de conteúdo só com o Claude validando build Windows + instalador; mover .glb sem atualizar `engine/src/jogo.cpp`, `menu.cpp` e `.import` quebra o jogo.

## Não mexer sem recalibrar
- Números das fichas IR-18/MC40 (volta real), coeficientes Pacejka padrão, lista de `assina()` no build.py.
- `som/motores/k20.h` é gerado: editar `tools/som/make_motor.py` + `data/som/*.json`, nunca o .h.
- Pontes de compatibilidade de som só saem depois de varrer includes.

## Próximos passos sugeridos
1. CI verde → merge da branch.
2. Registrar carros novos no menu/sala quando os .glb entrarem; calibrar cada um contra volta real (ritmo_test).
3. Som por motor pros carros novos (Duratec, AP, V8) no mesmo padrão do K20.
4. Migração de conteúdo `game/carros|pistas` com validação Windows.

## Instrução de testes (Raphael, 2026-12-28)
Testes **só os necessários** para validar a mudança — sem bateria excessiva nem loop de verificação. Compilar/testar no CI do GitHub, **uma passada por entrega**. Se o CI passar, entrega; não re-rodar por precaução.

## CI: bloqueio de permissão
A integração do Muse não tem permissão de `workflows` no GitHub (403 ao criar `.github/workflows/compilacao.yml`). O workflow pronto está em `docs/compilacao.yml` nesta branch — Raphael ou Claude: mover para `.github/workflows/compilacao.yml` (um commit) e o CI passa a compilar `car.cpp/track.cpp` e rodar `fisica_test` a cada push em `organizacao/**`. Até lá, a compilação desta branch **não** foi validada no CI.
Não testar IA nem qualquer coisa fora do escopo do que está sendo implementado: teste só do que mudou (Raphael, 2026-12-28).

## Vento e clima aleatório (2026-12-28)
- Direção do vento escolhível no menu (Condições > Direção do vento: aleatória ou 8 rumos) e mostrada no HUD (`VENTO 3 NE`, de onde vem). Internamente o vento já existia: `Clima::vdir` sorteado, rajada com direção (`vd_`), efeito no carro (`car.cpp` velocidade relativa ao ar) e na deriva da chuva.
- `Clima::comeca(..., dir)` ganha direção opcional (-1 sorteia); `Clima::rumo(1..8)` converte o menu; `Clima::rosa()` devolve o rumo atual. A direção média roda devagar na sessão (~9°/h (E)).
- Tempo "aleatório" no menu (`Clima::ALEATORIO`): sorteia tipo (pesos (E): seco 65%, chuva 27%, pancadas 8%), temperatura 14–32 °C e vento até ~13 m/s (E). Oval resolve só seco e `comeca` limita tipo > nublado em oval. Online: servidor sorteia e manda o estado pronto (`faz_clima`), cliente não sorteia. Pneu de chuva automático quando o sorteio cai em chuva/temporal/torrencial.
- Teste: `native/tests/clima_test.cpp` (rumo/rosa, aleatório nas faixas, oval seco, deriva limitada), passo novo em `docs/compilacao.yml`.

## Vettore Hayabusa (2026-12-28)
- Cópia/variante do Vettore P4 com motor Suzuki Hayabusa, versão que anda no Gaúcho (Raphael). Ficha em `native/src/carros/vettore_hayabusa.h`, incluída em `car.h` e na assinatura do `build.py`.
- Publicado: Hayabusa 1.340 cm³, 190 cv a 9.700 rpm, 150 Nm a 7.000 rpm, sequencial de 6 integrado (Suzuki); Vettore 600 kg no lançamento. Geração do motor do carro real não confirmada em fonte pública — massa 690 kg com piloto, corte 10.700, relações curtas até 225 km/h são (E). Calibrar contra volta real quando houver; não registrado no menu (falta .glb/pintura própria).
- Física dos carros novos segue o carro de referência: dado publicado com fonte no comentário da ficha, resto (E).

## Clima dinâmico, som por carro e danos 0-100 (2026-12-28)
- "Aleatório dinâmico" no menu: não é sorteio fixo. `Clima::dinamico` evolui na sessão por cadeia de transições entre tempos vizinhos (seco -> nublado -> pancada -> chuva -> abrindo), permanência de ~6-35 min por tipo (E) e mistura suave de 3-10 min entre tipo atual e `destino` (chuva/nuvem interpoladas, células de pancada entram/saem com o peso da transição). Temperatura (`base`) e vento médio (`vbase`) andam atrás de alvos novos a cada troca (chuva esfria, temporal ventila); direção do vento segue rodando devagar. Oval só muda entre secos. Radar do HUD aparece também na transição para chuva. Online: estado vai pronto no `faz_clima` (servidor manda, cliente não sorteia); `sizeof(Clima)` mudou, cliente/servidor precisam da mesma build.
- Som de motor por carro: `native/src/som/motores/perfis.h` (`SomMotor`: turbo, ressonância do escape, grave, brilho, grito, estalo, câmbio). IR18 V6 biturbo e MC40 K20 turbo são os medidos e ficam identidade; Sigma LT V8, Vettore Duratec, Vettore Hayabusa, Spyder AP, Aldee K20 aspirado e MRX Duratec têm parâmetros (E) próprios na mesma síntese por explosão. Aspirado de 4 cilindros não assobia mais turbo (antes todo cyl==4 era tratado como K20 turbo). V8 explode regular (antes caía no desenho do V6). `CarSpec::som` aponta o perfil (ocupa o preenchimento do `cyl`, ficha do fiscal igual); `SoundCar::som` leva até a voz. Quando houver onboard de cada carro, perfil vira tabela medida como a do K20.
- Seletor de danos 0-100% no menu de Condições (antes sim/não): 0 sem dano, 100 dano total como antes, meio escala o modelo existente (asa, toe, furo, amassado, roda arrancada, oficina pelo tamanho do dano). Config `corrida.danos` em % (padrão 100; config antiga 0/1 migra). Interno e rede seguem fração 0..1 (`Car::danos`, `Regras::danos`).
- Testes só do que mudou: `clima_test` ganhou dinâmico (muda de tipo em 6 h, oval seco, fixo não muda) e `som_danos_test.cpp` novo (perfil por carro, dano 0/50/100), passo no `docs/compilacao.yml`. Compilação local de conferência passou; CI segue bloqueado pela permissão de workflows.

## Correção Sigma (2026-12-28)
- O Sigma em questão **não é V8** (Raphael): é o Sigma do Gaúcho, **Audi 1.9 turbo, 4 cilindros**, preparação Overboost, transeixo Ricardo 6 marchas, especificação P2 (Motor On Line, estreia com pole em Tarumã; Nivelando a Engenharia "Sigma P2 G5"). O V8 é o Sigma P1 do Endurance Brasil/G5 Evo — ficha anterior misturou os dois.
- Ficha corrigida em `carros/sigma.h`: cyl 4, potência ~400 cv / torque 520 Nm / corte 7.200 **(E)** (não publicados; ritmo P2, pole 1:00.854 em Tarumã na estreia), massa 980 kg e cla 4,20 (E, asa P2 mais baixa sem DRS). Som: perfil `SOM_SIGMA` virou turbo 4 cilindros (sopro/estalo), sem grave de V8.

## Cambio manual, pneu de rua P4 e Sigma com ABS/TC (2026-12-28)
- **Embreagem + cambio manual em H** no Vettore Duratec (sem motor de moto) e no Spyder, ordem do Raphael. Modelo em `fisica/cambio_manual.h`: pedal com ponto de acoplamento (`emb_ponto .45`, faixa .18, capacidade `emb_cap` por carro, tudo (E)), troca passa pelo neutro levando .26 s (subida) / .30 s (reducao) (E), sem toque automatico na reducao — heel-and-toe e do piloto. Engatar sem abrir a embreagem so tirando a carga na subida ou casando o giro na reducao; forcando, a alavanca recusa, raspa e acumula `Car::cambio_dano` (1 = cambio quebrado no neutro, `cambio_erros` conta). Money shift (reduzir com giro alvo > 105% do corte) tambem danifica. Sem saida automatica nos manuais: largada e patinando a embreagem, calor vai pro `Drivetrain::embreagem` que ja existia. Autopilot usa embreagem + heel-and-toe e patina na saida, senao a IA nao trocava.
- Fontes do tipo de cambio: Spyder pelo regulamento da Super Turismo (Nivelando a Engenharia, temporada 2022): Aldee Spyder 8V ate 2.150 cm3, H de 5 marchas min. 650 kg ou sequencial de 5 min. 685 kg — ficha virou a manual de 5 (`marchas=5`, relacoes (E) reespacadas, topo igual). Vettore: tipo de cambio nao publicado em fonte encontrada; manual em H de 6 e (E) por ordem do Raphael. **Vettore Hayabusa segue sequencial de moto** (`cambio=0`, nao herda o manual da ficha base). `CarSpec::marchas` limita subida/reset/autopilot (antes 6 fixo).
- **Composto de rua dos P4** (`composto=3`, `fisica/pneu_rua.h`, liberado por `CarSpec::pneu_rua` em Vettore, Vettore Hayabusa, Spyder, Aldee e MRX): a P4 nao publica composto (Spyder publica medidas 225/540 e 265/540 R13); fatores sao (E) de pneu de rua esportivo contra o slick — mu .82, pico lateral/longitudinal mais largo (progressivo), relaxacao 1.45 (carcaca mole), trabalho 68 C com janela 20 e queda gentil, esquenta .75, gasta .55 no uso normal mas esfarela acima de ~95 C, molhado melhor que slick e pior que chuva, aquaplanagem .55 do slick. Pneu novo de rua nasce a no maximo 50 C. Falta seletor no menu/pit para escolher o composto 3 na sessao — fisica pronta, UI nao.
- **Sigma tem ABS e TC** (Raphael): `abs=.8, tc=.7` (E, sem dado publicado). ABS/TC nao atuavam na fisica (so existiam na ficha); agora `fisica/eletronica.h` modula o freio da roda que trava e corta torque quando patina, gated pela intensidade — carro com 0 nao muda (MC40 segue sem, como mandado).
- Teste so do que mudou: `native/tests/cambio_rua_test.cpp`, passo em `docs/compilacao.yml`, headers novos na assinatura do `build.py`. Compilacao nao validada no CI (bloqueio de workflows acima) — Claude: mover o workflow e rodar uma passada.

## Tinta e borracha escorregadias na chuva (2026-12-28)
- Parametros que ja existiam, conferidos antes de mexer (sem duplicar): `Piso::adere` (borracha seca +4% no tracado, bolinhas -13%, borracha molhada -16%), `Track::liso` + fator em `car.cpp` (linha pintada -36%, zebra -42% molhadas), `Track::confia` (IA contava -10% generico de molhado) e `chuva_` por composto.
- Ajuste a partir deles (Raphael: "tinta muito escorregadio na chuva assim como a borracha de forma realista"): linha pintada molhada -52% e zebra -58% contra o asfalto molhado ao lado, saturando ja com filme de .08 mm (E); emborrachado molhado -30% no tracado cheio e bolinhas molhadas -10% em `adere()` (E) — na chuva a linha certa e fora do emborrachado, como no real. `confia()` passou a ler borracha/bolinhas a frente com os mesmos numeros e a tratar o composto de rua (3) com os fatores do `pneu_rua.h`.
- Ajuda de troca automatica do jogador (`engine/src/sim.cpp`) respeita `marchas` e pisa na embreagem nos manuais, senao raspava o cambio sozinha.
- Teste so do que mudou: asserts de `Piso::adere` seco/molhado em `cambio_rua_test.cpp`.

## Avaliacao do FFB: o que falta (2026-12-28, pedido do Raphael)
O que ja existe e esta bom: torque de alinhamento fisico (`fy x (trail_mech + trail_pneu)` com trail do pneu saturando perto do limite — o volante alivia), scrub radius com `fx + sin(caster) x fz` por roda (freada torta, zebra e roda travando puxam), divisao pela relacao de direcao, `ffb_ref` por carro, detalhe passa-altas (`det_`), amortecimento na velocidade do volante, soft-clip tanh, ganho/teto/inversao, DirectInput a 1000 Hz com watchdog de 100 ms, fade-in e slew limit. FFB conferido em base real pelo Raphael.
Falta, por prioridade (custo = tamanho da mexida):
1. **Canal de textura/vibracao** (iRacing/ACC/rF2 tem): zebra, grama/brita, flat spot, pulsacao do ABS, batida. Sinal de zebra ja era calculado (`Car::zebra`) e nao chegava no volante. **Implementado o pedaco pequeno e seguro**: zebra + grama dianteira somam no `fx_` do `sim.cpp`, escalados pelo slider de detalhe, sem tocar no torque principal. Flat spot/ABS/batida ficam de proposta (precisam fase/sinal proprio). Custo: pequeno (feito) / medio (resto).
2. **Momento Mz do Pacejka de verdade**: hoje e `fy x trail` aproximado; falta o momento autoalinhante do pneu com carga, pressao, temperatura e cambagem (rF2/iRacing). Custo: medio, mexe na calibracao do volante — validar no volante do Raphael.
3. **Geometria de direcao viva no torque**: caster/KPI jacking, bump steer e convergencia dinamica ja existem na suspensao (`fisica/suspensao.h`) mas nao alimentam o torque; trail e fixo por ficha. Custo: medio.
4. **Elasticidade da coluna/caixa**: torque hoje e algebrico e o angulo de entrada e rigido; falta inercia+amortecimento+flexao da coluna (o que o rF2/iRacing simulam e da o "peso" em transicao). Custo: medio-alto, risco de oscilacao — so com teste no volante.
5. **Direcao assistida por carro** (Sigma/P4 com assistencia, Indy sem): hoje tudo sem assistencia. Custo: pequeno (fator por ficha), mas so com dado do carro real.
6. **Curva de ganho por base / anti-saturacao por carro**: hoje ganho+teto+soft-clip globais e `ffb_ref` por carro; falta perfil por base (direct drive x correia) e telemetria de saturacao por volta. Custo: pequeno-medio.
Nada disso muda a fisica do carro; itens 2-4 mudam a sensacao e pedem o Raphael no volante para aprovar.

## MRX, Aldee e Spyder sem ABS/TC (2026-12-28)
- Raphael: "Mrx, aldee, spyder ninguém tem ABS e tc". Conferido na branch: os três já estavam `abs=0, tc=0` nas fichas (`carros/mrx.h`, `carros/aldee.h`, `carros/spyder.h`); comentário explícito adicionado nas três para não voltar por engano. Vettore Duratec também `abs=0, tc=0` e o Vettore Hayabusa herda da ficha base (`vettore_spec()`), então também sem. Quem tem eletrônica é só o Sigma (`abs=.8, tc=.7` (E)); MC40 segue sem, como mandado antes.

## Som dos outros carros no padrao do MC40 + conferencia de regulamentos (2026-12-28)
Raphael: "Capture os sons mantendo o padrão do mc40 para os outros carros procurando onboard
deles com motor similar" + "Confere os regulamentos das categorias de todos os carros e vê se
tem algo fora" + MRX "na p3 mesmo, motor aspirado". Audio de terceiros nao entra no repo:
referencia so calibra o sintetizador (`native/src/som/motores/perfis.h`), valores (E) ate
haver onboard proprio medido como o do MC40 (sujeira e parte, carro na frente dos efeitos,
troca audivel). Fontes por carro nos comentarios do `perfis.h`: Sigma sem onboard limpo
(similar Audi 20v turbo de prototipo), Vettore Duratec sem onboard (similar Caterham Duratec
onboard), Hayabusa similar Radical SR3 onboard, Spyder onboard/shakedown do proprio carro em
Taruma, Aldee sem onboard (similar K20 aspirado 9.000 rpm onboard), MRX onboard do proprio
carro no Velopark. Sequencial (Sigma Ricardo, Aldee/MRX Hewland, Hayabusa) com pancada de
cambio maior que H manual (Vettore, Spyder); aspirado nao assobia turbo; so Sigma e turbo
alem dos medidos IR18/MC40 (identidade, intocados).

Regulamentos conferidos contra as fichas (fonte por item; resto (E)):
- **IR18 (IndyCar)**: V6 2.2 biturbo, 12.000 rpm, tanque 18,5 gal = 70 L, hibrido ~60 cv
  (Honda Racing), sem ABS/TC, sequencial 6 paddle — ficha confere (900 kg com piloto do
  manual; potencia por pressao de turbo (E)).
- **MC40 (Super Turismo GT)**: K20 turbo, Sadev 6, sem ABS/TC (Raphael); massa 820 kg e
  calibrada contra volta real — nao mexer por tabela generica de GT (BoP/restritor (E)).
- **Sigma**: P1 do Gaucho Endurance 2025 na especificacao P2 do Endurance Brasil (Nivelando,
  regulamento 2025); Audi 1.9 turbo na familia 4 cil. 20V turbo ate 2.0 da P1 EB 2024;
  Ricardo 6; ABS/TC por ordem do Raphael (intensidade (E)); massa/tanque/potencia (E).
- **MRX P3 aspirado** (decisao do Raphael): P3 do Gaucho 2025 = multiválvulas aspirado,
  motor de moto e Stock Car (Nivelando) — Duratec 2.1 aspirado confere; **corrigido**:
  `pneu_rua` 1 -> 0 (P3 anda de slick; composto de rua era justificativa de P4). Sem ABS/TC.
- **Vettore Duratec**: **corrigido o enquadramento** — P4 so aceita 2 valvulas/cilindro
  (Nivelando 2025) e o Duratec e multiválvulas; o carro correu de P4 ate 2024 e foi pra GT2
  em 2025. Ficha/comentario ajustados; H manual (E, ordem do Raphael), sem ABS/TC.
- **Vettore Hayabusa**: **corrigido o enquadramento** — motor de moto e P3 no Gaucho 2025
  (Nivelando), nao P4. Sequencial integrado da moto, sem ABS/TC.
- **Spyder P4**: AP 8V ate 2.150 cm3 confere com P4 (2 valvulas/cilindro); H de 5 marchas
  min. 650 kg ou sequencial 5 min. 685 kg (Super Turismo 2022, Nivelando) — ficha manual
  760 kg com piloto e tanque 100 L conferem. Sem ABS/TC.
- **Aldee GT (Super Turismo RS)**: multiválvulas ate 2.100 cm3, min. 800 kg, pneu aro 13
  livre (regulamento ST 2019, FGA) — ficha 860 kg com piloto confere; K20 aspirado, Hewland
  sequencial, sem ABS/TC (Raphael). Tanque 90 L (E).
- Combustivel: Endurance Brasil admite gasolina podium, etanol ou mistura 50/50 (Nivelando
  2024); consumo (`queima`) dos carros novos segue (E) no padrao da ficha ate medir stint.
Teste so do que mudou: asserts novos em `native/tests/som_danos_test.cpp` (MRX sem rua,
Spyder H5 com rua, relacoes de cambio/grito dos perfis). CI segue bloqueado (workflows).

## Cockpit por carro, reorganizacao, grafico, FFB, setup e skills (2026-12-28)

Raphael: "Cockpit de cada carro nao pode ser na engine, tem que ser em cada carro, o
projeto como um todo demanda uma reorganizacao" + "Avalie coisas que faltam no grafico"
+ "O que foi analisado e falta corrija e implemente" + "Ffb" + "Elabore melhor a parte
de setup" + converter as skills pra pasta do Claude.

**Cockpit/conteudo**: `conteudo/cockpit.h` (interface) + `conteudo/carros/<id>/cockpit.h`
(8 carros) + `conteudo/carros/registro.h` e `conteudo/pistas/registro.h` +
`conteudo/README.md`. Engine (`painel.cpp`) so desenha: layouts Indy/FT preservados,
digital/analogico generico pros demais com cor/leds/ABS-TC do descritor (nao herdam
mais o FT do MC40). Jogo resolve pelo id do carro. Pendente de migracao (motivo:
quebra build/instalador ou servidor): fichas e perfis de som seguem em `native/src`
(nucleo compartilhado com servidor), .glb/pinturas em `game/models|textures`,
`CARROS`/`PISTAS` do menu ainda nao leem dos registros, carros novos sem .glb/menu.

**Grafico auditado** (ja tinha: HDR MSAA4, CSM 4 faixas, oclusao de contato meia
resolucao, bloom 6 niveis, exposicao automatica, filme ACES, vinheta, dither, espelho,
farol/lampadas, grama, spray/fumo, vidro/bafo, piso vivo, detalhe adaptativo).
Implementado: nitidez adaptativa leve (CAS) na passagem final. Falta, por impacto/custo
e grande demais pra esta passada: TAA/upscaling temporal (mata cintilacao, libera
orcamento; exige vetor de movimento + historico), spray/particulas em meia resolucao,
reflexo de ambiente/IBL de verdade (hoje so poca com quadro anterior), sombra de
contato/PCSS, nevoa volumetrica, motion blur/DOF de replay, HDR de saida e
multi-monitor/VR. Ray tracing so depois disso, medido.

**FFB implementado** (`native/src/fisica/ffb.h`, ganhos ajustaveis, sensacao fina o
Raphael valida no volante): Mz do Pacejka (trail some com rho e kappa), geometria de
direcao viva (scrub/caster/trail andam com curso e cambagem), canal de textura completo
(zebra + grama/brita/terra + flat spot), elasticidade da coluna (mola-amortecedor,
rigidez por carro), assistencia por carro (`ffb_assist` nas fichas, (E)) e perfil por
base no menu (Logitech/Thrustmaster/Fanatec/Moza-Simagic, preset de partida ajustavel).

**Seletor de composto de rua**: opcao "rua (P4/GT)" no menu de condicoes; a fisica so
aceita onde a ficha libera (`pneu_rua`), senao cai pra duro.

**Setup elaborado**: alem de asa/mola/amortecedor/marchas/freio, agora barras,
cambagem, convergencia, altura, pressao, diferencial e mapa do motor — limites e
conta unica em `native/src/fiscal.h` (`ACERTOS`/`acerta`, servidor confere igual),
presets Fabrica/Chuva/Classificacao/Endurance, salvar por carro+pista
(`config/setups/<carro>/<pista>/acerto`, setup antigo so por carro ainda carrega).
Atencao: `ACERTOS` cresceu, o vetor de acerto da rede muda de tamanho (assinatura separa).

**Skills do Claude** (`.claude/skills/`): `pista-anti-loop` e `assets-fieis-referencia`
convertidas das skills do projeto, mais `fisica-por-carro`, `som-por-onboard` e
`testes-so-necessarios`. As existentes (corrida-ia, desempenho, modelagem-3d, pista,
publicar) ficam como estavam.

Testes so do que mudou: `cockpit_test`, `ffb_test`, `setup_test` + passos em
`docs/compilacao.yml`. CI segue bloqueado pela permissao de workflows.

Som separado por carro (correcao do Raphael): perfil de cada carro em `native/src/som/motores/<carro>.h`, interface em `perfil.h`, `perfis.h` virou so registro. Valores e fontes preservados.

## Som MRX x Sigma — correcao 2026-12-28 (Raphael: "ta igual o Sigma")

Causa: nao era registro (SOM_MRX -> som_mrx() certo, turbo=false). Era referencia
errada + parametros quase iguais. O onboard citado pro MRX
(youtube.com/watch?v=EDVELVaOP1w, MRX #12 Velopark) e do MRX Audi 20v TURBO de
2013 (Blog do Passatao), nao Duratec aspirado — perfil calibrado em cima de carro
turbo, valores colados nos do Sigma (grave 1.08x1.10, brilho 1.08x1.0). E a base
de onda de todo 4 cilindros e a tabela K20 medida; o perfil so mexe em EQ/grito/
ressonancia/estalo/sopro, entao parametro parecido = som parecido.

Referencia certa do MRX: #65 Duratec aspirado onboard Taruma
(youtube.com/watch?v=UILo3N07AMc; Blog do Passatao 04/2013, "cambeia a 8 mil
rpm") + ficha NC Racing (Duratec 2.1, +300 hp a 7.500 rpm, Hewland FTR200).
Medido no onboard a ~6.900 rpm: centroide ~2,6 kHz, ~32% da energia acima de
2 kHz (inclui vento do cockpit aberto). Previa antiga do jogo: centroide
1.103 Hz, 11,8% acima de 2 kHz; Sigma 856 Hz, 8,4%.

Reajuste (E): MRX aspirado cru — turbo=false garantido, ressonancia 1.18,
grave .72, brilho 1.55, grito 1.50, estalo 1.15, cambio 1.15. Sigma turbo
abafado — ressonancia .90, grave 1.18, brilho .82, grito .70, estalo .95.
Previa regenerada pelo RaceSound da branch: MRX centroide 1.339 Hz e 16,4%
acima de 2 kHz contra Sigma 827 Hz e 7,8% — contraste audivel, sem perseguir
o vento do onboard real. Teto: base K20 compartilhada; salto de verdade e
tabela de ordens propria por motor, com onboard/gravacao de cada carro.

## MRX por gravacao — teste sample-based (Raphael, 2026-12-28)

Pedido: capturar audio de onboard do MRX, dissecar em .wavs de cada momento
(loops por giro/carga, como normalmente e), programar o MRX especificamente pra
usar gravacao em vez de sintetizar, e testar.

Feito como TESTE, so no MRX:
- Fonte: onboard MRX #65 Duratec aspirado Taruma (youtube.com/watch?v=UILo3N07AMc).
  Giro medido por pente de harmonicos da frequencia de explosao (rpm/30) a cada
  0,1 s; trechos estaveis de 1,2 s viraram loops com crossfade de emenda
  equal-power 200 ms, passa-alta 70 Hz, normalizados -12 dB RMS.
- Loops dissecados (locais, FORA do repo): on 4200/5000/5800/6500/7100/7800,
  off 5000/6000/7000 — convencao mrx_<rpm>_on|off.wav em game/som/mrx/
  (gitignore). Abaixo de 4200 o pitch desce do loop mais baixo (sem trecho limpo
  de giro baixo com carga no onboard; lenta e pitch, nao gravacao).
- Codigo: native/src/som/motores/mrx_gravado.h (le WAV PCM16/24/float, mono ou
  estereo, reamostra pra 48 kHz; pitch = giro/giro do loop; crossfade
  equal-power entre faixas vizinhas em log(rpm) e entre on/off pela carga).
  RaceSound: so SOM_MRX usa, no board(); procura game/som/mrx, som/mrx,
  ../game/som/mrx uma vez, ou carrega_mrx_gravado(pasta). Sem .wav = fallback
  automatico no sintetizador atual. No caminho gravado nao entram estalo nem
  grito/descarga sintetizados (a gravacao ja tem). Outros carros intocados.
- Teste: native/tests/mrx_gravado_test.cpp (loops sinteticos: carga on/off,
  pitch abaixo da faixa, fallback sem arquivo) + passo em docs/compilacao.yml.
  Previa pelo RaceSound headless: centroide ~3,0-3,2 kHz e ~42% acima de 2 kHz
  (contra 1.339 Hz/16,4% do sintetizado) — a sujeira/vento do cockpit aberto
  vem junto, como no padrao MC40.

TETO / PROBLEMA: audio de terceiro nao entra no repo MIT como asset
distribuivel — por isso nenhum .wav capturado foi commitado, so o codigo do
caminho sample-based. O teste prova o metodo; o asset final precisa de
gravacao propria/autorizada (ideal: dyno ou volta com microfone fixo, varredura
de giro com e sem carga + lenta). Limites do metodo com onboard de corrida:
vento e cambio/rodagem presos no loop, giro baixo sem trecho, loop de 1,2 s
pode denunciar repeticao em giro constante longo.

## MRX gravado: menos eco (2026-12-28, ordem do Raphael)

- Raphael ouviu a previa sample-based e pediu "menos eco": a gravacao ja traz
  o ambiente do cockpit aberto, e o eco sintetizado por cima duplicava.
- sound.h: helper mrx_gravado(Voice). No caminho gravado (so SOM_MRX com
  loops carregados; fallback sintetizado e outros carros intocados):
  eco de muro/arquibancada/ambiente (amb4_) a 15% no render(), reflexos
  curtos da cabine .28 -> .05 e cama de ar sintetizada a 30% na saida().
  Valores (E), a validar no ouvido dele; o nivelador compensa o volume, o
  que cai e a cauda.
- Previa regenerada pelo RaceSound headless com os 9 loops locais.

## MRX gravado: cambio e reducoes (2026-12-28, ordem do Raphael)

- Raphael: "falta cambio, reducoes". No caminho gravado nao havia pancada de
  engate (clk era 0 pra cyl 4, heranca do MC40) nem punta-tacco audivel.
- sound.h: troca do MRX gravado arma clk (.55 sobe / .45 desce) e o board()
  soma o knock() existente x cambio do perfil (1.15) x .30 — engate seco +
  pancada da caixa quando o torque volta (+50 ms). Sintetizado discreto: nao
  ha trecho limpo isolado de troca no onboard pra capturar.
- Reducao: durante o blip (.17 s) o loop toca com giro +4,5% e carga +.25
  (punta-tacco), por cima do crossfade on/off que ja existia. Valores (E).
- Eco reduzido da entrega anterior mantido; outros carros e fallback
  sintetizado intocados. Previa regenerada pelo RaceSound headless.

## MRX gravado: sem morrida, sem apito + loops do dinamometro (2026-12-28)

- Raphael ouviu a previa: "tem uma morrida de giro antes da troca e um som
  meio de apito ou vento que nao combina". Causas medidas:
  (1) morrida: glide de .19 s do v.rpm (heranca K20) + mergulho de carga
      (.30) e volume (.84) por .10 s na troca — sequencial nao morre assim;
  (2) apito: pico tonal ~8,6 kHz (+6 a 8 dB) nos loops do onboard MRX #65
      (camera/vento do cockpit aberto), varrido pelo pitch; mais vento e
      cama sintetizados por cima da gravacao.
- sound.h (so caminho gravado): giro segurado no topo durante o corte
  (~40 ms) e queda curta (~45 ms) pra marcha nova; corte de subida
  .074 -> .045 s; flat shift com carga >= .55 e volume so a .88 durante o
  corte; vento sintetizado a 25% e cama de ar a 15% (era 30%); vel_
  atualizado no branch gravado (cama lia valor de outro carro).
- mrx_gravado.h: passa-baixa 2 polos ~6,5 kHz na saida do loop (mata o
  apito varrido, sujeira boa fica). Valores (E), validar no ouvido.
- Fonte limpa mandada pelo Raphael: "Fiesta + Duratec 2.0 no Dinamometro"
  (youtube.com/shorts/1rF3X7iPIkM, noname raceteam) — outro Duratec
  aspirado, NAO e o MRX, sem vento de pista. Puxada 2.700 -> ~7.800 rpm em
  10,5 s + desaceleracao. Dissecado local: 7 loops on (3000..7500) e 2 off
  (4500/5500, da desaceleracao), giro achatado por warp de tempo
  (dtau/dt = centro/rpm), crossfade de emenda .2 s, -12 dB RMS. Loops do
  onboard guardados em backup local. Audio de terceiro fora do repo.
- Previa regenerada pelo RaceSound headless com os loops do dino: giro sobe
  a ~7.730 e cai direto a ~5.610 na troca (sem morrida); centroide
  309 -> 1.097 Hz e energia >2 kHz 1,3% -> 12,2% (dino e limpo/brilhante,
  onboard era abafado). mrx_gravado_test ok local; CI segue bloqueado pela
  permissao de workflows.

## Aldee K20 gravado: mesmo metodo sample-based (2026-12-28)

- Raphael mandou experimentar o metodo no K20: "Budget K24/K20 Frankenstein
  Build Dyno Pulls" (youtube.com/shorts/r87Z8JzjLfA, Diymike) — K20/K24
  aspirado no dinamometro, nao e o Aldee; puxada limpa ~4.800 -> 9.600 rpm.
  Carro correspondente: Aldee K20 aspirado (MC40 e K20 turbo, som medido
  proprio, nao mexe).
- Codigo generalizado: SomGravado (alias SomGravadoMRX) com prefixo de
  arquivo por carro; sound.h ganha aldee_gravado_ + carrega_aldee_gravado(),
  lazy load de game/som/aldee/ (gitignore), e todo o tratamento do caminho
  gravado (corte curto sem morrida, knock Hewland, punta-tacco, eco/vento/
  cama reduzidos, passa-baixa anti-apito) vale pros dois. Fallback no
  sintetizador sem .wav; outros carros intocados.
- Loops locais dissecados do dino: 6 on (4500..9200) e 3 off (5000..7000,
  da desaceleracao), warp de giro + crossfade + -12 dB RMS. Audio de
  terceiro fora do repo. Previa pelo RaceSound headless (roteiro Aldee,
  corte 9.000) gerada; mrx_gravado_test ok e previa do MRX regenerada sem
  regressao. CI segue bloqueado pela permissao de workflows.

## APROVADO pelo Raphael + compilacao + outros branches + cockpit MC40 (2026-12-28, noite)

- Raphael aprovou a nova arquitetura de som: "Aprovada nova arquitetura de
  som, avise o Claude sobre. Junto tudo que voce fez e faca a compilacao".
  Arquitetura aprovada: som por carro em arquivo proprio
  (native/src/som/motores/<carro>.h, perfil.h interface, perfis.h so
  registro); sample-based por carro onde houver gravacao (MRX Duratec e
  Aldee K20, loops .wav locais por giro/carga em game/som/<carro>/, fora
  do repo MIT, gitignore), fallback automatico no sintetizador sem .wav;
  caminho gravado com menos eco, cambio/reducoes, sem morrida e sem
  apito; externo (MIC_TRACK, Doppler/distancia) e completo de cockpit
  (MIC_COCKPIT, com a sujeira) pelo mesmo RaceSound. Asset final precisa
  de gravacao propria/autorizada; audio de terceiro nao entra no repo.
- Resumo da branch (32 commits sobre a main 895549e, main intocada):
  organizacao fisica/som/cockpit por carro; Pacejka completo + aero por
  mapa + suspensao por geometria + termodinamica + drivetrain elastico;
  fichas dos carros novos com fonte/(E) e regulamentos conferidos (MRX P3
  aspirado de slick, Vettore Duratec GT2, Hayabusa P3, Sigma Audi 1.9
  turbo com ABS/TC, MRX/Aldee/Spyder/MC40/Vettore sem ABS/TC); vento
  escolhivel + clima aleatorio dinamico; danos 0-100; cambio manual +
  embreagem Vettore/Spyder; pneu de rua P4/GT; tinta/borracha
  escorregadias na chuva; FFB completo; setup elaborado; skills em
  .claude/skills; som sample-based MRX/Aldee.
- Compilacao feita headless no Linux (g++ -std=c++17, como o CI faria):
  nucleo car.cpp/track.cpp OK; fisica, clima, ffb, som_carros,
  mrx_gravado e setup OK de primeira. A compilacao achou 3 falhas reais,
  corrigidas neste commit: literal 0f invalido nos cockpits ir18/mc40;
  som_danos_test com assert velho (MRX grita mais que Aldee apos o
  reajuste medido); cambio_rua_test com assert velho (MRX P3 de slick,
  pneu_rua=0). Depois da correcao os 9 testes do docs/compilacao.yml
  passam. Engine DX12 (jogo.cpp/painel.cpp) NAO compila no Linux
  (d3d12.h) — so Windows/CI valida; workflow pronto segue em
  docs/compilacao.yml aguardando mover pra .github/workflows/ (integracao
  sem permissao de workflows).
- Outros branches do repo (conferencia 2026-12-28, pergunta do Raphael
  "tinha mais trabalhos a serem compilados de outros branches, foi tbm?"):
  NAO foram integrados nesta branch — ela nasceu da main. Inventario:
  beta/pastas (6aa0e79) e a linha dele beta/0.6.1, modelo/tripo-carros,
  modelo/sigma-g5, modelo/mrx, modelo/tripo, release/0.6, otim/tudo
  (otim/cpu+gpu+dados) ja estao todos dentro do beta/pastas (pastas por
  carro/pista, modelos Tripo Aldee/Vettore, Sigma G5, MRX com maos que
  acompanham o volante, otimizacoes, instalador 0.6.1 beta). Fora do
  beta: modo/multicarros-taw8aj (005eee8, 1 commit sobre a main: grid
  misto por classe/campeonatos gauchos) e esta branch. som-gases ja e
  ancestral da main. Ou seja: o trabalho do Claude esta no beta/pastas,
  o desta branch esta aqui, e o multicarros esta solto — juntar os tres
  e integracao com conflito esperado (pastas novas x carros/fisica/som
  por arquivo), nao merge cego. Ficou de fora da compilacao por isso;
  compilar o beta e o multicarros e passo da integracao, no Windows/CI.
- Cockpit MC40 (Raphael: "falta corrigir o cockpit do mc40 que ta
  defasado com o boneco fixo generico"): descritor ganha campo piloto
  (0 generico fixo, 1 bracos animados, 2 sem boneco); MC40 piloto=0 e a
  engine esconde helmet/headpad/piloto e manga/ante/punho/luva fixos nas
  vistas de dentro (cockpit e camera alta) quando o modelo nao tem
  bracos animados — de fora o boneco continua. O que falta e modelo 3D:
  MC40 com bracos nos nos manga/ante/punho/luva (a engine ja anima via
  move_bracos, como o MRX da beta) e painel FT no modelo; isso e
  bancada Claude/Tripo, nao codigo daqui.
- Previas K20 geradas pelo RaceSound headless com os 9 loops locais do
  Aldee: externo (passagem a 12 m, Doppler) e completo (cockpit com a
  sujeira), mesmo metodo das do MRX.
