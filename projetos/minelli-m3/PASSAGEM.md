# Minelli M3: passagem para o Claude Code

Trabalho em andamento, 30/12/2026. O Raphael rejeitou a carroceria do Tripo ("Muito ruim", "Gera denovo", "Sem o tripo"). A nova foi feita do zero e ele ainda não aprovou a forma.

**Atenção:** `game/carros/minelli_m3/minelli_m3.glb` e `minelli_m3_azul.glb` ainda são a versão rejeitada. Não juntar o ramo antes de trocar os dois.

## Pronto
- Carroceria nova sem Tripo: `minelli_m3_andamento.glb`, nesta pasta. Ainda não aberta no jogo. O arquivo sai com o material vermelho; o cinza das imagens é aplicado só no render.
- Ficha, som, cockpit, menu (spec 12), online, oponente e segunda entrada `minelli_m3_azul`. Compilado e testado com a versão antiga do modelo: `cockpit_test`, `som_carros_test` e `carros_novos_test` (75,40 s em Tarumã) passaram. `som_danos_test` já falhava numa linha do Aldee e do MRX.
- `carros/sigma-v8` (74c7da1) e `carros/polimento-0612` (7c2213c) já estão neste ramo. Conflito esperado com a 0.6.1.2: `config.cpp`.

## Gerar
Python com `bpy`, `numpy` e `scipy`:

```
python3 tools/blender/minelli_m3.py saida.glb          # vermelho
python3 tools/blender/minelli_m3.py saida.glb azul     # azul no 2
```

- `tools/blender/minelli_m3_corpo.py`: seções da carroceria (tabelas CASCO, TAMPA, LATERAL).
- `tools/blender/minelli_m3.py`: rodas, suspensão, asas, piloto, detalhes e pintura.
- `tools/blender/minelli_fotos/`: câmeras das quatro fotos. `quatro.py modelo.glb saida_%s.png cinza` renderiza o modelo nos mesmos ângulos; `MINELLI_FOTOS` aponta a pasta das fotos, com os nomes que estão no script.

## Medidas usadas
f à frente do eixo dianteiro, z do chão, em metros.

| Item | Valor |
|---|---|
| Entre-eixos, bitolas | 2,49 e 1,47 |
| Raio dos pneus | 0,2475 na frente, 0,2665 atrás |
| Ponta do bico | f 0,76, borda de baixo z 0,23, 22 cm de largura |
| Topo do bico | z 0,41 em f 0,46; z 0,575 em f 0,09 |
| Frente da boca do cockpit | f -0,55, z 0,655 |
| Santantônio, topo | z 0,95; f -1,41 no azul e -1,53 no vermelho; modelo em -1,475 |
| Asa dianteira | placas a 0,56 do centro, f 0,79 a 0,44, z 0,07 a 0,25 |
| Asa traseira azul, plano de cima | cerca de f -2,91, z 0,77, meia largura 0,39 |
| Asa traseira vermelha | placas a 0,456 do centro, f -2,85 a -3,18, z 0,36 a 0,82 |

As três fotos azuis fecham entre si com erro típico de 1 a 2 px. Que o azul e o vermelho são o mesmo modelo é leitura nossa.

## Fotos
Não estão no repositório porque são de terceiros.
- Três do carro azul nº 2 (frente, 3/4 dianteira sem rodas, lateral alta): o Raphael mandou na conversa, sem link. A 3/4 traz a marca Lasanha Motors.
- Vermelha, 3/4 traseira: copiada na conversa; o link direto não ficou registrado. Fonte consultada sobre o carro: https://amigosvelozes.blogspot.com (31/03/2012).

## Falta
1. **Asa traseira:** refeita sem as fotos, pelas medidas acima. Nao estava invertida: os planos tinham 39 e 36 graus. Agora 8 e 11 graus, finos, vao de 33 cm, placas de cantos arredondados. Angulos, cordas e plano de baixo ESTIMADOS: conferir nas fotos.
2. **Asa simplificada:** `minelli_m3.py <saida.glb> [azul] simples`. Um plano, dois apoios finos no centro, placas pequenas. Leitura nao confirmada pelo Raphael.
3. **Tampa do motor:** vinco em S visível no carro vermelho.
4. Aprovação da forma em cinza pelo Raphael.
5. **Pintura** vermelha e azul nº 2, sem logotipos. `pintura_azul()` foi medida no bico antigo; na foto, a faixa da frente vai de f 0,04 a 0,10 e o 2 fica entre ela e f 0,43.
6. Trocar os dois GLB do jogo, abrir no jogo e refazer os testes.
7. Conferir no PC com placa de vídeo, o som de ouvido e o online.

## No PC do Raphael
Blender 5.3 sem scipy: `blender -b --factory-startup -P tools/blender/roda.py -- tools/blender/minelli_m3.py saida.glb [simples]` (`curvas_np.py` faz as duas curvas do scipy, diferenca abaixo de 1e-14). `vistas.py modelo.glb saida_%s.png` tira quatro vistas em cinza.
