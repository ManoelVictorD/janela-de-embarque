# SLO e recuperação — janela-de-embarque ✈

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Quando chamar uma pessoa (ESP-20, 2026-12-29)

Chamar uma pessoa requer urgência, ação possível e impacto visível no
mesmo momento. Neste serviço, o trio se fecha se a janela calculada
mandar o passageiro sair tarde a ponto de perder o voo, ou cedo a
ponto de perder horas sem necessidade, por erro de fuso ou de regra;
se a API passar a responder sem exigir a chave em produção, abrindo a
porta que deveria estar fechada; ou se dado de viagem de alguém
aparecer para outra pessoa. Lentidão de captura, fila de CI e aviso
de dependência sem exploração conhecida ficam registrados para a
revisão seguinte, sem chamado: alarme que não pede decisão nenhuma
ensina todo mundo a tratar o alarme grave como ruído.
