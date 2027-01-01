---
name: carro-tripo
description: Limpa um carro gerado no Tripo AI e deixa pronto para o Eckert Sim. Use quando o usuário mandar um GLB, FBX ou OBJ de carro do Tripo, pedir para sanitizar, limpar, reduzir ou conferir um modelo 3D gerado, ou perguntar que opções ou fotos usar no Tripo para o jogo.
---

# Carro do Tripo para o Eckert Sim

O Tripo faz a forma. O seu trabalho é limpar, medir e aprovar. Não remodele o carro à mão, a menos que ele peça.

Repositório: `raphaeleckert123/eckertsim`. Os scripts estão em `tools/tripo/` e o guia completo em `docs/tripo.md`, no ramo `modelo/tripo` enquanto não entrarem no `main`. Leia o guia antes de começar.

## Passos

1. **Ficha.** Copie `tools/tripo/carros/aldee118.json` com o nome do carro. Preencha entre-eixos, comprimento, largura, altura e pneu com medida publicada ou tirada de foto real, e a `origem` de cada uma. Imagem gerada nunca serve de medida.
2. **Partes.** Se o arquivo vier em partes, rode `limpa.py ... --partes`, olhe `build/shots/tripo_partes.png` e dê papel a cada uma em `partes` e `vidro`.
3. **Limpar no Blender**, peça por peça, e não no `limpa.py` (o dono, 01/01/2027, sobre o MCR e o DTR-01: "Só faz pelo Blender sem o programa que bjgou tudo"). Confira à mão: carro virado para o lado certo, quatro pneus com o mesmo raio, nada de fora apagado. Mostre em cinza antes de pintar.
4. **Conferir.** `python tools/tripo/confere.py <saida.glb> <ficha>`. Só siga com APROVADO.
5. **Faróis e sinaleiras em 3D**, sempre (veja abaixo).
6. **Olhar.** Renderize frente, lado e traseira ao lado das fotos reais. A conferência não vê pintura borrada, peça derretida nem detalhe inventado.
7. **Entregar.** Ramo próprio, nada no `main` sem o ok dele. Diga o que reprovou, o que é estimado e o que só existe na imagem gerada.

## Meta: luzes em 3D em todo carro

Pedido do dono em 01/01/2027. Vale para carro novo e para os que já estão no jogo. Nada de farol ou sinaleira só pintado na textura.

- **Farol:** caixa funda com refletor em parábola, lâmpada, divisa do pisca, moldura e lente transparente por cima.
- **Sinaleira:** cada gomo (freio, pisca, ré) é uma cavidade própria, com paredes, refletor, lâmpada e lente colorida translúcida; escamas por dentro da lente onde o carro real tiver.
- Contorno e divisões saem das fotos do carro real. Materiais com nome: `lente`, `refletor`, `lampada`, `lanterna`, `ambar`, `lente_re`, `lanterna_fundo`.
- Modelo pronto para copiar: `concha`, `bulbo` e `pris` em `tools/carros/palio.py`, ramo `carros/palio-fire`.
- Confira de perto e de lado: o fundo tem de se mexer atrás da lente.

## Se reprovar

| Falha | O que fazer |
|---|---|
| Medida do carro | Não estique o modelo para passar. Diga quanto falta e peça outra geração com foto melhor daquela vista, ou a escolha dele |
| Rodas não achadas | Gere com as rodas retas e afastadas do para-lama, ou separadas na segmentação do Tripo |
| Roda torta ou diferente das outras | `roda_modelo` com a melhor das quatro |
| Muito miolo escondido | Confira `olho` e `vidro` na ficha: vidro que não está na lista tampa o interior |
| Simetria | Veja se o carro real é assimétrico antes de aumentar `simetria` |

## Regras

- O jogo só lê a cor da textura. Relevo que está só no mapa de normal some: avise.
- Pintura sem número de corrida: o jogo sobrepõe o número (o dono, 01/01/2027).
- Sem logotipo de marca no modelo, como no resto do projeto.
- Não entre na conta do Tripo por ele. Peça o arquivo exportado.
- Se mexer nos scripts, rode `python tools/tripo/teste.py` antes de enviar.
