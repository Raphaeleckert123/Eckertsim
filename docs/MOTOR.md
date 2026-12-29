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

O `--mede` mostra quadros por segundo, tempo de placa e de processador, espera pela placa, RAM, memória de vídeo e uma linha por passe. Para comparar versões, use sempre `--fixo 1`; `--sem-pre` desliga o passe de profundidade.

Outras opções: `--pista taruma|stpete|longbeach|ims`, `--carro <id>`, `--vista 0-4`, `--tam largura altura`, `--4k`, `--depura`.

| Classe | Faz |
|---|---|
| `Janela` | janela, tela cheia, teclado e mouse |
| `Gpu` | dispositivo, memória e tabela única de texturas |
| `Glb`, `Json` | leem modelos e dados |
| `Medidor` | no `--mede`: tempo, pontos, vértices e chamadas de cada passe |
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

- Clima completo: pancadas que andam, radar, água por trecho, spray, gotas, limpador, luz de chuva e som
- Borracha, bolinhas, flat spot e pneu que deforma; fumaça e poeira
- Box com limite de velocidade, espelhos, painel do volante, público e árvores

## Falta

A lista em ordem fica no [roadmap](ROADMAP.md), seção "Fila atual do motor novo".

## Clima

`native/src/pista/clima.h` guarda o tempo e as pancadas em metros; `native/src/pista/piso.h` guarda água, temperatura e borracha em uma grade de 1024 por 64 pontos ao longo da pista. Física, pilotos, imagem, som e radar leem os dois.

`--tempo 0-7`: limpo, sol e nuvens, nublado, garoa, chuva, temporal, torrencial, pancadas. `--temp C`: temperatura do ar. `--chega s`: adianta o tempo até uma pancada estar a tantos segundos da pista. `--video arquivo.mp4`: grava uma volta com som; com `--carros n`, em corrida. `--trailer --video arquivo.mp4`: grava o trailer da chuva, com cortes e sem painel.

`python tools/trilha.py saida.wav segundos` compõe a música dos vídeos. `tools/junta_mp4.py` mistura com o som do jogo.

## Árvores

`python tools/geo/baixa_arvores.py` baixa quatro árvores escaneadas do Poly Haven (CC0). `python tools/geo/arvores_reais.py euc_a euc_b euc_c euc_d pinus pinus_b copa_a copa_b arbusto` transforma cada copa, folha por folha, em raminhos fotografados e faz as vistas de longe. O eucalipto é gerado por esse programa. Sem elas o motor usa as antigas.

## Malhas reduzidas

O IR-18 tem 1,8 milhão de triângulos no arquivo. Ao carregar, `reduz` (`engine/src/base/reduz.cpp`) tira os pontos que não mudam forma, brilho nem pintura: 0,2 mm no nosso carro, 0,8 mm no rival de perto e mais nos níveis de longe. O resultado fica guardado ao lado do modelo (`.malha`, fora do repositório) e é refeito sozinho se o modelo ou a tolerância mudar. A primeira carga de cada carro demora mais; as outras, menos do que antes. `Cena::fatia` junta pedaços vizinhos da pista que têm poucos triângulos.

## Texturas 8K

`python tools/geo/texturas_8k.py` cria asfalto, grama e terra em 8K em `build/tex8k`. O motor comprime na primeira vez e guarda. Sem elas usa as de 4K; `--4k` força isso.

Peças iguais com o mesmo material (os rivais, sobretudo) saem num desenho só, com uma matriz para cada (`Desenho::agrupa`). O vidro fica de fora, porque nele a ordem muda a cor. Conferido por imagem idêntica: Tarumã com 20 carros de 3.686 para 2.868 desenhos, Indianápolis com 33 de 4.088 para 2.254, St. Pete na chuva de 3.433 para 2.369.
