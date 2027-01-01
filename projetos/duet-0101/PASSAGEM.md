# Passagem dos trabalhos de 01/01/2027

Situação conferida no GitHub em 01/01/2027. Base: `teste/junta-0701` em bdbf115. Nada aqui foi juntado, etiquetado ou publicado por esta sessão.

| Ramo | Último commit | Em `teste/junta-0701`? |
|---|---|---|
| `carros/palio-fire` | 8f7fd05 | sim |
| `carros/luzes-3d` | 8e16f3a | sim |
| `sons/motores` | ee6e4e6 | sim |
| `carros/mcr` | 00cb071 | **só o primeiro commit (afbdef7)**; falta o 00cb071, com a pintura final, o azul certo e a foto do menu |
| `carros/tubarao-9-10` | 3fad367 | não |
| `carros/dtr01` | este ramo, saído de 2a9af4d | não |

## Conflito provável ao juntar
Números de ficha (`menu.cpp` e `sim.cpp`): 102 MCR, 103 Tubarão 9, 104 DTR-01, 110 Palio. Tubarão 9 e DTR-01 mexem nas mesmas linhas longas de `build.py`, `menu.cpp` (PISTAS e CARROS), `sim.cpp`, `sala.h`, `grade.h`, `carros_novos_test.cpp`, `escola.py`, e em `registro.h`, `campeonato.h`, `placas.h` e `silhueta_dados.h`: manter as duas entradas.

## Por carro
- **DTR-01** (pronto para testar): modelo, pintura, luzes, física, menu. Estimado: medidas, massa, potência, aero. Falta: som próprio (usa o do MC40), treinar o robô, ver câmera de dentro, noite e oponentes, rodar os outros testes. Ver `docs/dtr01.md`.
- **MCR**: anda no jogo. Estimado: entre-eixos, pneus, física. Falta: som próprio (usa o do Sigma), treinar o robô, ver no jogo a câmera de dentro e os faróis à noite. Ver `docs/mcr.md`.
- **Palio**: anda no jogo, com cockpit. Falta: fechar o vão na caixa da roda traseira e na lateral do capô; 0 a 100 em 21 s contra 16,3 s de fábrica (a roda de tração oscila na 1ª); som emprestado; ponteiros parados. Ver `docs/palio_fire.md`.
- **Tubarão 9**: modelo, física, som, menu e rede no ramo; teste em 61,12 s. Nunca visto no jogo nem compilado no Windows. Falta: braços do piloto, robôs, reduzir a malha (uns 370 mil triângulos).
- **Tubarão 10**: não começado.
- **Luzes 3D**: prontas em Vettore, Aldee 118, Spyder, MRX e MC40 (2). Falta: lanterna em gomos nos sete da Turismo 1.4; AJR, GT40 P2 (2), MR18; pace, ambulância e resgate; conferir a luz de freio acesa. Ver `docs/luzes-3d.md`.
- **Sons**: 13 motores, por simulação, sem gravação para comparar. Falta: ouvir e testar dentro do jogo.

## O que há nesta pasta
- `dtr01/`, `mcr/`, `tubarao9/`: arquivos do Blender (limpo e pintado) e GLB do Tubarão 9. Abrir com Blender 5.
- `scripts-*`: scripts de trabalho de cada frente. Têm caminhos da máquina onde rodaram; trocar antes de usar. Os que comparam com foto precisam da foto, que não está aqui.
- `scripts-mcr-dtr01/sync.sh` e `foto.sh`: compilar com mingw e rodar o jogo no Linux pelo Wine. O `d3dcompiler_47.dll` que funciona é o do pacote `kivy_deps.angle`.
- `skill-carro-tripo/SKILL.md`: o passo a passo para carro vindo do Tripo.

O repositório é público: fotos de referência, montagens com fotos e dados tirados das fotos do Palio ficaram de fora de propósito.
