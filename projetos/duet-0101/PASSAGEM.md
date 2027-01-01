# Passagem dos trabalhos de 01/01/2027

Situação conferida no GitHub em 01/01/2027. Base: `teste/junta-0701` em bdbf115. Nada aqui foi juntado, etiquetado ou publicado por esta sessão.

| Ramo | Último commit | Em `teste/junta-0701`? |
|---|---|---|
| `carros/palio-fire` | 8f7fd05 | sim |
| `carros/luzes-3d` | 8e16f3a | sim |
| `sons/motores` | ee6e4e6 | sim |
| `carros/mcr` | 236de9b | **só o primeiro commit (afbdef7)**; falta o resto: pintura final, cockpit, som e robô |
| `carros/tubarao-9-10` | 533bb04 (Tubarão 9 pronto; o 10 continua no mesmo ramo) | não |
| `carros/dtr01` | este ramo; **já contém o `carros/mcr` inteiro** | não |

## Conflito provável ao juntar
Números de ficha (`menu.cpp` e `sim.cpp`): 102 MCR, 103 Tubarão 9, 104 DTR-01, 110 Palio. Tubarão 9 e DTR-01 mexem nas mesmas linhas longas de `build.py`, `menu.cpp` (PISTAS e CARROS), `sim.cpp`, `sala.h`, `grade.h`, `carros_novos_test.cpp`, `escola.py`, e em `registro.h`, `campeonato.h`, `placas.h` e `silhueta_dados.h`: manter as duas entradas.

Sons: `SOM_MCR` e `SOM_DTR01` entram no fim da lista em `perfil.h`, no mesmo lugar do `SOM_TUBARAO9`: manter os três.

A ficha do MCR mudou (mu e cla). Treino da IA feito com a ficha antiga do MCR não vale: usar os arquivos `ia/mcr*.txt` e `ia/dtr01*.txt` deste ramo ou treinar de novo.

O `carros_novos_test` inteiro falha na "corrida de 8 em H"; falha igual em `teste/junta-0701`. O mesmo vale para o `som_danos_test` (grito do MRX contra o do Aldee).

## Por carro
- **DTR-01**: pronto. Modelo, pintura, luzes, interior, som e robô próprios; 60,00 s em Tarumã. Estimado: medidas, massa, potência, aero e o som. Falta: corrida com oponentes, testes gerais e placa de vídeo de verdade. Ver `docs/dtr01.md`.
- **MCR**: pronto. Cockpit e faróis à noite vistos no jogo, som e robô próprios; 60,82 s em Tarumã. Estimado: entre-eixos, pneus, física e o som. Falta o mesmo do DTR-01. Ver `docs/mcr.md`.
- **Palio** (acabamento em andamento em outra frente; isto é o estado do `carros/palio-fire`): anda no jogo, com cockpit. Falta: fechar o vão na caixa da roda traseira e na lateral do capô; 0 a 100 em 21 s contra 16,3 s de fábrica (a roda de tração oscila na 1ª); som emprestado; ponteiros parados. Ver `docs/palio_fire.md`.
- **Tubarão 9**: pronto e visto no jogo (533bb04); detalhes em `docs/tubarao9.md` do ramo dele.
- **Tubarão 10**: em andamento em outra frente, no ramo `carros/tubarao-9-10`.
- **Luzes 3D**: prontas em Vettore, Aldee 118, Spyder, MRX e MC40 (2). Falta: lanterna em gomos nos sete da Turismo 1.4; AJR, GT40 P2 (2), MR18; pace, ambulância e resgate; conferir a luz de freio acesa. Ver `docs/luzes-3d.md`.
- **Sons**: 13 motores, por simulação, sem gravação para comparar. Falta: ouvir e testar dentro do jogo.

## O que há nesta pasta
- `dtr01/`, `mcr/`, `tubarao9/`: arquivos do Blender (limpo e pintado) e GLB do Tubarão 9. Abrir com Blender 5.
- `scripts-*`: scripts de trabalho de cada frente. Têm caminhos da máquina onde rodaram; trocar antes de usar. Os que comparam com foto precisam da foto, que não está aqui.
- `scripts-mcr-dtr01/sync.sh` e `foto.sh`: compilar com mingw e rodar o jogo no Linux pelo Wine. O `d3dcompiler_47.dll` que funciona é o do pacote `kivy_deps.angle`.
- `skill-carro-tripo/SKILL.md`: o passo a passo para carro vindo do Tripo.

O repositório é público: fotos de referência, montagens com fotos e dados tirados das fotos do Palio ficaram de fora de propósito.
