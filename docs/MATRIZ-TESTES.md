# Matriz de testes (A65) — janela-de-embarque

Todas as camadas possíveis, cada uma com teste/evidência, N/A
justificado por superfície inexistente ou GAP nomeado com dono e
prazo — nunca N/A por improbabilidade. Referência: matriz canônica
do programa (40 camadas) e baseline v2.21.

| # | Camada | Teste / evidência / N/A / GAP |
|---|---|---|
| 1 | Unidade | 92 testes pytest (motor, API, CLI, demo, adversarial) em CI bloqueante |
| 2 | Componente | Motor isolado testado por função (pico, chuva, horário) sem HTTP |
| 3 | Integração | API + núcleo + dados embarcados via TestClient; CLI sobre o mesmo núcleo |
| 4 | Contrato/API | OpenAPI publicado e testado (`/openapi.json` com as rotas); GET≡POST cobrado por teste |
| 5 | Sistema | Fluxo completo: CLI e API devolvem a mesma janela do cenário BSB 22/12 |
| 6 | E2E/UI | Demo no Chromium headless (console_check) clicando cenários e calculando |
| 7 | Acessibilidade | axe-core automatizado no job `visual-gate` do CI (`scripts/visual-check.mjs`, teto 0 violações critical/serious em `scripts/visual-check.json`, 3 viewports 1440/768/390), além de HTML semântico, labels e foco visível (ESP-14, 22/12/2026) |
| 8 | Visual/regressão | Screenshot diff contra baselines versionadas nos 3 viewports 1440/768/390 no job `visual-gate` do CI (`scripts/visual-check.mjs`, console zero e overflow zero no mesmo gate) (ESP-14, 22/12/2026) |
| 9 | Performance | Motor O(1) sem I/O por consulta; demo estática sem recursos externos |
| 10 | Carga | Rate limit por IP testado (429); sem estado compartilhado além da janela de limite |
| 11 | Estresse | Tetos de corpo (413), faixas fechadas de entrada e teto de antecedência testados |
| 12 | Soak | N/A parcial: processo sem estado nem vazamento por desenho; janela do rate limit expira em 60 s |
| 13 | Spike | Rate limit absorve pico súbito com 429 e recuperação automática |
| 14 | Segurança SAST | Semgrep + CodeQL security-extended bloqueantes no CI |
| 15 | Segurança DAST | ZAP baseline semanal/no push contra a demo publicada (gate em HIGH) |
| 16 | Segurança IAST | N/A — sem runtime instrumentável aplicável a API sem estado/dados |
| 17 | SCA | pip-audit, Trivy fs+imagem, Socket.dev, Dependabot com cooldown, SBOM CycloneDX no CI |
| 18 | Secret scan | Gitleaks (histórico) + TruffleHog --results=verified,unknown + pre-commit + push protection |
| 19 | Fuzz | Atheris 60 s no CI sobre o motor com entradas adversariais |
| 20 | Pentest | N/A autenticado — sem login/dados (ASVS L1); testes adversariais cobrem a superfície pública |
| 21 | Mutação | mutmut 3.10.0 sobre `janela_embarque.core.janela` no workflow agendado `elevacao.yml`, com break em `scripts/check_mutation.py` (ESP-14, 22/12/2026) |
| 22 | Property-based | Gerador com semente fixa em `tests/test_property_based.py` executando no CI (pytest): 400 casos por propriedade, antecedência entre piso e teto, monotonicidade de bagagem, check-in, mobilidade e chuva, ordem sair, chegar e voo, internacional nunca abaixo do doméstico (ESP-14, 22/12/2026) |
| 23 | Snapshot | Resposta do cenário BSB 22/12 fixada por teste (172 min, 07:38) |
| 24 | Compatibilidade | Python 3.12; demo HTML/CSS/JS sem framework, testada em Chromium |
| 25 | Dispositivo | Layout responsivo com grade fluida; sem sensores nem touch especial |
| 26 | Responsivo | Breakpoints testados por CSS (grade auto-fit, barras empilham no mobile) |
| 27 | Offline/PWA | N/A — demo estática sem PWA nem sincronização; nada para sincronizar |
| 28 | Migração/dados | Dados versionados em JSON; troca de versão é commit revisado, rollback = revert |
| 29 | Contrato de dados | Schema mínimo do JSON validado na carga (IATA único, lista presente); demo≡base cobrado por teste |
| 30 | Backup/restore | Sem banco; restore = redeploy do commit íntegro (INCIDENT-RESPONSE) |
| 31 | Caos/resiliência | Sem dependência externa em runtime; erro genérico 500 sem vazar detalhe |
| 32 | Observabilidade | Uptime horário da demo com issue de alerta; health endpoint; sem PII em log |
| 33 | Aceitação/UAT | Critério da dor: pico 22/12 pede mais que dia normal, com decomposição — testado |
| 34 | Regressão | Suíte completa a cada push/PR no CI bloqueante |
| 35 | Smoke/sanidade | CLI smoke no CI (aeroportos + janela BSB) e uptime pós-deploy |
| 36 | Exploratório | Cenários da demo exercitados no console-check (4 cenários + manual) |
| 37 | i18n | pt-BR integral; datas ISO e horas HH:MM sem ambiguidade de fuso (hora local do voo) |
| 38 | Usabilidade | Cenários de um clique, erro recuperável com mensagem, comparação com dia normal |
| 39 | Conformidade LGPD | Sem dado pessoal coletado, gravado ou logado; minimização por construção |
| 40 | Firmware/HIL | N/A — superfície inexistente (sem firmware nem hardware) |

Evidência executável: `python -m pytest -q` (92 testes),
`python scripts/console_check.py` (console silencioso, A39) e os
workflows bloqueantes em `.github/workflows/` (CI, secret-scan, ZAP,
Scorecard, fuzz, socket, pre-commit, uptime, canary-trava).


## Elevação onda 4 — piso A81–A90 (baseline v2.28, regra 46, 16/12/2026)

Ferramenta real com comando que reprova, não menção. Ratchet medido:
threshold no valor atual ou acima; meta de subida registrada (coverage
linhas/funções ≥90, branches ≥85; mutação high=90), próxima subida na
passada seguinte sem descer o já alcançado.

| Camada | Ferramenta real + comando |
|---|---|
| Coverage threshold (A82) | pytest-cov fail_under=92 (medido 92%); roda no CI de push |
| Mutação (A83) | mutmut src/janela_embarque/core/janela.py; break em stryker.conf.json / scripts/check_mutation.py; workflow agendado `elevacao.yml` |
| Axe/a11y (A84) | axe-core no job `visual-gate` do CI via `scripts/visual-check.mjs`, teto 0 critical/serious (fechado em 22/12/2026, ESP-14) |
| Regressão visual (A85) | baselines versionadas e screenshot diff 1440/768/390 no job `visual-gate` do CI (fechado em 22/12/2026, ESP-14) |
| Performance (A86) | PAUSA DE DESIGN: budget de interface aguardando; medição local registrada no relatório da onda 4 |
| Frescor (A87) | frescor: aeroportos atualizado_em, teto 180d |
| innerHTML (A88) | zero atribuições em src (DOM/textContent ou framework) |
| Monolito UI (A89) | nenhum arquivo de UI >800 linhas (conferido na onda 4) |
| Snapshot local (A90) | trabalho a partir de clone com `.git` no HEAD remoto confirmado via API; push com parent = HEAD da hora |

Fechamento ESP-14 de 22/12/2026 (frente B2): linhas 7, 8 e 21 fechadas
com evidência real já executando no CI citada na linha; linha 22
fechada com teste novo de property-based com semente no CI.
