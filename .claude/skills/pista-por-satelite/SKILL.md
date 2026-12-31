---
name: pista-por-satelite
description: Fazer uma pista brasileira do zero no Eckert Sim quando não há laser público, a partir de satélite, OSM, relevo da ANA e fotos de vistoria. Use para começar pista nova (Londrina, Cascavel, Campo Grande) ou refazer Velopark e Santa Cruz do Sul.
---

# Pista do zero por satélite

Método que fez o Velopark em muitas voltas de correção e Santa Cruz do Sul com poucas (30/12/2026). A ordem importa: cada etapa conferida evita refazer as seguintes. O orçamento de correção é o da skill `pista-anti-loop`.

O código (`velopark_*.py`, `santacruz_*.py`, `bake_*.py`, `modela_*.py` em `tools/geo`) está na branch `velopark` e nas que saírem dela, não na `main`. Para pista nova, copie os de Santa Cruz: são os mais limpos.

## 1. Fontes, nesta ordem

| O quê | Onde | Cuidado |
|---|---|---|
| Eixo inicial | OSM pela Overpass, `highway=raceway` (ODbL, citar) | erra metros; serve só para esticar a foto |
| Foto aérea | Esri World Imagery, nível 19 ou 18 | ver a **data** pelo `identify` do serviço: tem de ser depois da última reforma. Nível sem imagem devolve ladrilho cinza "Map data not yet available" |
| Relevo | ANA 1:25.000 (`tif_remoto.py`) e Copernicus GLO-30 | comparar os dois no eixo. Diferença pequena = confiável. Diferença grande = túnel, terraplenagem ou árvore |
| Muro, pneu, barranco, cor | vistorias com foto do Nobres do Grid ("O Retorno a ..."): Tarumã, Guaporé, Santa Cruz, Velopark, Londrina, Cascavel, Curitiba, Campo Grande, Fortaleza, Caruaru, Paraíba | são de 2015 a 2017: cor e asfalto mudam. No RS, o que mudou depois está em `docs/pistas-rs-conhecimento.md`. Procurar foto de corrida recente |
| Números do projeto | nº de curvas, menor e maior raio, maior reta | é a prova do traçado, não a entrada |

A foto aérea fica em `data/raw` (fora do git). Fotos de chão são só consulta. Nada de outro jogo entra.

## 2. Traçado

1. **Esticar a foto** ao longo do eixo, em faixas de 400 m com marca de distância. A pista vira uma tira horizontal e tudo se lê com régua: borda, zebra, linha, muro, grid.
2. Ler as bordas à mão nessa tira. Cor não separa asfalto de escape asfaltada, concreto e brita.
3. Refazer o eixo no meio das bordas lidas e esticar de novo. Só então rodar o ajuste fino na linha branca.
4. No ajuste fino, desligar a busca onde ela se engana: zebra, box, escape asfaltada, sombra, muro claro.
5. **Reta é reta**, mas meça antes: ajuste de reta com desvio médio até 0,2 m. Desvio maior é curva, e travar ali entorta a pista.
6. Desenhar as bordas por cima da foto e **olhar a volta inteira** antes de qualquer malha.
7. Conferir com o projeto: número de curvas para cada lado e raio mínimo. Comprimento medido no eixo costuma dar 1 a 3% abaixo do publicado: registrar, não esticar a pista para bater.

`s = 0` é a linha de largada pintada, sob o pórtico.

## 3. Muros e chão

- A mesma lista de muros alimenta a física e a malha.
- Muro, pneu e cerca são três tipos diferentes. Na dúvida entre muro e guard-rail, olhar a foto de chão: **não inventar**.
- Barranco: as fotos mostram que existe, não a altura. Marcar como estimado.
- Áreas pavimentadas por polígono e rua por linha com largura. Separar por cor só como apoio.
- **Árvore só dentro de áreas marcadas à mão.** Busca por cor planta em vala, sombra e área de escape.

## 4. Box

- Superfície própria (`via 1`); `via_esq 1` se fica à esquerda.
- Começa e termina dentro da pista. Nas pontas, a altura tem de ser a da pista.
- As pontas do asfalto afinam até sumir na borda. O bico entre pista e box é asfalto, com o terreno rebaixado embaixo.
- Limitador, vaga e linha de velocidade sem fonte: marcar como estimados.

## 5. Nomes de material que o motor trata

| Nome | O que o motor faz |
|---|---|
| `asphalt`, `asphalt2` | asfalto fotografado do jogo, com água |
| `concreto_rua` | **também vira asfalto cinza**: para concreto claro, usar outro nome e textura própria |
| `grass`, `earth`, `dirtroad` | grama e terra do jogo |
| `brita`, `gravel` | brita do jogo |
| `zebra...` | pintura gerada pelo motor; com outro nome vale a textura da malha |
| `fence`, `copa`, `leaf` | recorte transparente |

As árvores vêm de `mato_<sigla>.bin` e usam as escaneadas do jogo.

## 6. Ligar no jogo

`menu.cpp` (lista `PISTAS`), `jogo.cpp` (árvores, latitude e quantas fotos o menu carrega), `sala.h` e `meteo.h`. Arquivos em `game/pistas/<id>`: `.trk`, `_box.trk`, `.box`, `.glb`, `_org.json`, `mato_*.bin`, `menu_<id>.jpg`, `precisao.json`.

## 7. Conferir

1. `velopark_test <arquivo.trk>` aceita qualquer pista com box: superfície, muros, entrada e saída do box.
2. Imagens na altura do piloto em cada curva, mais entrada e saída do box, túnel e largada. É onde aparecem calombo, grama sobre o asfalto e peça flutuando.
3. Defeito só na prévia (pneu ou árvore do Blender) não é defeito da pista: confirmar antes de corrigir.
4. Não abriu no jogo: dizer que não abriu.

Robôs, só com autorização do Raphael.
