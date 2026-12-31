# Passagem: AJR, GT40 P2 e MR18 (31/12/2026, 11:55)

Ramo `carros/gauchos-0612`, saído da 0.6.1.2 (8884bea). Sem merge, etiqueta ou release. Nada aqui foi testado na RTX 4060, no volante ou com som ao vivo.

## Situação

| Carro | Pronto | Falta |
|---|---|---|
| **AJR nº 46** (`ajr`, spec 15) | Forma, pintura, cabine, física, som, menu, oponentes. `game/carros/ajr/ajr.glb`. Compila (mingw) e anda em Tarumã | Raphael ainda não viu a última versão (itens abaixo). Ver por dentro, faróis, luz de freio e oponentes. Docs (`carros_tripo.md`, linha do AJR no `ROADMAP.md`) |
| **GT40 P2** (MC Tubarão) | Câmeras das fotos resolvidas; rodas, asa e espelhos do bruto já tirados (`dados/gt40-p2_p1.npz`) | Quase tudo: ver o plano abaixo. Sem ficha, som, cockpit ou menu |
| **MR18** | No jogo está a versão antiga, recusada por ele. `modelos/mr18_cinza_recusado.glb` é a segunda, também recusada | Parado. Não mexer até ele falar |

## AJR: o que conferir
- **Lateral do bico atrás da suspensão e lataria ao lado da cabine:** estavam com mossas; alisadas hoje com `varrida.alisa`. Bom em render fosco e brilhante, mas ele não viu. As quinas da folha lateral do bico (f entre -330 e 296) são o ponto a olhar.
- **Cor do 46:** preto neutro. O azulado vinha do céu refletido no render, e aparece também em algumas fotos. Faixa vermelha refeita pela foto de lado de 2025; o 46 branco foi para a placa da asa. Bico laranja pelas fotos de 2026. As duas pinturas podem ter detalhes diferentes de um ano para o outro.
- **Câmera de dentro:** posição do olho e luzes em `menu.cpp` ainda não vistas no jogo.
- **Braços da suspensão:** parados, como em todos os carros da 0.6.1.2.
- **Número no placar:** saiu 26 no HUD, não 46.
- **Tempos no piloto automático:** Tarumã 60,12 s (0,4 s fora da pista) e Guaporé 67,28 s. Meta: 1:00 e 1:06.
- **Reais:** pole do 46 em Guaporé 14/03/2026, 1:05,080; Tarumã 28/11/2026, classificação 59,480 e melhor volta 1:00,486.
- **Estimados:** potência com restritor (365 kW), aderência 1,74, carga 3,40, arrasto 1,32, inércias, relações de marcha.
- **Publicados:** V8 LS3, 6 marchas, 920 a 950 kg; no Gaúcho, 1.000 kg e restritor de 44 mm.
- **Testes:** `carros_novos_test` em Tarumã, `cockpit_test` e `som_carros_test` passam. Em Guaporé o teste acusa o `spyder` (87,31 s); não investiguei. `som_danos_test` já falhava na linha 19 antes.

## GT40 P2: plano
O bruto do Tripo é bom em proporção. Medida nas fotos: 5 a 8% largo demais, placas traseiras 50 a 75 mm mais atrás, janela lateral 70 a 85 mm mais à frente (números em `dados/gt40-p2_ba.npz`; o ponto `lip` não vale). `ESC = 1,083` dá entre-eixos de 2,50 m e pneu de 648 mm (estimado: chassi do MR18).

1. Cortar e refazer com folha lisa: caixa aberta do capô e limpadores, relevos dos faróis, para-brisa, vidros laterais, teto, tampa do motor. Os furos em cima dos para-lamas dianteiros são invenção do Tripo.
2. `dobra` para os pontos medidos.
3. À mão: capô com umas 7 lâminas, cantos da frente, splitter com o centro mais alto, duas aletas curvas e uma placa de cada lado, LEDs em C, venezianas da tampa e dos para-lamas de trás, asa dupla com dois apoios no centro, placas grandes, difusor.
4. **Mostrar em cinza ao lado das fotos, com closes, antes de pintar.**
5. Duas pinturas sem logotipos: azul (placas brancas, asa preta) e preto com vermelho nº 5.
6. Física, som com apito alto de turbo, menu, oponentes. `scripts/integra.py` já tem os nomes `gt40_p2` e `gt40_p2_preto`, spec 16.

Dados: Audi 20V turbo, câmbio Hewland TMT, chassi MR18 nº 1 alargado uns 20 cm, cerca de 900 kg. Guaporé 14/03/2026, classificação do nº 5: 1:06,957.

`varrida.remenda` (corta e costura folha nova) **foi escrita e nunca rodou**. Ela usa RBF com vizinhos próximos, que não serve para buraco grande como o do capô; trocar por ajuste em grade inteira.

## Pedidos dele, nas palavras dele
- "Passa tudo pro Claude em uma sessão nova do code, você gasta muito token"
- "finaliza os carros modelados pendentes" / "Falta ajr, mr18 e o gt40 P2"
- MR18: "Cara pqp o mr18 tá horrível" / "Tu usou fotos distorcidas" / "Conserta antes" / "O mr18 ta todo errado"
- "Foca ajr e gt40 p2"
- AJR: "Acerta e pinta" / "A carenagem da pneus dianteiros ali tá esquisits" / "Procure por essas e outras distorções" / "A suspensão não faz sentido tbm"
- AJR é a "versão gaúcho de endurance com as restrições"; GT40 tem "apito insano"
- Som: "Pode ser de outro carro com config similar, um k20 turbo"
- "Pesquise as fotos, você é melhor que eu nisso"

Regras: repositório público, então sem fotos de terceiros nem logotipos. Apagar textura e cor do Tripo. Geração nova no Tripo só com o ok dele. Tempos e medidas estimados devem ser marcados.

## Fotos (só links)
AJR nº 46:
- https://www.velocidadenosangue.com/2026/03/18/endurance-equipe-mottin-racing-conquista-vitoria-com-ajr-46-na-abertura-do-gaucho-de-endurance-em-guapore/
- https://www.gaz.com.br/uploads/2026/05/endurance.jpg (frente, a melhor para o bico)
- https://minamotographics.blogspot.com/2025/11/mottin-takes-it-all-in-gaucho-de.html (IMG_4199: lado, a melhor para a faixa vermelha)
- https://jornalforcadovale.com.br/esporte/bicampeonato-gaucho-endurance-2026/
- https://expansao.co/mottin-racing-vence-em-taruma-e-conquista-bicampeonato-do-gaucho-de-endurance/

AJR, forma: https://nivelandoaengenharia.com.br/pt/blog/2020/05/07/metalmoro-jlm-ajr/ (59 fotos). MR18: https://nivelandoaengenharia.com.br/en/blog/2025/03/13/metalmoro-mr18-2/

GT40 P2: os links não ficaram anotados. As cinco fotos usadas (lado do nº 5, frente, azul em 3/4, azul por trás, carroceria na fábrica) estão com o Raphael, em /mnt/project-files/.task-notes (pasta ref/gt), não aqui.

## Medidas
Eixos em mm: f para a frente (0 no eixo dianteiro), l para a esquerda, z para cima. As medidas saem na escala da foto e vão para a real por `ESC`.
- **AJR:** entre-eixos 2698 × 1,02 = 2,752 m; bitolas 1,622 e 1,571; raios 312 e 327 mm.
- **GT40:** 2305 × 1,083 = 2,50 m.

## Como rodar
Precisa de Python com numpy, scipy, trimesh, embreex, shapely, bpy. Os scripts têm caminhos fixos `/home/user/w` (trabalho) e `/home/user/eck` (repositório): trocar.

```
mkdir -p t_ajr
cp projetos/gauchos/dados/ajr_enc.npz t_ajr/enc.npz
cp projetos/gauchos/dados/ajr_ba.npz t_ajr/ba.npz
python3 tools/tripo/carros/ajr_limpa.py t_ajr
python3 tools/tripo/carros/ajr.py t_ajr 330000 ajr.glb
```
`CINZA=1` antes do `ajr.py` dá a forma em cinza. O GT40 usa os mesmos nomes com `gt40-p2`; `gt40_p2_limpa.py` hoje só faz a primeira poda.

- `tools/tripo/`: `lataria.py` (derrete, vidro, corte), `varrida.py` (para-lama varrido, alisa), `medida.py` (câmeras e dobra), `comum.py` (peças).
- `scripts/ba_ajr.py`, `ba_gt.py`: resolvem as câmeras a partir dos pontos lidos nas fotos.
- `scripts/gv.py`, `quatro.sh`: GLB pronto da câmera da foto ou de perto (`FOSCO=1` separa mossa de reflexo). `fnp.py`: malha crua ao lado da foto.
- `scripts/perto.py`: closes com grade em mm (`GR=1`). `sec.py`: cortes.
- `scripts/integra.py`: registra carro no jogo. **Já rodou para o `ajr`; não rodar de novo.**
- `scripts/afina.cpp`, `af.sh`: volta do piloto com a ficha mexida. `testes.sh`: testes. `foto.sh`, `sync.sh`: jogo no Wine.
- Os outros (`a1` a `a3`, `ed1` a `ed9`, `*_bak`) são rascunhos.

Os brutos do Tripo estão no ramo `projetos/tripo-brutos`, em `projetos/<carro>/`.
