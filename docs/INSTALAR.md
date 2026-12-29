# Como instalar e abrir

Só para Windows de 64 bits.

## Jeito fácil: jogo pronto
1. Abra [Releases](https://github.com/Raphaeleckert123/Eckertsim/releases) e baixe `EckertSim-...-instalador.exe`.
2. Abra o instalador. Ele não pede administrador e cria os atalhos. Deixe pelo menos 5 GB livres.
3. Abra **Eckert Sim**. A primeira abertura de cada pista demora mais, porque o jogo prepara as texturas.

O programa não tem assinatura digital: se o Windows avisar, clique em **Mais informações** e em **Executar assim mesmo**. Quem não quer instalar pode baixar `EckertSim-...-windows.zip`, extrair tudo e abrir `JOGAR.bat`.

Precisa de placa de vídeo com Direct3D 12. Foi testado só em uma RTX 4060 de 8 GB.

A versão em Godot foi descontinuada e não vem mais nos lançamentos.

### No motor novo
No menu escolha pista, carro, sessão, **Tempo**, **Temperatura do ar**, **Vento** e pneu. Com tempo de chuva o jogo já escolhe o pneu de chuva; em **chuva passageira** a escolha é sua. O radar aparece no canto direito da tela, com a previsão embaixo.

| Tecla | O que faz |
|---|---|
| Setas | volante, acelerador e freio |
| Espaço | potência híbrida (só no IR-18) |
| E / Q | sobe / desce marcha |
| N | neutro e ré |
| C | troca a câmera |
| R | volta à pista |
| P | liga e desliga o piloto automático |
| F9 | reinicia o FFB |
| Esc | pausa e ajustes |
| Alt + Enter | tela cheia |

No controle valem os botões da parte 6, menos o painel de ajustes a bordo. Volante: ligue antes de abrir, mapeie em **Volante e FFB** e faça o teste de sentido com as mãos firmes.

## Descontinuado: projeto no Godot
Fica só como histórico: não recebe mais correções nem testes. O código está em `legado/godot`, sem os modelos e as texturas; para abrir o projeto inteiro, baixe a versão [v0.5.3](https://github.com/Raphaeleckert123/Eckertsim/tree/v0.5.3) e siga os passos abaixo nela.

As partes 1 a 3 são para quem quer abrir o projeto no Godot, e as partes 4 a 7 descrevem os comandos dele. A física já vem pronta em `game/bin/indysim.dll`.

## 1. Baixe o Godot
Baixe o **Godot 4.7.1** (versão *Standard*, Windows 64 bits) em https://godotengine.org/download/archive/ e descompacte em qualquer pasta. Ele não tem instalador: é um `.exe` que abre direto.

## 2. Baixe o jogo
Na [página do projeto](https://github.com/Raphaeleckert123/Eckertsim), clique em **Code** e depois em **Download ZIP**. Descompacte em uma pasta com pelo menos 2 GB livres.

## 3. Abra
1. Abra o Godot e clique em **Importar**.
2. Escolha o arquivo `project.godot`, dentro da pasta `game`.
3. Na primeira vez o Godot prepara modelos e texturas. Demora alguns minutos; espere a barra terminar.
4. Aperte **F5** para jogar.

Nas próximas vezes, basta abrir o Godot, escolher o projeto e apertar F5.

## 4. Dirigir
No menu inicial escolha carro, pista e tipo de sessão, e clique em **Ir para a pista**.

| Tecla | O que faz |
|---|---|
| Setas | volante, acelerador e freio |
| Espaço | potência híbrida (só no IR-18) |
| E / Q | sobe / desce marcha |
| C | troca a câmera |
| M | troca o ponto de escuta do som |
| R | recomeça; em corrida, volta no fim da fila |
| P | liga e desliga o piloto automático |
| B | parada assistida no box (Indianápolis, no treino) |
| 1 a 0 | ajustes durante a volta: altura, barras, freio e mapa do motor |
| F9 | reinicia o FFB |
| Esc | menu |

## 5. Volante e pedais
1. Ligue o volante antes de abrir o jogo.
2. Na pista, aperte **Esc** e abra a aba **Controles e FFB**.
3. Mapeie volante, acelerador e freio mexendo em cada um quando o jogo pedir.
4. Ligue o FFB e faça o **teste de direção**, com as mãos firmes no volante. Até o teste ser feito, a força fica no mínimo.
5. Ajuste o ganho aos poucos, começando baixo.

O volante não navega no menu: use mouse, teclado ou um controle. Se o volante desconectar, o jogo tenta recuperar sozinho; se não voltar, aperte F9.

## 6. Controle (PS5, PS4, Xbox) e ajudas
Ligue o controle por cabo ou Bluetooth e mexa nele: o jogo passa a usar o controle e liga as ajudas no nível **Aliviado**. Tocar nas setas do teclado devolve a direção ao teclado.

| PS5 (Xbox) | Função |
|---|---|
| R2 / L2 (RT / LT) | acelera / freia |
| Alavanca esquerda | vira |
| R1 / L1 (RB / LB) | sobe / desce marcha |
| X (A) | híbrido |
| Triângulo (Y) | câmera |
| Quadrado (X) | neutro; de novo, parado, ré; de novo, primeira |
| Seta para cima | volta à pista |
| Seta para baixo | abre o painel de ajustes a bordo; com ele aberto, cima e baixo escolhem, esquerda e direita mudam |
| Setas esquerda e direita | diminui e aumenta o ajuste escolhido |
| Options (Menu) | abre o menu; nele, setas andam, X confirma, L1/R1 trocam de aba |

**Ré automática:** pare, solte o freio e freie de novo. Para sair, acelere.
**ABS e TC do MC40 andando:** F1/F2 e F3/F4 no teclado. 

**Painel de ajustes a bordo:** Tab abre, Page Up e Page Down escolhem, vírgula e ponto mudam. No volante, o direcional navega. Ele tem ABS, TC, freio, barras, mapa, força e detalhe do FFB e volume do spotter. Troque qualquer botão em Configurações, aba A bordo.
**Configurações:** botão no menu principal ou Esc na pista; é o mesmo painel.
**Teclado e volante:** N faz neutro e ré. Reduzir marcha com o carro parado também: primeira, neutro, ré.

Em **Esc**, aba **Ajudas**, escolha Aliviado, Intermediário ou Real, ou ajuste uma por uma: ABS, tração, estabilidade, freada assistida, linha ideal, ré e câmbio. O controle guarda as ajudas dele separadas das do volante e teclado. O MC40 tem ABS e controle de tração de série: valem em qualquer nível e se regulam andando, de 0 (desligado) a 10. A freada assistida e a linha funcionam em Tarumã e St. Petersburg, não no oval.

## 7. Spotter
Em corrida, o spotter avisa carro ao lado, carro parado à frente, bandeiras, posição e última volta. O texto aparece na tela e a voz é a do próprio Windows, tocada como rádio por cima do motor. Na primeira vez o jogo grava as frases na pasta de dados dele. O volume vai até 200%.
- Volume: **Esc**, aba **Som**, "Spotter: volume da voz". Em 0 ele fica desligado.
- Só aparece o texto, sem voz? Instale a voz em português no Windows: Configurações, Hora e idioma, Fala.

## 8. Se estiver lento
**Esc**, aba **Imagem**: baixe a "Qualidade gráfica" (vale na hora) ou ponha um "Limite de quadros por segundo".
Na mesma aba dá para trocar o "Filtro de imagem" e a "Hora do dia".

## Problemas comuns
| Problema | O que fazer |
|---|---|
| Aviso de que `IndySim` ou `indysim.dll` não foi encontrado | confira se `game/bin/indysim.dll` existe; o antivírus pode ter separado o arquivo |
| Erros vermelhos na primeira abertura | espere a preparação terminar, feche o Godot e abra de novo |
| Tudo cinza ou sem textura | feche o Godot, apague a pasta `game/.godot` e abra de novo para refazer a preparação |

## Corrida online
No menu, **Jogar online**.

- **Entrar:** copie o convite que você recebeu (começa com `eckertsim://`) e clique em **Colar o convite e entrar**.
- **Criar sala:** escolha pista, carro e clima na tela inicial, depois **Abrir a sala** e **Copiar o convite**. As vagas sem gente ficam com os robôs.
- **Todos precisam da mesma versão.** O servidor confere versão, física, pista, carro e acerto, e remove quem for diferente.
- **Esc** só abre com o carro parado. Depois da bandeirada, leve o carro ao box; Esc encerra a sua prova.
- **Internet caiu?** O jogo religa sozinho por 90 segundos e devolve o seu carro. Se o jogo fechou, use **Voltar à última sala**.

Quem hospeda precisa ser alcançado de fora: IPv6 ou IPv4 público com a porta UDP 24680 liberada no roteador e no firewall. Atrás de CGNAT, use um túnel UDP e escreva o endereço dele ao criar a sala. O jogo pela internet ainda não foi testado com pessoas em casas diferentes.

Servidor sem janela: `EckertServidor.exe --pista=taruma --carros=20 --voltas=20 --mans`. Para o fim de semana completo, acrescente `--treino=15 --classifica=10` (minutos; 0 pula a sessão). Na versão Godot o multiplayer é outro e não conversa com este.

## Compilar você mesmo
Só para quem quer mexer na física: veja "Montar e testar" no [README](../README.md).
