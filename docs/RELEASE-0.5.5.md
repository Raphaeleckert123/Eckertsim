# Eckert Sim 0.5.5

Texto da versão, com o que os testes confirmaram na revisão de 29/12. Base: branch `organizacao/carros-fisica-som`
(pedido do Raphael, 2026-12-28). Open source, licença MIT.

## O que entrou

- **Organização por carro**: física, som e cockpit de cada carro no seu arquivo
  (IR18, MC40, Sigma, MRX, Vettore, Vettore Hayabusa, Spyder, Aldee); a engine
  só desenha. Cockpit próprio por carro; boneco genérico fixo fora do cockpit
  do MC40.
- **Física**: Pacejka completo B/C/D/E por eixo com cambagem e combinado, aero
  por mapa (altura/arfagem/guinada), suspensão por geometria, termodinâmica do
  pneu por setor/camada (os setores ainda não mudam a aderência, só a média), drivetrain elástico com temperatura de embreagem.
- **Carros de referência**: só o Aldee K20 aparece no menu, com o modelo do MC40; os
  outros têm ficha, som e cockpit, mas ainda não têm modelo 3D. Fichas pesquisadas com fonte por dado e (E) no
  resto. Sigma Audi 1.9 turbo com ABS/TC; MRX P3 Duratec aspirado de slick;
  Vettore Duratec (GT2) e cópia Vettore Hayabusa (P3); Spyder e Aldee P4;
  MC40 sem ABS/TC e pneu recalibrado pelo feedback do Arthur Gama (stint de
  1h40 com queda de 2 décimos). MRX, Aldee, Spyder e Vettore sem ABS/TC.
- **Câmbio manual + embreagem** no Vettore Duratec e no Spyder (H, ponto de
  acoplamento, heel-and-toe do piloto, dano se forçar). Hayabusa segue
  sequencial de moto. Ainda não dá para dirigir nenhum dos dois pelo menu.
- **Pneu de rua** para os P4/GT, com seletor no menu.
- **Clima**: direção do vento escolhível e no HUD; clima aleatório dinâmico
  que evolui durante a sessão. Tinta e borracha muito escorregadias na chuva
  (linha −52%, zebra −58%, emborrachado −30%).
- **Danos 0–100%** no menu de Condições.
- **Som**: nova arquitetura aprovada — sample-based por carro (loops locais,
  fora do repo), fallback no sintetizador calibrado por onboard de referência,
  áudio externo e completo pelo RaceSound. MRX e Aldee K20 por gravação quando
  os `.wav` estão em `game/som/<carro>/`.
- **FFB**: Mz do Pacejka, geometria de direção viva, canal de textura,
  elasticidade da coluna, assistência por carro e perfil por base.
- **Setup elaborado**: barras, cambagem, convergência, altura, pressão,
  diferencial e mapa do motor, presets e salvar por carro+pista. Cambagem negativa ajuda a roda de fora.
- **Gráfico**: nitidez adaptativa; TAA/IBL registrados por impacto/custo.
- **Skills do Claude** em `.claude/skills/` e contexto em
  `docs/contexto-claude-organizacao.md`.
- **Aldee registrado** no menu/física/sala (Tarumã); modelo 3D ainda é o do
  MC40 como placeholder declarado.

## Compilação e testes

Motor e servidor compilam para Windows x86-64 e os executáveis de `game/bin` são desta
versão. O motor abriu em Wine com desenho por software: menus, treino, corrida de 12 e
chuva em Tarumã. Física, robôs, rede e fiscal foram comparados com a 0.5.3. Quadros por
segundo, volante e som precisam ser conferidos no PC.

O commit `068770d` não compilava e tinha desligado o FFB novo, o perfil da base e o pneu
de rua; a correção está nos commits seguintes. Para montar o instalador há
`docs/release-0.5.5.yml` (só gera o arquivo, não publica). Enviar uma etiqueta `v*` faz o
`pacote.yml` publicar com os executáveis de `game/bin`.
