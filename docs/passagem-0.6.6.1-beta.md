# Passagem para o Claude Code no PC: 0.6.6.1-beta

Branch `teste/junta-0701`, com tudo junto. `VERSAO_JOGO` já está em `0.6.6.1-beta`. Nada foi publicado.

## Instalar e abrir
1. Não apagar nem sobrescrever trabalho local: `git status` primeiro; se houver mudança, usar `git worktree add ../eckertsim-beta origin/teste/junta-0701`.
2. O executável já vem em `game/bin` (compilado na nuvem com llvm-mingw 21.1.8). Para refazer com o compilador do PC: `python build.py motor servidor` e copiar `build/motor.exe` para `game/bin/EckertSim.exe` e `build/servidor.exe` para `game/bin/EckertServidor.exe`.
3. Abrir na raiz: `game\bin\EckertSim.exe game`. Primeiro teste: Turismo 1.4 em Tarumã.

O executável da nuvem nunca abriu num Windows. As fotos saíram de uma cópia de ensaio do mesmo código.

## Testes: ficam com o Raphael
Já passaram na nuvem: `turismo_test`, `carros_novos_test`, `race_test`, `netcode_test`, `rede_test`, `vinculo_test`, `velopark_test` e corrida de 12 carros da 1.4 (`classes_test`, campeonato 4).
Não terminaram: `agua_test` em Tarumã (passou do tempo, sem resultado), `seca_test`, `online_test` e corridas da MBR e da TNBR (campeonatos 5 e 6).
Nunca medido: desempenho na RTX 4060 com a água nova; suspensão em movimento; volante com tração dianteira.

## Olhar com atenção
- Zebras de Tarumã: saída da 2, interna e saída do Tala, saída da 9. Lugar e largura vêm da foto aérea de 26/09/2025; ALTURAS (60, 75, 65 e 80 mm) são estimadas. Mudam em `tools/geo/zebras_taruma.py`, que roda uma vez só sobre os arquivos anteriores (`git checkout <commit anterior> -- game/pistas/taruma`).
- Asfalto atrás da saída do Tala: 1,3 m de largura em toda a zebra. A foto só mostra asfalto escuro no começo; o resto é pelo que o Raphael disse.
- Santa Cruz e Velopark sem robôs, até o Raphael autorizar.

## Publicar a beta, quando o Raphael aprovar
Etiqueta `v0.6.6.1-beta` neste branch. O GitHub monta, testa e publica sozinho como pré-lançamento, com as notas de `docs/VERSAO.md`. Se recompilar ou mudar código, enviar os executáveis novos antes da etiqueta.
