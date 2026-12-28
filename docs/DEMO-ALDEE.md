# Demo Aldee em Tarumã — compilação e instalador no GitHub

Pedido do Raphael (2026-12-28): demo jogável/visual de volta em Tarumã com o Aldee,
compilação e instalador feitos no GitHub (CI). Não é áudio.

## O passo que falta (um commit)

A integração não tem permissão de `workflows` (403 conhecido), então nada foi
commitado em `.github/workflows/` daqui, e **o CI não rodou**.

Para ligar, um commit na branch `organizacao/carros-fisica-som` com:

1. `demo-aldee.yml` → `docs/demo-aldee.yml` e, no mesmo commit ou no seguinte,
   mover para `.github/workflows/demo-aldee.yml`;
2. `registro-aldee.py` → `docs/registro-aldee.py` (o workflow roda ele antes de compilar);
3. `LEIA-DEMO.md` → `docs/DEMO-ALDEE.md`.

Depois disso: **Actions → Demo Aldee Taruma → Run workflow** (ou enviar a etiqueta
`demo-aldee-v1`). O zip e o instalador saem em **Artifacts**; com etiqueta, também
viram **Release**.

## O que o workflow faz

1. Checkout da branch `organizacao/carros-fisica-som` no `windows-latest`.
2. Registra o Aldee no menu (`docs/registro-aldee.py`, idempotente): ele já tem
   ficha (`native/src/carros/aldee.h`), som (`SOM_ALDEE`) e cockpit
   (`conteudo/carros/aldee/cockpit.h`), mas não estava no menu nem na seleção de
   especificação. Entra como `spec=4`, só em Tarumã.
3. Baixa o llvm-mingw (o compilador que o `build.py` espera em `toolchain/llvm/`).
4. `python build.py motor servidor` — compila o motor DX12 e o servidor dedicado.
5. Troca `game/bin/EckertSim.exe` e `game/bin/EckertServidor.exe` pelos
   recém-compilados (os do repositório são da main, sem o Aldee).
6. Testa o servidor em Tarumã (o runner não tem placa de vídeo; o jogo em si só
   abre no Windows com DX12).
7. `python tools/pacote.py demo-aldee` + instalador Inno Setup
   (`tools/instalador/eckertsim.iss`, o mesmo do pacote oficial), com teste de
   instalar/desinstalar, igual ao `pacote.yml` existente.
8. Publica zip + instalador como artefato (e Release, se for etiqueta).

## Como rodar a demo no Windows

1. Baixar o instalador (ou o zip) do artefato/Release e instalar/extrair.
2. Abrir `JOGAR_DEMO.bat` (abre já em Tarumã com o Aldee) ou `JOGAR.bat`.
3. No menu: **Tarumã → Aldee → Volta demo** (o piloto automático faz a volta,
   é o visual da demo) ou **Treino livre** (você dirige).
4. Volante: ligar antes de abrir, mapear em **Volante e FFB**.
   Teclado: setas dirigem, E/Q trocam marcha, C troca câmera, Esc pausa.

## Tetos declarados

- **Modelo 3D do Aldee não existe ainda** (falta o `.glb`): a demo usa o modelo
  do MC40 como placeholder visual. Física, som, cockpit, FFB e setup são do Aldee.
- **Som por gravação não vai no pacote**: os loops locais do K20 são áudio de
  terceiro e não entram no repo MIT; no CI o Aldee cai no sintetizador calibrado.
  Com os `.wav` em `game/som/aldee/` na máquina dele, o som gravado liga sozinho.
- **Nada foi compilado nem testado aqui**: este ambiente é Linux sem DX12 e o
  conteúdo do repositório falhou numa checagem de risco de execução nesta sessão,
  então nem o registro do Aldee foi commitado daqui. A primeira compilação de
  verdade é a do CI, depois do commit que move o workflow.
- Volta de referência do Aldee em Tarumã: casa de 1:11–1:15 (classificação
  1:11.737 registrada no Gaúcho de Endurance); o ritmo da demo (`ritmo` no menu)
  é estimativa (E) até o Raphael validar no volante.
