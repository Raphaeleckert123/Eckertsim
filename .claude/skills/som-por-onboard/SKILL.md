---
name: som-por-onboard
description: Capturar e calibrar o som de motor de um carro do Eckertsim pelo padrao do MC40, a partir de onboard dele ou de motor similar. Use ao criar ou corrigir perfil de som de qualquer carro.
---

# Som por onboard (padrao MC40)

- Referencia e onboard real do carro ou de motor similar; audio de terceiros
  nunca entra no repo, so calibra o sintetizador (`native/src/som/motores/perfis.h`).
- A sujeira do som e parte: nao filtrar ate ficar limpo demais.
- Carro na frente dos efeitos: motor e troca audiveis acima de eco, vento e pista.
- Troca de marcha e evento: corte na subida, blip na descida, pancada conforme
  o cambio (sequencial > H manual).
- Medir o giro que a fonte alcanca; acima disso e extrapolacao declarada (E).
- Aspirado nao assobia turbo; so Sigma e turbo alem dos medidos IR18/MC40.
- Fonte por carro no comentario do perfil; valores (E) ate onboard proprio medido.
