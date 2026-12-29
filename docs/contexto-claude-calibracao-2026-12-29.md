# Contexto pro Claude — calibração dos carros novos + som diferenciado (2026-12-29)

Branch: `beta/0.6.1-com-055` (a última; conferida branch a branch, commit
`58abb82` de 29/12 10:08 -03, mesmo da main). Raphael autorizou intervir
nela ("pode intervir na branche 6.1" / "na ultima"). Main intocada por esta
intervenção — os commits vão só na branch.

## Por quê

Raphael: a física está ok, mas só o MC40 está calibrado pro desempenho real;
os demais carros estão rápidos demais, e todos os sons soam iguais (exceção
Vettore Hayabusa). Relatório de referência (onboard + cronometragem oficial
FastCrono; onboard público com overlay de acelerador/freio não existe pros 5):
alvos de Tarumã e tabela de som. Régua MC40: 1:07,13 corrida — não mexido.

## O que mudou — fichas (`native/src/carros/*.h`)

Valores da branch diferiam dos lidos no relatório (que leu a integração
local); foram aplicados os alvos absolutos do relatório. (E) nos comentários.

| Carro | Alvo Tarumã (corrida) | Mudanças |
|---|---|---|
| Sigma #12 | 1:00,521 (qualy 59,455; reta 215–220 radar) | mu 1,55→1,48; cla 3,3→3,0; última 254→245 km/h. Potência mantida (E) |
| MRX P3 | ~1:05,8 (real 1:05,238–1:06,111) | **não herda mais mu/cla/cda do MRX turbo**: mu 1,40; cla 1,70; cda 1,12; última 258→242. Massa/potência mantidas |
| Aldee #118 | ~1:06,5 (real 1:06,510) | mu 1,40→1,34; cla 2,3→1,50; última 245→232. Potência **não** subiu (só depois, um parâmetro por vez) |
| Spyder #2 | ~1:10,7 (real 1:10,708) | mu 1,44→1,28; cla 1,9→0,95; cda 1,05→1,08; última 222→212 |
| Vettore #1 | ~1:13,0 (real 1:12,954) | mu 1,42→1,29; cla 1,6→1,05; última 218→214. Potência 132 kW já era a sugerida |

Massas não foram mexidas (fora do escopo pedido): divergem do relatório em
Aldee (760 aqui × 860 lá) e Spyder (660 × 735 sugerido) — conferir se é
massa seca ou com piloto antes de calibrar fino; se for seca, os dois seguem
leves demais mesmo com os cortes.

## O que mudou — som procedural (`native/src/som/motores/*.h`)

Só escalares de perfil (ressonância/grave/brilho/grito/estalo/câmbio), sem
sample, áudio de terceiro continua fora do repo:

- Sigma Audi 1.9 turbo: .90/1.18/.82/.70/.95/1.0 → **.85/1.25/.70/.55/.80/1.0**
- Vettore Duratec: 1.08/.88/1.12/.95/1.0/.85 → **1.05/.90/1.05/.85/.90/.80**
- Spyder AP: .88/1.2/.82/.65/1.2/.75 → **.82/1.35/.65/.45/1.35/.70**
- Aldee K20: 1.12/.82/1.25/1.35 → **1.30/.55/2.0/2.6** (calibrado contra o
  short do dinamômetro: centroide 874 Hz, 22% >1 kHz a 7.500 rpm)
- MRX Duratec: mantido (1.18/.72/1.55/1.50/1.15/1.15 já era o alvo)

Ordem de brilho que o ouvido deve perceber: Aldee K20 > MRX Duratec >
Vettore Duratec > Sigma turbo (escuro+sopro) > Spyder AP (grave+rouco).

## O que mudou — receita harmônica por motor (`native/src/som/sound.h`)

Raphael mandou fazer o som de verdade ("faz o som cara pqp") e depois
"nao precisa compilar eu baixo aqui": **nada foi compilado nem rodado aqui,
sem prévias geradas aqui — ele baixa a branch, compila e valida de ouvido
no PC dele.** Níveis todos (E).

Função `receita()` no `RaceSound`, aplicada onboard (`saida()`) e externo
(`voice()`), sobre a fase `v.ph` (ordem 4 = fundamental das explosões).
MC40, Vettore Hayabusa e IR18 não passam por ela (default devolve x):

- **Sigma Audi 1.9 turbo**: passa-baixa de turbina que fecha com boost
  (`v.pres`); sopro/alívio em `sopro()` reforçados ×(1,5+0,7·pres),
  modulados por boost.
- **MRX Duratec**: harmônicos ordens 8/12/16 rastreando o giro + whine
  Hewland na fase do virabrequim (dentes da marcha, como `mesh()`),
  reforçado em redução (`blip`/`over`).
- **Vettore Duratec**: abafamento de cockpit fechado só onboard
  (passa-baixa forte dentro, leve fora); sem whine forte — diferencia
  do MRX por instalação/caixa.
- **Spyder AP**: sub-harmônicos ímpares (ordens 2/6), rouquidão por
  ciclo (modulação ordens 3/7), admissão Weber (ruído passa-alta com
  o pé) e estalo ×1,35 só em alívio/redução.
- **Aldee K20**: degrau tipo VTEC 5.800–6.200 rpm abrindo harmônicos
  12/16/20 + ênfase de agudo, sobre o perfil calibrado pelo short.

**Rollback procedural reaplicado nesta branch:** a junção 0.6.1+0.5.5
tinha trazido de volta o caminho gravado (MRX/Aldee por loops .wav).
`gravado_pronto()` agora devolve sempre `false` e o bloco de loops em
`board()` não entra — MRX/Aldee soam só pelo sintetizador, mesmo com
.wav local presente. O código de `mrx_gravado.h` continua no repo,
morto; remover é limpeza opcional do Claude. Dinamômetro/onboard segue
só referência de construção, nenhum sample no repo.

## O que falta (bancada Claude)

1. **Conferir volta em Tarumã** de cada carro contra o alvo, um por vez;
   ajustar um parâmetro por vez. Compilação/teste só no GitHub/Windows —
   esta intervenção não compilou nada (só constantes e comentários).
2. **Validar a receita harmônica de ouvido** (acima): não compilada aqui
   por ordem do Raphael — ele compila/valida no PC. Se dois vizinhos
   ainda soarem iguais, mexer nos níveis (E) da `receita()` um motor
   por vez; ordem de brilho alvo na seção de som.
3. Massas Aldee/Spyder (acima) e potência do Aldee se a reta ficar curta.
4. Onboard com telemetria de pedal segue inexistente público pros 5; se
   aparecer onboard de equipe, recalibrar comportamento por ele.

## Testes

Só os necessários, e só do que mudou: nenhum teste novo criado. A receita
harmônica não foi compilada/testada aqui (ordem do Raphael: ele baixa e
compila no PC); rodar só o teste de som existente se ele quiser. Se algum
assert compara mu/cla/perfil antigo (ex.: som_carros_test), atualizar o
assert pro valor novo — não rodar bateria fora do escopo, não testar IA.
