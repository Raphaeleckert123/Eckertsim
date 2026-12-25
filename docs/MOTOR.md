# Motor próprio (Direct3D 12)

Pasta `engine/`. Usa a mesma física do jogo (`native/src`) e os mesmos modelos. Já dá para jogar nele; o jogo no Godot continua no pacote publicado até o motor ter tudo.

```
python build.py motor
JOGAR_MOTOR.bat                                       # joga
build/motor.exe game --prova                          # teste ao vivo de ponta a ponta, mudo e sem volante
build/motor.exe game --foto build/shots --carros 16   # cinco fotos de uma corrida
build/motor.exe game --telas build/shots              # fotos dos menus
build/motor.exe game --mede 8 --carros 20             # tempo de quadro
```

Outras opções: `--pista taruma|stpete|longbeach|ims`, `--carro <id>`, `--vista 0-4`, `--tam largura altura`, `--4k`, `--depura`.

| Classe | Faz |
|---|---|
| `Janela` | janela, tela cheia, teclado e mouse |
| `Gpu` | dispositivo, memória e tabela única de texturas |
| `Glb`, `Json` | leem modelos e dados |
| `Cena`, `Modelo`, `Planta` | o que existe e onde está |
| `Desenho` | sombras, cena em HDR, vidro, passagem final e interface |
| `Tela2D` | texto e formas em 2D |
| `Sim` | física a 2 kHz em linha própria, volante, FFB, ajudas e corrida |
| `Som` | saída de áudio |
| `Entrada` | controle de PS5, PS4 e Xbox |
| `Config` | ajustes, em `config/motor.json`; na primeira vez copia os do jogo no Godot |
| `Hud`, `Menu` | painel na tela e menus |
| `Jogo` | junta tudo |

## Pronto

- Treino livre, corrida contra a IA com amarela e relargada, volta demo, resultado
- Tarumã, St. Petersburg, Long Beach e Indianápolis; MC40 e IR-18
- Volante com mapeamento, FFB e teste de sentido, controle, teclado, ajudas, acerto
- Som dos motores, painel, menus, pausa, tela cheia
- Árvores escaneadas e eucaliptos em Tarumã

## Falta

1. Espelhos, painel do volante e luzes de troca, braços articulados
2. Safety car, resgate, público, boxes e pneus das barreiras (a física deles já roda; falta desenhar)
3. Peças quebradas, poeira, fumaça e chuva
4. Grama de Indianápolis; árvores, água e gente das pistas de rua
5. Spotter, linha ideal e ajustes a bordo
6. Multijogador
7. Sombra e reflexo por ray tracing
8. Pacote para baixar

## Árvores

`python tools/geo/baixa_arvores.py` baixa quatro árvores escaneadas do Poly Haven (CC0). `python tools/geo/arvores_reais.py euc_a euc_b euc_c euc_d pinus pinus_b copa_a copa_b arbusto` transforma cada copa, folha por folha, em raminhos fotografados e faz as vistas de longe. O eucalipto é gerado por esse programa. Sem elas o motor usa as antigas.

## Texturas 8K

`python tools/geo/texturas_8k.py` cria asfalto, grama e terra em 8K em `build/tex8k`. O motor comprime na primeira vez e guarda. Sem elas usa as de 4K; `--4k` força isso.
