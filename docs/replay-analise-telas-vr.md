# Replay, análise ingame, compartilhamento, triple screen e VR (0.6.1.2)

## Replay estilo iRacing
Grava a sessão sozinho a 20 Hz (`replay.liga=0` desliga): todos os carros
com posição/orientação, velocidade, marcha, volta, lugar, dano e flags.
Incidentes detectados na gravação: contato forte, rodada e saída de pista.

Teclas na pista:
- **Y** abre/fecha o replay (pausa a simulação)
- **K** ou Espaço: play/pause
- **J/L**: −5 s / +5 s; **,/.**: velocidade 0,25x–8x e reverso até −4x
- **U/O**: carro em foco anterior/próximo
- **I**: próximo incidente (chega 2 s antes); **Shift+I**: anterior
- **C**: câmera TV → cockpit → perseguição → livre (F/G foto seguem)
- **H**: salva em `config/replays/ultimo.ecrpl`; **Shift+H**: carrega

Na tela: linha do tempo com marcadores vermelhos de incidente, tabela de
tempos (lugar, volta, melhor volta, gap em metros pro líder), foco destacado.

Teto honesto: é o filme dos estados gravados, não re-simulação — física,
clima e som de motor não são refeitos no replay. Validação visual no
Windows/volante pendente (engine DX12 não compila neste Linux).

## Análise ingame
**A** abre/fecha. Gráficos por distância da volta: velocidade,
acelerador/freio separados, ABS/TC atuando; tempo da volta, melhor volta,
delta pra melhor no meio da pista, % da volta com ABS/TC. Setas trocam a
volta.

## Compartilhamento com piloto selecionado
Opt-in, nada sai sozinho. Selecione o destinatário em
`telemetria.piloto` (nome no servidor) e aperte **Shift+A**: online, o
pacote (canais principais decimados) viaja em pedaços pelo relay `W` do
servidor e só o piloto selecionado recebe — cai em
`config/telemetria/recebida_<nome>.ecshare`. Fora do online, gera
`config/telemetria/compartilha_<nome>.ecshare` pra mandar manualmente.

## Múltiplas telas (triple) e VR
Menu Gráficos → TELAS E VR: modo única / triple / VR.
- Triple: ângulo das laterais, distância do olho, largura/altura de cada
  tela e moldura; FOV vertical físico calculado pela geometria
  (`engine/src/jogo/telas.h`, ex.: 60×34 cm a 70 cm, laterais a 45° →
  FOV total ≈ 140°). Hoje é **vista larga única com FOV corrigido**:
  escala certa no centro, horizontal aquém do triple real. Três viewports
  independentes (projeção por tela) exigem refatorar `Desenho::quadro`
  pra N vistas — matemática por tela pronta, bancada Claude/Windows.
- VR: IPD e FOV por olho configuráveis, detecção de runtime
  OpenXR/SteamVR pela presença do loader (`Vr::detecta`). Submissão de
  quadros ao compositor **não está implementada** — sem headset/runtime
  neste ambiente, não afirmamos VR rodando. Próximo passo: OpenXR no
  Windows com headset, reusando o par de olhos de `telas.h`.
