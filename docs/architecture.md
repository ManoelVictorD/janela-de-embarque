# Arquitetura — janela-de-embarque

## Visão
Microsserviço HTTP sem estado e sem banco: a resposta é função pura de
(aeroporto, data, hora do voo, tipo, chuva, trajeto, condições) sobre
dados embarcados versionados. A demo estática espelha o mesmo motor no
navegador, sobre os mesmos dados (`demo/demo-data.json`, consistência
cobrada por teste).

## Camadas
- `core/dados.py` — carrega e valida `data/aeroportos.json` (cache em
  memória; caminho alternativo via `JANELA_DADOS`). Dado editável sem
  tocar no código; versão e fonte viajam em toda resposta.
- `core/janela.py` — motor determinístico: fator de pico do dia
  (calendário), base por tipo/porte, extras (horário, bagagem,
  check-in, mobilidade), teto/piso, chuva sobre o trajeto, horas de
  chegada e de saída com virada de dia.
- `app.py` — FastAPI: validação, teto de corpo em fluxo, rate limit
  por IP, headers, chave opcional/obrigatória em prod, OpenAPI.
- `cli.py` — mesmos cálculos no terminal + servidor local.
- `demo/` — HTML/CSS/JS puro, CSP restritiva, saída só com
  `textContent`, console silencioso verificado no Chromium (A39).

## Decisões
- **Chuva informada, nunca inventada:** sem fonte externa de previsão,
  quem chama informa `chuva_mm`; a API declara a natureza de estimativa.
- **Chuva mexe no trajeto, não na antecedência** — separar os dois
  relógios (dentro do aeroporto × caminho até ele) é o coração do modelo.
- **Sem persistência nem log do pedido:** privacidade por construção.
- **Fail-closed em produção:** sem `JANELA_API_KEY`, a API não sobe.

## Segurança
Ver [THREAT-MODEL.md](../THREAT-MODEL.md),
[SECURITY.md](../SECURITY.md), [MATRIZ-TESTES.md](MATRIZ-TESTES.md) e
[INCIDENT-RESPONSE.md](INCIDENT-RESPONSE.md). CI bloqueante com
Actions fixadas por SHA e `actions.lock`.
