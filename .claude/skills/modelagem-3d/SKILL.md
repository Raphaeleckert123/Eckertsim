---
name: modelagem-3d
description: Como modelar carro, volante, pista ou prédio do IndySim com medida real. Use antes de criar ou refazer qualquer modelo 3D deste projeto, de corrigir forma, superfície, textura ou pintura, e de exportar para o Godot.
---

# Modelagem 3D no IndySim

O modelo nasce de medida, não de olho. A ordem é sempre a mesma: documento, foto medida, superfície, conferência, jogo.

## 1. Medidas antes de geometria

1. Procure documento oficial (regulamento, folha técnica, manual). Vale mais que foto.
2. O que o documento não traz, meça em foto com a câmera calculada (posição, foco e rotação resolvidos por pontos conhecidos).
   Nunca converta pixel em milímetro com regra de três: a câmera está girada.
3. Anote tudo em `docs/<peça>_medidas.md` com a origem de cada número: regra, manual, foto ou estimado.
4. Tolerância do carro: cerca de 1 cm na forma, 0,3 mm no volante (há folha técnica).

Olhe cada foto **uma vez por peça**, com as medidas já na mão. Se precisar olhar de novo, é porque faltou medir.

## 2. Construção (`tools/blender/painel.py`)

Eixos: `f` à frente do eixo dianteiro, `l` para a esquerda, `z` para cima, em mm.

| Função | Para quê |
|---|---|
| `Sup(G, dentro)` | superfície por grade de pontos |
| `patch`, `loft_u` (em `surf.py`) | superfície por seções medidas |
| `alisa(S, tol)` | tira o ruído das seções sem sair mais que `tol` mm |
| `painel(...)` | recorta a superfície, dá espessura e arredonda a borda |
| `grossa(E, esp)` | chapa grossa de bordo redondo (placa de asa) |
| `asa(...)`, `varre(...)`, `corpo(...)`, `torno(...)`, `placa(...)` | asa, barra, casco, peça torneada, chapa plana |
| `nosup`, `cava`, `fita`, `parafusos` | contorno na superfície, buraco, emenda, parafuso |
| `atlas(cor)` | uma textura só, pintada pela posição 3D |

Peça mecânica com furo, chanfro e rosca: build123d em `tools/cad/venv/Scripts/python.exe`.

## 3. Armadilhas já resolvidas

- **Normal:** grave em `custom_normal` como vetor direto. `normals_split_custom_set` perde a conta em chapa fina e deixa
  triângulos manchados.
- **Peças vizinhas alisadas separadas desencontram.** Costure a borda de uma na outra depois de alisar.
- **Alisar encolhe a borda.** Reaplique a largura da regra depois.
- **Alisar com um peso por ponto cria estria no sentido do comprimento.** Use um peso por seção (é o que `alisa` faz).
- **Vinco no meio da grade vira zigue-zague.** Faça uma linha da grade correr em cima do vinco (veja `DT` na rampa do pneu).
- **Verniz:** o glTF não leva para o Godot; `main.gd` liga de novo pelo nome do material.
- **Textura de carbono:** `carbon` na carroceria (contraste baixo), `carbon2` no volante.

- **Confira a câmera antes da forma.** Se o contorno erra o teto, o retrovisor e a asa para o mesmo lado, o erro é da câmera, não do modelo.
  A frente do MC40 ficou quadrada por isso.

## Meta: faróis e sinaleiras em 3D em todo carro (pedido do Raphael, 01/01/2027)

Farol com refletor fundo em parábola, lâmpada, divisa do pisca e lente transparente por cima. Sinaleira com uma cavidade
por gomo (freio, pisca, ré), lâmpada em cada uma e lente colorida translúcida. Nunca só pintados na textura.
Base para copiar: `concha`, `bulbo` e `pris` em `tools/carros/palio.py`. Materiais: `lente`, `refletor`, `lampada`, `lanterna`,
`ambar`, `lente_re`, `lanterna_fundo`. Pintura sem número de corrida: o jogo sobrepõe.

## 4. Conferência

1. `faces com normal contrária` tem de dar zero.
2. Medida do modelo contra a regra, peça por peça.
3. Silhueta projetada sobre a foto com a mesma câmera.
4. Zebra (listras de reflexo): a listra tem de correr contínua entre as peças.
5. Fotos dentro do jogo: `Godot --path game -- --fotos [--short|--road|--mc40]`, salvas em `build/shots`.

## 5. Exportar

```
blender -b --factory-startup -P tools/blender/ir18.py -- speedway|short|road
Godot --headless --path game --import
Godot --headless --path game -s res://tests/smoke.gd
```

As três versões exportam em paralelo. Nomes que o jogo procura: `wheel_FL/FR/RL/RR`, `steering_rim`, `wheel_display`,
`wheel_leds`, `cockpit_leds`, `helmet`, `headpad`, `piloto` e o material `glass`.

Imagem de satélite comercial, malha de simulador e logotipo de marca servem de referência de medida e não entram no jogo.

## IA de 3D por MCP (regra do usuario)

So o necessario: gera a forma bruta de uma peca, uma vez, quando modelar por medida nao compensa. Limpeza da malha: Duet, enquanto ele tiver saldo (`docs/duet-limpeza-3d.md`). Conferencia de medida, acabamento e encaixe no jogo: Claude.
