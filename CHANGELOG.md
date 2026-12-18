# Changelog — janela-de-embarque

## [Não publicado]

### Adicionado
- Elevações ESP-01–21 aplicadas (especialistas 2026-12-18): documentação de produto/arquitetura/privacidade/SLO/rollback, release fechada com SBOM e atestação, acessibilidade de teclado, lint/format reais e dependências vigiadas.

## Não lançado

- Segurança (ESP-11, 18/12/2026): fail-open por apelido de ambiente
  corrigido — `JANELA_ENV` agora é allowlist com apelidos canonizados
  (`production`/`producao`/`prd`/`live` são produção e exigem
  `JANELA_API_KEY`; ambiente desconhecido não sobe; /docs e OpenAPI só
  em dev explícito, desligados fora dele mesmo com `JANELA_DOCS=true`).
  Regressão em `tests/test_ambiente_fail_closed.py` (31 casos).

- Fechamento total 17/12/2026 (grupo 8): estados de UI carregando/vazio/erro reais e testados, gate visual no CI (axe critical/serious = 0, console zero, overflow zero, regressão 1440/768/390 com baselines olhadas), correções de contraste/overflow na raiz preservando a identidade, testes antecipatórios (A109), matriz de cobertura (A108) e vereditos de especialistas ESP-01–21 (A110) em docs/ESPECIALISTAS.md.


## 1.0.0 — 2026-12-15

- Lançamento: API livre da hora recomendada de chegada ao aeroporto por
  aeroporto/dia, cruzando pico previsto, chuva no trajeto e horário do
  voo, com decomposição, fonte e data.
- Base embarcada versionada e editável (`data/aeroportos.json`,
  versão 2026.12.15-1): 18 aeroportos; único fato externo é a dor do
  pico de dezembro (Brasília ~1,5 milhão no mês, ~51 mil em 22/12).
- Endpoints `GET/POST /v1/janela`, `/v1/aeroportos`, `/v1/pico`,
  `/v1/metodologia`, OpenAPI; CLI completa; demo web testável no
  GitHub Pages com console silencioso.
- 92 testes + fuzzing do motor; CI bloqueante completa (baseline v2.21,
  nascimento completo da regra 39 — ressalva do canário A49 registrada
  no README e no THREAT-MODEL).
