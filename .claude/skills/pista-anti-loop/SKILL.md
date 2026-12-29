---
name: pista-anti-loop
description: Construir ou refinar pista brasileira do Eckertsim a partir de satelite, fotos, onboard, drone e topografia sem loop de correcao e sem importar asset alheio. Use antes de modelar pista nova ou refinar Velopark/Guapore/Santa Cruz.
---

# Skill — Pista fiel sem loop (Eckert Motorsport Simulator)

Objetivo: construir/refinar uma pista brasileira a partir de referência pública
(satélite, fotos, onboard, drone, mapas, topografia) sem torrar tokens em
loop de correção, sem importar asset de outro jogo e sem vender precisão
que a fonte não sustenta. Referência é para analisar e corrigir forma;
geometria, textura e dado de jogo alheio nunca entram no projeto.

## Orçamento fechado (anti-loop)

- Teto de **5 voltas de correção** por sessão. Acabou, para e reporta.
- **Checkpoint visual a cada 2 voltas** (ou a cada parcial que o Raphael
  pedir): sobreposição no satélite + foto vs construção, mesmo ângulo.
  Sem checkpoint aprovado, não avança de etapa.
- **Uma correção por volta, a maior primeiro.** Lista os defeitos ranqueados,
  corrige só o topo, re-renderiza. Nada de mexer em tudo e recomeçar.
- Critério de "pronto" de cada etapa é escrito **antes** da primeira volta.
- Foto/onboard é analisado **uma vez** e vira ficha curta (medidas, marcos,
  traços por trecho). Nas voltas seguintes lê a ficha, não a foto inteira.
- Render de julgamento em 512–768 px. Resolução alta só na entrega.
- Estado entre voltas em 5 linhas: o que mudou, o que falta, maior defeito.
- Se o Raphael disser que está desalinhado/genérico, concordar com a
  evidência, declarar o teto da fonte e parar — não iterar versão nova
  sem ele mandar.

## Ordem de construção (não pular etapa)

1. **Ficha da pista**: extensão publicada, nº de curvas, sentido, largura
   por trecho se houver, configuração usada (ano/prova) e divergências
   entre fontes declaradas, não escondidas.
2. **Esboço sobre satélite**: planta rabiscada — traçado, pit lane,
   arrancada, boxes, arquibancadas, acessos — aprovada antes da malha.
3. **Seções transversais** por tipo de trecho: largura, zebra, escape,
   muro/alambrado/pneu, nível da grama, barranco.
4. **Perfil longitudinal**: subida/descida, banking por curva, relevo do
   miolo e do entorno (morros na volta, sem exagero vertical).
5. **Blockout** de volumes para julgar proporção.
6. **Malha limpa** sobre o esboço aprovado + pacote no formato do simulador.
7. **Auditoria de regressão** contra a versão anterior (ver abaixo).

## Regras que o Velopark ensinou (28/12/2026)

- **s=0 é a largada sob o pórtico.** Conferir no satélite + onboard antes
  de qualquer tabela; grid deslocado invalida boxes, eco e setores.
  (No Velopark v4 o grid estava ~190 m fora.)
- **Paralelo nasce do centro, nunca do eixo.** Muro, alambrado, cerca,
  arquibancada, arrancada, apron e pit lane derivam da centerline local
  com offset perpendicular constante e direção da tangente. Construir
  alinhado aos eixos (x constante) gerou deriva lateral de até 35,8 m
  numa reta 4,25° fora da vertical. Auditar desvio angular e lateral
  por trecho e reportar antes/depois.
- **Pit lane se prova, não se chuta.** Hierarquia de evidência: onboard
  de entrada/saída > regulamento da prova (limite, rota) > satélite >
  foto em solo > mapa de evento (mapa de público não tem escala nem
  rota operacional). Conferir entrada, via, vagas (passo medido nos
  prédios), saída e reentrada; rota que corta grama está errada.
  Divergência entre configurações/anos fica registrada com a adotada.
- **Satélite na maior resolução pública validável**, declarando fonte,
  data da imagem, m/px nominal, resolução real e acurácia absoluta.
  Zoom além do nível real (placeholder) não é resolução.
- **GNSS é o que falta para centímetro.** Sem ponto de controle em solo
  (RTK), trajetória GPS do carro ou drone RTK, a precisão é a do
  satélite: metros. Declarar isso em `precisao.json`, elemento a elemento.
- **Nuvem de pontos com origem por ponto.** LiDAR/scan > drone com
  controle em solo > SfM de onboard > nuvem derivada de satélite/foto.
  SfM de vídeo de prova deriva dezenas de metros nos trechos longos:
  ancorar ao mapa, descartar a deriva, nunca mover a construção com
  coordenada bruta de SfM. Desvio malha×nuvem ≈ 0 por construção é
  consistência, não acurácia.
- **Superfícies mapeadas no autódromo inteiro**: asfalto (pista, pit,
  arrancada, acessos, estacionamentos), brita, terra, vegetação, grama.
  Satélite nem sempre distingue brita de terra seca — declarar onde.
- **Inventário completo nomeado**: boxes, torre, arquibancadas, viaduto/
  passarela, placas de distância, postos, lago, estacionamentos,
  acessos, vegetação, morros do entorno. Item só inventariado (sem
  malha) leva posição e motivo.
- **Regressão proibida**: cada versão confere contra a anterior o que
  existia — asfalto de pit lane/estacionamento que some numa atualização
  é defeito, não refinamento. Diff de inventário e de superfícies a
  cada entrega.
- **Relevo com fonte**: topografia oficial/DEM + foto/onboard corrigindo
  perfil e banking, incerteza por trecho. Grama parelha com a pista
  onde a evidência mostra; miolo mais alto só onde sustenta; sem degrau
  inventado na junção com o terreno/entorno.

## Entrega de cada volta

- Checkpoint visual (sobreposição no satélite e/ou foto vs construção).
- O que mudou, em itens concretos, com a fonte de cada correção.
- Precisão alcançada por elemento e o que continua esquemático.
- Arquivos validados reabrindo (blend/obj/stl/glb + pacote do simulador
  com validação estrutural). Não rodou no jogo = dizer que não rodou.
- Sem percentual próprio, sem chamar parcial de réplica. O julgamento
  é do Raphael.
