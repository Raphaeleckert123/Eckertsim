---
name: fisica-por-carro
description: Desenvolver ou corrigir a fisica de um carro do Eckertsim de acordo com o carro de referencia real e o regulamento da categoria. Use ao criar ficha nova, mexer em pneu/motor/cambio/eletronica ou quando o Raphael corrigir um carro.
---

# Fisica por carro

- Um carro, um arquivo: `native/src/carros/<id>.h` (ficha `CarSpec`), som em
  `native/src/som/motores/perfis.h`, cockpit em `conteudo/carros/<id>/cockpit.h`.
- Pesquisar a ficha tecnica e o regulamento da categoria antes de preencher:
  fonte por dado publicado, `(E)` no resto. Nunca inventar numero como oficial.
- Categoria manda: P4 so 2 valvulas/cilindro e pneu de rua liberado; P3
  multiválvulas aspirado/motor de moto, slick; Sigma Audi 1.9 turbo com ABS/TC;
  MC40, MRX, Aldee e Spyder sem ABS/TC (ordem do Raphael).
- Vettore Duratec e Spyder: cambio manual em H com embreagem de pedal.
  Vettore Hayabusa: sequencial integrado da moto.
- Calibrar contra volta/onboard real quando houver (MC40 1:07,13 em Taruma;
  pneu pelo feedback do Arthur Gama: stint 1h40, queda de 2 decimos).
- Camadas em `native/src/fisica/` (Pacejka, aero por mapa, geometria, termo,
  drivetrain, cambio manual, pneu de rua, eletronica, FFB): padrao = comportamento
  calibrado antigo, fator 1 no ponto nominal.
- Trabalho em branch, commits pequenos, main intocada. Registrar no
  `docs/contexto-claude-organizacao.md`.
