# Motor próprio (Direct3D 12)

Pasta `engine/`. Usa a mesma física do jogo (`native/src`) e os mesmos modelos. O jogo no Godot continua sendo a versão jogável.

```
python build.py motor
build/motor.exe game                      # C troca a câmera, Esc sai
build/motor.exe game --foto build/shots   # quatro fotos
build/motor.exe game --mede 8 --vista 1   # tempo de quadro
build/motor.exe game --depura             # avisos do Direct3D, se a camada estiver instalada
```

| Classe | Faz |
|---|---|
| `Janela` | janela e teclado |
| `Gpu` | dispositivo, memória e tabela única de texturas |
| `Glb` | lê os modelos |
| `Cena`, `Modelo`, `Planta` | o que existe e onde está |
| `Desenho` | sombras, cena em HDR, vidro e passagem final |
| `Jogo` | junta física, câmera e cena |

## Pronto

- Tarumã, MC40 dirigido pelo piloto automático, árvores com três níveis de detalhe
- Sombra do sol em quatro faixas, luz física, verniz, 4 amostras por ponto

## Falta

1. Volante, pedais, controle e FFB (o código já é nosso, falta ligar)
2. Som (idem)
3. Outros carros e corrida (idem)
4. Espelhos, painel, HUD e menus
5. Público, boxes, chuva, poeira e fumaça
6. Outras pistas
7. Árvores novas, com folha mais fina e luz calculada
8. Reflexo e luz por ray tracing
9. Compressão nas texturas que faltam (as 8K do chão já usam)
10. Rede

## Texturas 8K

`python tools/geo/texturas_8k.py` cria asfalto, grama e terra em 8K em `build/tex8k`. O motor comprime na primeira vez e guarda. Sem elas usa as de 4K; `--4k` força isso.
