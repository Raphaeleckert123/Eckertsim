---
name: publicar
description: Como publicar o IndySim no GitHub (Raphaeleckert123/Eckertsim) sem quebrar quem baixa. Use quando o usuário pedir para mandar, atualizar ou publicar o jogo, e ao terminar uma mudança que deva ir para o repositório.
---

# Publicar o IndySim

O repositório é público e o usuário quer o PC e o GitHub sempre iguais.

## 1. Antes de enviar

1. Se o código nativo mudou, gere a DLL e inclua `legado/godot/bin/indysim.dll` no mesmo envio: quem baixa não compila.
2. Se o motor mudou, copie `build/motor.exe` para `game/bin/EckertSim.exe` e confirme com `git ls-files game/bin` que ele vai junto.
2. Rode os testes do Godot sem janela: `smoke`, `jogador`, `jogador_rua`, `ffb`, `inicio`, `switch`, `spotter`.
3. Atualize `docs/ROADMAP.md`, e `docs/INSTALAR.md` se mudou algo que o jogador vê.
4. Veja a lista de arquivos que vão entrar, incluindo `data/`.

## 2. Nunca enviar

- Foto aérea, imagem comercial, pista ou carro de outro simulador, áudio copiado, logotipo de marca.
- Senha, chave, e-mail ou caminho pessoal.
- Arquivo com mais de 100 MB: o GitHub recusa. Textura original 8K fica em `build/polyhaven`, fora do repositório.

## 3. Depois de enviar

1. Confirme que o PC e o GitHub estão no mesmo ponto.
2. Em mudança grande, baixe uma cópia nova em outra pasta, importe e rode `smoke`.
3. Diga ao usuário o que mudou, o que não foi testado e o que ainda falha.

## 4. Precisa de permissão do usuário

- Baixar programa ou arquivo novo (diga nome, origem e tamanho).
- Forçar envio, apagar histórico ou ramo.
- Mexer em roteador, firewall ou conta.

## 5. Jogo pronto (Releases)

1. Atualize `docs/VERSAO.md`.
2. Envie uma etiqueta nova: `git tag vA.B.C.D && git push origin vA.B.C.D`, com o número da skill `nomes`. O GitHub monta e publica sozinho (`.github/workflows/pacote.yml`, usa `tools/pacote.py`).
3. Confirme na página de Releases que o zip apareceu.

## Assinatura do online

Qualquer linha mudada nos arquivos da lista `assina()` de `build.py` (até comentário, inclusive em `sala.h`) muda `FISICA` e separa quem corre junto. Versão que só mexe em som ou imagem: não toque nesses arquivos, mantenha `VERSAO_JOGO` e confira que `build/gen/assinatura.h` continua igual.
