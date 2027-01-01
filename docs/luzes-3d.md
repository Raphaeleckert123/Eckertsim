# Faróis e lanternas em 3D (meta do Raphael, 01/01/2027)
Nada de luz chapada: caixa funda, caneca com refletor, lâmpada, divisas e lente por cima. Ferramenta em `tools/luzes/` (numpy, scipy, shapely, mapbox_earcut).

`python tools/luzes/carros.py <carro> [saida.glb] [entrada.glb]`: a entrada tem de ser o modelo **sem** luz 3D (`git show 35bd725:game/carros/<pasta>/<carro>.glb`). O `glb.py` só troca as peças da luz; o resto do arquivo não muda.

| Carro | O que mudou | Triângulos | Fonte |
|---|---|---|---|
| Vettore (e Hayabusa) | farol com duas canecas, pisca e leds; lanterna em três gomos | +25.808 | farol: foto do nº 01; lanterna: estimada |
| Aldee 118 | farol de rua fechado e azul, dois LED quadrados no para-choque; lanterna em três gomos | +32.660 | frente: fotos do nº 118; lanterna: divisão do modelo antigo |
| Aldee Spyder | quatro lanternas redondas; os faróis de LED do capô já eram 3D | +14.112 | traseira estimada |
| MRX (e P3) | quatro lanternas redondas | +14.752 | foto do nº 65; miolo estimado |
| MC40 2026 e 2022 | duas lanternas redondas de LED | +9.168 | lugar medido; miolo estimado |

- `lanterna` e `red_light` acendem com o freio. Aqui são a caneca e a lâmpada; a lente (`lanterna_lente`) só tinge. Acesa, a luz aparece redonda e funda, não como mancha.
- `lampada` marca o centro do farol para o clarão da noite.
- Já tinham volume e não mudaram: Sigma, Sigma V8, faróis dos MC40, IR-18, luz de chuva do Minelli.

**Falta:** dividir os gomos da lanterna nos sete da Turismo 1.4 (farol já é 3D); lâmpadas e lanternas do AJR, GT40 P2 (dois) e MR18; pace car, ambulância e resgate (caixas lisas). Techspeed: nenhuma foto nossa mostra luz, ficou sem. Palio, MCR, DTR-01, Tubarão 9 e 10 têm trabalho próprio.
