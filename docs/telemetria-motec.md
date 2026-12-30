# Telemetria completa compatível com MoTeC i2

Grava sozinha ao entrar na pista e exporta ao sair pro menu (ou na tecla
**T**, que para e exporta na hora). Arquivos em `config/telemetria/`:
`AAAAMMDD-HHMMSS_<pista>_<carro>.ld` + `.ldx` de mesmo nome (beacons de
volta). Pra abrir: MoTeC i2 → Open Log File → o `.ld` (o `.ldx` ao lado
entra junto com as voltas). Não precisa converter nada.

- Taxa: **50 Hz** padrão; `telemetria.hz` no config aceita 10/20/50/100.
  Desligar: `telemetria.liga = 0`.
- **138 canais** float32 com unidade: tempos/volta/distância/lateral,
  posição XYZ, velocidade, rpm, marcha; **pedais separados** — Throttle
  Pedal × Throttle Applied, Brake Pedal × Brake Applied, embreagem,
  volante; **eletrônica separada** — ABS Active/Cut/Setting, TC
  Active/Cut/Setting, brake bias, limitador, box; combustível, bateria,
  boost, água/admissão/turbo; G longitudinal/lateral, guinada/rolagem/
  arfagem, FFB e torque de coluna; clima (ar, asfalto, lâmina de água,
  chuva, vento, umidade, pressão); danos por região, composto, cobertor;
  e por roda (FL/FR/RL/RR): temperatura superfície/interno/carcaça,
  pressão relativa, desgaste, sujeira, disco (temperatura e desgaste),
  velocidade da roda, Fz/Fx/Fy, kappa, ângulo de deriva, slip combinado,
  curso e velocidade do amortecedor, cambagem, convergência, ar no pneu.
- Custo: copiar 138 floats por amostra; 1 h a 50 Hz ≈ 99 MB em RAM e em
  disco. Endurance longa: baixar pra 20 Hz corta pra ~40 MB/h.
- Formato `.ld` reverso documentado publicamente (cabeçalho 1762 B,
  evento 1154 B, meta de canal 124 B, float32 por canal); `.ldx` XML com
  beacons em microssegundos e melhor volta. Teste:
  `native/tests/telemetria_test.cpp` → `TELEMETRIA_MOTEC_OK`.
- Ressalva: ainda não aberto num MoTeC i2 de verdade nesta máquina —
  validar na primeira sessão e reportar se o i2 reclamar de algo.
