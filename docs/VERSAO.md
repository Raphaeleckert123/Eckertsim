**Pronto para jogar no Windows 64 bits.** Baixe `EckertSim-...-instalador.exe` e abra: ele instala sem pedir administrador e cria os atalhos. Quem preferir não instalar baixa `EckertSim-...-windows.zip`, extrai tudo e abre `JOGAR.bat`. Precisa de placa de vídeo com Direct3D 12.

O Windows pode avisar que o programa não é conhecido, porque ele não tem assinatura digital: **Mais informações** e **Executar assim mesmo**.

Novidades da 0.4:
- **Multiplayer no motor novo:** sala por convite direto do menu, robôs completando o grid, volta à corrida depois de queda da internet
- **Servidor dedicado** (`EckertServidor.exe`), sem janela, que confere versão, física, regras e acerto e remove quem não bate
- **Menu principal** antes de carregar a pista, tela de carregamento e abertura em cerca de um segundo
- **Sons de menu**, com volume próprio em Ajustes, Som
- **Som novo do MC40**, calculado pela simulação dos gases do K20 turbo. A marcha lenta foi acertada pelos números de um MC50CA real ligado parado, que usa o mesmo motor

Todos na mesma sala precisam da 0.4.

O arquivo `IndySim-Godot-...` é a versão anterior. Ela ainda é a única com spotter, e o multiplayer dela não conversa com o do motor novo.

Falta saber:
- O multiplayer foi testado em um computador só, com queda e atraso de internet simulados. Falta testar entre casas diferentes
- Em Indianápolis os carros ainda não voltam ao box depois da bandeirada
- A relargada depois da amarela ainda demora ou se repete em parte dos casos
- Na chuva, os pilotos do IR-18 ainda batem em parte das corridas em St. Petersburg e Long Beach
- O motor novo só foi testado em uma placa RTX 4060, e a força no volante ainda não foi conferida
