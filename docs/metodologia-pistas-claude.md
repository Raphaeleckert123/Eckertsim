# Metodologia de pistas — contexto pro Claude (Eckertsim)

Pesquisa e síntese de 29/12/2026, a pedido do Raphael. Complementa — não substitui —
`.claude/skills/pista/SKILL.md` (fatos por pista, ordem de bake) e
`.claude/skills/pista-anti-loop/SKILL.md` (orçamento de correções, checkpoint visual,
regressão proibida). Aqui fica o **método geral**: fontes e precisão declarada,
centerline, banking/camber, zebra/escape, pit lane, validação e o que falta de
relevante pra simulação em geral, priorizado e implementável.

Regra que atravessa tudo: **referência só analisa, nunca importa asset.** Foto aérea,
satélite comercial, onboard, mapa de evento e pista de outro jogo (AMS2, AC etc.)
servem para medir, comparar e corrigir forma. Nenhum pixel, malha, textura ou dado
deles entra no jogo ou no repositório. O que entra é dado com licença compatível
(OSM/ODbL com crédito, USGS/NAIP domínio público, ANA/IEDE-RS/Copernicus com citação —
ver `TERCEIROS.md`) e geometria construída aqui a partir de medida.

Modelagem fina é bancada do Claude/Tripo. Este documento é para o Claude melhorar
em pista: método, números e armadilhas, não uma ordem de modelar.

## 0. Onde o projeto já está (não reinventar)

- 4 pistas: Tarumã, IMS (oval), St. Pete e Long Beach (rua), em `game/pistas/<nome>/`
  com `.trk` (superfície da física), `.box` (pit lane/vagas/limites em `s`) e GLB visual.
- Física da pista (`native/src/pista/track.h`): B-splines cúbicas C2 em `s`×`lat`,
  colunas por fatia (linha, velocidade de referência, muros, grama, altura/largura de
  zebra), mapa de pavimento (grama/asfalto/brita/terra), piso vivo (`piso.h`:
  borracha, bolinhas, água escorrendo, valeta de canto), clima (`clima.h`).
- Pipeline geo em `tools/geo/`: `fetch*.py` (OSM + 3DEP + NAIP), `lidar_pista.py` /
  `confere_laser.py` / `encaixa.py` (rua), `pista_laser.py` (IMS só no laser público),
  `taruma_eixo.py` (curvatura regularizada), `bake_*.py`, `quality.py` (RMS por faixa
  de comprimento de onda), `solo*.py`, `entorno_*.py`.
- Ou seja: o projeto já faz o caminho certo (medir → eixo → seções → bake → conferir).
  O que falta é **formalizar precisão por elemento, validação automática e fechar
  buracos conhecidos** (seção 9), não trocar de método.

## 1. Fontes: hierarquia e precisão que cada uma sustenta

Precisão declarada é por elemento, nunca um número único pra pista inteira. A fonte
manda no teto: resolução de imagem não é acurácia de posição, e DEM de 30 m não
sustenta banking de curva.

| Fonte | O que sustenta | Precisão honesta | Uso aqui |
|---|---|---|---|
| Laser terrestre dedicado (scan tipo iRacing) | superfície, ondulação, camber, zebra | milimétrico **relativo** na superfície; o registro entre estações manda no absoluto | não temos; é o teto de referência, não meta |
| LiDAR aéreo público (USGS 3DEP QL2) | relevo, muros, meio-fio, alturas | RMSEz 10 cm, DEM 1 m, ≥2 pts/m² (QL1/QL0: 10/5 cm, DEM 0,5 m) | IMS/St. Pete/Long Beach — melhor fonte aberta que existe |
| Foto aérea ortorretificada (NAIP) | planta: bordas, zebra, pintura, prédios | GSD 60 cm, acurácia horizontal ±4 m declarada | medir forma relativa; ancorar no laser/OSM |
| OSM (`highway=raceway`, muros, prédios) | centerline inicial, entorno, nomes | variável: metro a dezenas de metros conforme o mapeador | esqueleto e entorno; **ODbL**: crédito + share-alike da base derivada |
| DEM nacional/regional (ANA 2,5 m, IEDE-RS) | perfil longitudinal grosso, entorno | metros | Tarumã: relevo sim, banking não |
| Copernicus GLO-30 / SRTM / Topodata | horizonte e entorno distante | GLO-30: LE90 < 4 m, grade 30 m, é DSM (inclui árvore/prédio); Topodata 30 m RMSE ~6 m | só fundo/horizonte; nunca superfície de pista |
| Satélite aberto (Sentinel-2 10 m, Landsat 30 m) | contexto, mudança ao longo do tempo | 10–30 m/px | não mede pista; no máximo confere existência/época |
| Satélite comercial (visualização) | planta fina, pintura, zebra | sub-metro de pixel, acurácia absoluta de metros sem controle em solo | só medir/comparar; pixel não entra no repo |
| Onboard / foto em solo | altura de muro, função, sequência de marcos, banking percebido | qualitativo + ângulos | corrige o que a planta não mostra |
| GPS do carro / telemetria pública | linha, velocidade por trecho, tempo de volta | 2–5 m posição (GPS comum) | validar ritmo e linha, não geometria fina |
| Drone fotogrametria com GCP/RTK | planta + relevo local | cm–dm com controle; sem controle, metros e deriva | futuro, se o Raphael voar; sem GCP declarar metro |

Armadilhas de fonte:

- **DSM ≠ DTM.** GLO-30/SRTM leem telhado e copa. Em rua, o DEM "sobe" no prédio e
  no túnel lê o morro acima. Ponte/túnel: rampa linear entre portais, nunca o DEM cru.
- **Data da fonte é parte da ficha.** Pista muda (recapeamento, zebra nova, muro).
  Scan/foto é foto de um ano: declarar ano adotado e divergências entre fontes.
- **Zoom além da resolução real não é resolução.** Tile interpolado/placeholder não
  vira medida.
- **Licença antes do download.** OSM = ODbL (crédito + base derivada na mesma
  licença); NAIP/3DEP = domínio público; Copernicus/ANA/IEDE = citação. Registrar em
  `TERCEIROS.md` na mesma entrega, não depois.

### `precisao.json` por pista (proposta, ainda não existe)

Um arquivo por pista, elemento a elemento, lido por humano e por teste:

```json
{
  "pista": "taruma", "configuracao": "2026, sentido horário", "s0": "linha de chegada sob o PSDP",
  "elementos": {
    "centerline": {"fonte": "foto aérea + eixo regularizado", "precisao_m": 1.5, "ano": 2025},
    "largura":    {"fonte": "foto aérea", "precisao_m": 0.5},
    "perfil_z":   {"fonte": "ANA 2,5 m + onboard", "precisao_m": 1.0},
    "banking":    {"fonte": "estimado por onboard", "precisao_graus": 1.5},
    "zebra":      {"fonte": "foto aérea", "precisao_m": 0.3},
    "pit_lane":   {"fonte": "onboard + foto", "precisao_m": 1.0}
  },
  "esquematico": ["postos fiscais 500 e 1235", "alturas de arquibancada"]
}
```

Sem GNSS/RTK ou laser dedicado, a palavra é **metro**, não centímetro. Quem lê a
ficha sabe exatamente onde pode confiar e onde é esquema.

## 2. Centerline: o eixo manda em tudo

Tudo deriva do eixo por offset perpendicular local (muro, zebra, escape, pit lane,
grid, setores, linha da IA). Paralelo construído alinhado aos eixos do mundo deriva
— lição do Velopark já registrada na skill anti-loop (35,8 m de deriva lateral).

Método:

1. **Ficha antes do desenho**: extensão publicada, nº de curvas, sentido, largura por
   trecho se houver, configuração/ano, divergências entre fontes declaradas.
2. **Eixo bruto** da melhor fonte de planta (OSM `raceway`, traço sobre foto, laser).
   Em rua, o OSM mistura via pública e trecho de corrida: montar por waypoints
   ordenados sobre o grafo de vias, remover esporas de ida-e-volta, conferir sentido.
3. **Limpeza com curvatura projetada**, não suavização cega: pista real é reta +
   arco + transição. O `taruma_eixo.py` já faz o certo — curvatura livre mas com
   sinal por trecho e regularização L1 da 2ª diferença (a taxa de variação muda em
   poucos pontos, como pista projetada). Generalizar esse ajuste pras outras pistas
   em vez de gaussianizar o eixo (gaussiana corta ápice e encurta a volta).
4. **Transição de curvatura (clotoide)**: curvatura crescendo linear com `s` entre
   reta e arco é o que o piloto sente como entrada progressiva; salto de curvatura
   vira tranco de volante/FFB e pico de aceleração lateral. Ao ajustar, penalizar
   `dk/ds` alto fora das transições intencionais (chicane de rua pode ser seca —
   declarar, não suavizar por reflexo).
5. **Reamostrar por comprimento de arco** com `ds` constante (hoje 2 m na física).
   `ds` decide a menor ondulação representável: com 2 m, onda abaixo de ~6–8 m é
   atenuada/aliasing. Ondulação fina (ruga, remendo) entra como canal separado de
   rugosidade (`rug` no `.box`, ISO 8608 no FFB), não forçando o eixo.
6. **Fechamento**: erro de fechamento do loop e comprimento total contra o publicado
   (alvo: dentro de ~0,5–1%; acima disso, o eixo está cortando ou sobrando curva).
   `s=0` na linha de chegada real, conferido em foto + onboard antes de qualquer
   tabela — grid deslocado invalida box, setores e eco.
7. **Largura como perfil**, esquerda e direita separadas (`inner`/`outer` por fatia,
   como já é): largura muda em reta de largada, zona de frenagem e rua. Transição de
   largura gradual (guia FIA: mudança o mais gradual possível); degrau de largura é
   defeito de bake, salvo onde a rua de verdade estreita.

## 3. Perfil longitudinal e banking/camber

São três canais independentes por `s`, e misturar os três é o erro clássico:

- `z(s)` — altura do eixo (perfil longitudinal);
- `bank(s)` — inclinação transversal (banking positivo pra dentro da curva;
  camber de drenagem é o caso pequeno, 1–2% ≈ 0,6–1,1°, geralmente pra fora);
- seção transversal — forma entre as bordas (concavidade, coroa, valeta de canto).

Regras:

- **Banking se mede ou se declara estimado.** DEM de 30 m não resolve seção de 12 m;
  DEM 1 m (3DEP) resolve inclinação média da seção, não ruga. Sem laser, banking sai
  de onboard/foto + física da curva, marcado (E) com incerteza em graus.
- **Fórmula de sanidade**: velocidade de equilíbrio sem atrito `v = sqrt(R·g·tanθ)`.
  Se o banking adotado implica equilíbrio muito acima/abaixo da velocidade real da
  curva, desconfiar da medida. Guia FIA pra circuito novo: banking até ~5,7° sem
  exceção especial (Zandvoort 18–19° é exceção); oval americano é outro regime
  (10–30°+) e se mede no laser, não se chuta.
- **Transição de banking tem comprimento**: entrar/sair do banking ao longo da
  transição de curvatura, não em degrau. Taxa prática de conferência: mudança de
  inclinação por metro (`dbank/ds`) — pico localizado = tranco de transferência de
  carga. O `quality.py` já mede inclinação por faixa de onda; usar como portão.
- **Grade longitudinal**: reta de largada ≤2% (guia FIA); evitar mudança de grade em
  zona de frenagem forte e em curva de aceleração — se a pista real tem, reproduzir
  e declarar, não "corrigir".
- **Drenagem é geometria**: crossfall de 1–2% decide pra onde a água corre. Como o
  piso vivo já escoa pelo relevo, banking/camber errado = poça no lugar errado.
  Conferir sinal do camber em reta (pra fora, via de regra) antes de culpar o shader.
- **Sem exagero vertical.** Relevo de entorno em escala 1:1; morro exagerado muda
  referência visual de frenagem e horizonte.

## 4. Zebra, escape e barreira: seção transversal completa

Desenhar a seção por tipo de trecho (ápice, saída, reta, rua) antes da malha:
`pista | linha branca | zebra | concreto/grama | escape | barreira | cerca/alambrado`.

- **Zebra é perfil, não pintura.** Tipos: plana (usável, quase flush), serrilhada/
  rumble (ranhura que vibra — aqui `rib` + `ffb_zebra`), elevada e sausage (dissuasor
  além do limite, ~50 mm típico em F1, até ~120 mm no limite citado pela FIA; lança
  carro baixo — usar só onde a pista real tem). Altura, largura e ranhura por zebra,
  medidos: em Tarumã a do Laço tem 0,35 m e "zebra mais larga é mais baixa" (skill
  pista). Zebra genérica de largura única é o sinal mais visível de pista falsa.
- **Física e visual da zebra têm de coincidir** (altura/largura na coluna do `.trk` =
  malha desenhada). Zebra visual sem física (ou o contrário) quebra confiança no FFB.
- **Escape por velocidade de saída**: brita (desacelera e pode atolar/capotar se
  entrar de lado), grama (pouco atrito, molhada vira sabão), asfalto (preserva o
  carro, convida abuso de limite — compensar com limite de pista julgado, seção 9).
  Profundidade e distância até a barreira crescem com a velocidade do trecho; em rua,
  escape é a rua que segue reto, na mesma largura, com pneus no fundo — nunca alargar
  a curva inteira (já é regra na skill pista).
- **Barreira por energia**: SAFER/espuma onde o impacto é rasante e rápido (oval),
  fileiras de pneu onde é frontal e lento, concreto atrás do pneu, alambrado onde há
  público. Distância da borda ao muro é dado por `s` e lado (`walls()`), conferida
  contra foto — muro perto demais encurta escape e muda a linha.
- **Limite de pista é regra + geometria**: linha branca define; zebra/escape punem.
  Se o escape de asfalto não custa tempo, o julgamento tem de custar (volta inválida).

## 5. Pit lane: segunda centerline, não enfeite

- **Rota provada, não chutada** (hierarquia já na skill anti-loop): onboard de
  entrada/saída > regulamento (limite, rota) > satélite > foto em solo > mapa de
  evento. Entrada, via, vagas (passo medido nos prédios), saída e reentrada; rota
  que corta grama está errada.
- **Geometria**: entrada com zona de desaceleração sem kink de direção; via com faixa
  rápida (junto ao muro) e faixa de trabalho (junto aos boxes); saída com merge e
  linha de blend que não cruza a linha de corrida de uma vez; visada do piloto que
  sai pra quem vem na pista. Guia FIA: pit lane ≥12 m em circuito Grau 1 e entrada/
  saída sem interferir na linha de corrida — em pista brasileira menor, medir o real
  e declarar, não forçar o número da FIA.
- **Números no `.box`**: `s_in/s_ent/s_volta`, `lim0/lim1` (loop do limitador),
  `vlim`, vagas (`vaga0/passo/lat_vaga`), garagens (`gar_s0/gar_vao/gar_lat`). Passo de
  vaga sai da medida do prédio, não de divisão bonita.
- **Tempo perdido no box** é consequência mensurável: comprimento da via ÷ limite +
  desaceleração/aceleração. Conferir contra onboard/regulamento; se o pit stop do
  jogo ganha/perde segundos demais vs. real, a estratégia inteira descalibra.
- **Linha da IA do box** conecta na linha de corrida antes da entrada e depois da
  saída (mesmo princípio do `pit_lane.ai` do AC): IA que teleporta pra via ou cruza
  grama denuncia bake incompleto. Testar entrada/saída com pelotão, não só sozinho.
- **Vida no box** (equipe, equipamento, gente) só depois da rota certa; e nada de
  objeto dentro da faixa de rolagem (lição de St. Pete: tenda e gente na boca do box).

## 6. Linha de corrida e IA

- Linha nasce do eixo otimizado entre as bordas com margem de meia largura de carro,
  depois é corrigida por evidência (borracha no asfalto, onboard, velocidade por
  trecho). Linha = posição + velocidade de referência por `s` (`racing()`), e a
  velocidade tem de ser alcançável com a física atual — linha rápida demais gera
  batida em série que parece bug de IA e é bug de dado.
- Chuva tem linha própria (fora da borracha, fugindo de poça/veio); o `confia()` já
  estima aderência à frente. Linha seca reusada no molhado é causa conhecida de
  batida em rua (roadmap seção F).
- Validar com N sementes e pelotão cheio: largada, relargada, volta de chuva, entrada
  de box simultânea. Um carro sozinho completando a volta não valida nada.

## 7. Validação: portões automáticos antes do olho

O olho do Raphael é o juiz final, mas defeito mensurável não deve chegar nele.
Proposta de um `tools/geo/valida_pista.py` (não existe ainda) rodando sobre o `.trk`/
`.box` assados, com relatório curto por pista. Checagens, todas baratas:

**Geometria do eixo**
- Fechamento do loop e comprimento vs. publicado (erro % declarado).
- **Anti-loop geométrico** (diferente do anti-loop de processo): autointerseção do
  eixo e distância mínima entre trechos não vizinhos vs. soma das meias-larguras —
  pega eixo que se cruza, hairpin onde os offsets se invadem (raio < offset) e trecho
  paralelo colado sem muro entre eles.
- Curvatura: raio mínimo por curva nomeada, `dk/ds` máximo fora de transição
  declarada, sinal de curvatura por trecho (curva virando pro lado errado).
- Largura: mínimo/máximo por trecho, taxa de variação (degrau = defeito).

**Perfil e seção**
- Grade longitudinal máxima e onde; `dbank/ds` máximo; banking por curva vs. fórmula
  de equilíbrio na velocidade de referência.
- RMS por faixa de onda (`quality.py`): curvatura, altura, inclinação, bordas —
  comparar entre versões; regressão de suavidade é defeito mesmo se "parece igual".
- Cobertura da física: nenhum ponto alcançável (escape, grama, rua que segue reto)
  fora da faixa consultável — o buraco de 44 m em Tarumã é exatamente essa classe.
- Superfícies: mapa de pavimento sem buraco e batendo com o visual (brita que a
  física tem e o desenho não mostra, e vice-versa).

**Pit lane e corrida**
- Rota do box contínua, sem cruzar grama/muro; vagas sem sobreposição com a faixa
  rápida; tempo perdido calculado e declarado.
- Grid: vagas dentro da largura, sem colisão entre carros vizinhos, distância até a
  curva 1 declarada.
- IA: volta completa em seco e molhado, N sementes, contagem de batidas/presos por
  trecho `s` (histograma, não média — defeito mora num trecho).

**Contra a referência**
- Sobreposição do eixo/bordas na foto aérea com resíduo RMS e máximo por elemento —
  é o número que alimenta o `precisao.json`, não impressão.
- Tempo de volta, velocidade máxima e pontos de frenagem vs. referência pública do
  mesmo carro/categoria (réguas já usadas na calibração: MC40 1:07,13 em Tarumã etc.).
  Divergência de tempo com geometria certa aponta pra física/acerto; com geometria
  errada, não mexer no carro pra compensar pista.
- Inventário e superfícies: diff contra a versão anterior (regressão proibida da
  skill anti-loop) — item que some é defeito, não refinamento.

**Desempenho**: triângulos/desenhos por pista e fps no cenário padrão, antes/depois.
Pista nova que derruba o quadro não está pronta, por mais fiel que seja.

## 8. Processo (resumo operacional)

1. Ficha + `precisao.json` rascunho → 2. esboço sobre satélite aprovado →
3. eixo limpo + largura/perfil/banking como canais → 4. seções transversais por tipo
→ 5. pit lane provada → 6. bake → 7. validação automática (seção 7) →
8. checkpoint visual (sobreposição + foto vs. construção, mesmo ângulo) →
9. IA em pelotão seco/molhado → 10. inventário/precisão finais + `TERCEIROS.md`.

Orçamento anti-loop vale integral: teto de 5 voltas de correção por sessão,
checkpoint a cada 2, uma correção por volta (a maior), critério de pronto escrito
antes, ficha curta em vez de reler foto inteira, estado em 5 linhas entre voltas.
Se o Raphael disser desalinhado/genérico: concordar com a evidência, declarar o teto
da fonte e parar.

## 9. O que falta — priorizado e implementável

Ordenado por impacto no jogo ÷ custo, cruzando roadmap, contexto 0.6.1.2 e esta
pesquisa. "Implementável" = cabe no motor/pipeline atuais sem reescrever sistema.

### P0 — pista: fechar buraco conhecido e travar regressão
1. **`valida_pista.py` + `precisao.json` por pista** (seções 1 e 7). Sem isso, cada
   correção de pista é opinião; com isso, vira número comparável entre versões.
2. **Brita de Tarumã desenhada** — existe na física, aparece grama (roadmap). Visual
   mentindo sobre a superfície quebra leitura de escape e de limite.
3. **Cobertura da física à esquerda em Tarumã** (s 395–866, 1100–1406, 2022–2085):
   limite invisível a 44 m do eixo. Mesma classe de defeito que a validação pega.
4. **Generalizar o ajuste de eixo por curvatura** (`taruma_eixo.py`) pras pistas de
   rua/oval, com sinal por trecho e relatório de resíduo — hoje cada pista tem seu
   caminho de limpeza.

### P1 — simulação: o que o piloto sente falta correndo
5. **Limite de pista julgado**: volta inválida/penalidade por 4 rodas fora onde o
   escape é asfalto; hoje a geometria pune, a regra não. Barato: `s`+`lat` vs. bordas
   já existem.
6. **Replay da corrida inteira** (voltar, câmera lenta, trocar de carro/câmera) —
   pedido antigo e a ferramenta de diagnóstico que falta pra todo o resto.
7. **IA em chuva de rua e relargada em misto/rua** (roadmap F): linha molhada própria
   por pista, margem de vento/temperatura na volta de classificação.
8. **HUD dos estados novos** (freio, dano de pneu, motor, stall aero já estão no
   `Car`, sem HUD) + exportação de telemetria em CSV por volta (s, lat, velocidade,
   pedais, temperaturas) pra comparar com onboard/régua sem print.
9. **Reconectar e voltar ao próprio carro** após queda; troca de piloto e reboque/
   reparo em endurance (12h) — destrava o uso sério online.

### P2 — profundidade que rende depois
10. **Bandeira vermelha** (chuva/acidente) e direção de prova fora do oval completa.
11. **Sombra de árvore/prédio esfriando o asfalto** e atrasando secagem; marcas de
    rua escorregando molhadas em St. Pete (hoje só linha e zebra).
12. **Dano visual/físico restante**: assoalho, roda arrancada, flexão de asa/carcaça
    com o 3D acompanhando (roadmap 10) — caro, só com validação no volante.
13. **Novas pistas na ordem do roadmap** (Phoenix/Barber/Texas… e brasileiras quando o
    Raphael mandar), sempre pelo pipeline das seções 1–8: ficha e precisão antes da
    malha, nunca o contrário.

Fora de escopo aqui, por decisão registrada: CFD e modelagem fina (Claude/Tripo),
correção de código do OmniDesk, e qualquer asset importado de outro jogo.

## Fontes

- iRacing, processo de laser scan e precisão milimétrica de superfície:
  https://www.iracing.com/scanning-whats-in-store-for-iracing-with-tony-gardner/
- USGS 3DEP, níveis de qualidade LiDAR (QL2: RMSEz 10 cm, DEM 1 m):
  https://www.usgs.gov/3d-elevation-program/topographic-data-quality-levels-qls
- Copernicus GLO-30 vs. SRTM/Topodata e limites de DEM global (DSM, 30 m):
  https://hillyandkriss.com/data/elevation-data-sources/ e
  https://www.redalyc.org/journal/3213/321385006007/html/
- NAIP 60 cm GSD, acurácia horizontal declarada; Sentinel-2 10 m:
  https://en.wikipedia.org/wiki/National_Agriculture_Imagery_Program
- OSM/ODbL — atribuição e share-alike da base derivada:
  https://osmfoundation.org/wiki/Licence/Licence_and_Legal_FAQ
- Guia FIA (via Autosport): largura ≥12 m, pit lane ≥12 m, grade da reta ≤2%,
  banking ≤5,7° sem exceção, mudança de largura gradual:
  https://www.autosport.com/f1/news/requirements-to-host-f1-race/10773569/
- Zebra/sausage e limite de pista (largura de zebra vs. brita atrás, Red Bull Ring):
  https://www.autosport.com/f1/news/why-new-perfect-red-bull-ring-kerb-solution-could-banish-f1s-track-limits-problem/10627868/
- Clotoide/transição de curvatura e superelevação:
  https://en.wikipedia.org/wiki/Transition_curve
- Fluxo de construção em editor de pista (centerline → largura/banking por seção →
  zebra/escape → pit lane → linha da IA conectada nas duas pontas), como referência de
  método, não de asset: https://trecorsa.com/guides/how-to-build-a-race-circuit-for-assetto-corsa-using-trecorsa/
- Pit lane: faixa rápida vs. de trabalho, linha de blend, limite e loops:
  https://pitwallguide.com/rules/pit-lane/

Números de guia (FIA/FIM) são referência de projeto novo, não medida de pista
existente: onde a pista real diverge, vale a medida e a divergência fica declarada.
