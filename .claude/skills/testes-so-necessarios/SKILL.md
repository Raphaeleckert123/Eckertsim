---
name: testes-so-necessarios
description: Regras de teste do Eckertsim definidas pelo Raphael. Use antes de compilar, testar ou validar qualquer mudanca no projeto.
---

# Testes so os necessarios

- Compilacao e testes so no CI do GitHub (`docs/compilacao.yml` ate a permissao
  de workflows liberar mover para `.github/workflows/`).
- Testar so o que mudou, uma passada por entrega. Nada de bateria excessiva nem loop.
- Nao testar IA nem qualquer coisa fora do escopo da mudanca.
- Codigo no padrao C++ existente: nomes em portugues, `(E)` em estimativa,
  depurado antes de entregar.
- Tudo que fizer gera/atualiza o `.md` de contexto pro Claude
  (`docs/contexto-claude-organizacao.md`): o que foi feito, onde, por que, o que falta.
