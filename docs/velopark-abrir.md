# Velopark: abrir no jogo (passagem para o Claude Code, 30/12/2026)

Ler antes: `docs/velopark.md`. Esta branch (`velopark`) sai da `0.6.1.2`. O motor compilou para Windows com GCC (mingw) e a `velopark_test` passou, mas **ninguem abriu o jogo com esta pista ainda**.

## Tarefa
1. Compilar o motor e abrir o Velopark em Treino livre, sem robos. Sem placa de video: Wine + desenho por software (ja funcionou na 0.5.5, ver `docs/RELEASE-0.5.5.md`). `tools/mingw/falta.h` completa o que falta no mingw: `x86_64-w64-mingw32-g++-posix -std=gnu++20 -fno-char8_t -include tools/mingw/falta.h`.
2. Tirar fotos do jogo de verdade: reta, primeira chicane, grampo sul, entrada e saida do box na arrancada, passarela, viaduto, patio do infield, canto norte. Usar o modo drone (tecla F; T = de cima; G = foto).
3. Conferir: carga da pista sem erro, muros lisos, piso sem piscar nem rasgar (asphalt2, cascalho e conc_claro sobre a grama), pneus desenhados pelo motor na base escura, passarela e viaduto ligados ao chao, texturas novas (`muro`, `guard`, `borracha`, `kerb_br`).
4. Dirigir pelo box: sair pela esquerda, limitador ate a entrada da arrancada (`lim1`), livre dali em diante, sair pelo vao do muro e voltar a pista.
5. Corrigir o que aparecer nos geradores (`tools/geo`), nunca so no arquivo gerado, e rodar a `velopark_test` de novo.

## Regras do Raphael
- **Robos so com autorizacao dele**: nao treinar nem testar.
- Nada de outros jogos entra no repositorio.
- Nao juntar na `0.6.1.2` nem lancar versao sem ele pedir. Commits so na `velopark`.

## Em aberto com ele
- "Pitlane uns 4 m mais alto": o relevo da ANA ja deixa o infield ~4 m acima da reta principal; falta ele dizer se era pedido ou defeito.
- Se o limitador volta no trecho final, depois da arrancada.
- Barreira invisivel no miolo do grampo sul (limite `far` em `bake_velopark.py`).
