# janela-de-embarque ✈

API livre que devolve a **hora recomendada de chegada ao aeroporto por
aeroporto e dia**, cruzando **pico previsto**, **chuva no trajeto** e
**horário do voo** — com a decomposição completa, a fonte e a data.
Para quem viaja em dezembro e recebe sempre a mesma recomendação
genérica, seja dia de pico ou dia normal.

> ⚠️ **A dor, com data:** dezembro tem pico recorde nos aeroportos
> brasileiros. Só Brasília espera cerca de **1,5 milhão de passageiros**
> no mês, com pico de cerca de **51 mil em 22/12/2026**. A recomendação
> genérica de chegada não distingue esse dia de um dia normal — esta
> API distingue: em 22/12 ela pede dezenas de minutos a mais, e mostra
> exatamente de onde cada minuto veio.

**Demonstração:** https://manoelvictord.github.io/janela-de-embarque/
(calculadora no navegador, quadro de embarque com a decomposição —
nada sai da página)

## Captura de tela

![Captura de tela da interface do projeto](tests/visual/baselines/desktop-1440.png)

## Exemplo

Voo doméstico em Brasília, 22/12 às 10:30, chuva de 12 mm e trajeto de
50 min:

```bash
curl "https://SEU-HOST/v1/janela?aeroporto=BSB&data=2026-12-22&hora_voo=10:30&chuva_mm=12&trajeto_min=50"
```

```json
{
  "aeroporto": {"iata": "BSB", "cidade": "Brasília", "uf": "DF", "porte": "hub"},
  "pico_do_dia": {"fator": 1.9, "rotulo": "pico máximo registrado (22/12)", "nivel": "pico_critico"},
  "antecedencia_recomendada_min": 172,
  "chegar_ao_aeroporto_ate": "07:38",
  "trajeto": {"minutos_base": 50, "chuva_mm": 12, "fator_chuva": 1.5,
              "minutos_ajustados": 75, "margem_imprevisto_min": 20},
  "sair_de_casa_ate": "06:03",
  "comparacao_dia_normal": {"recomendacao_generica_min": 105, "diferenca_min": 67}
}
```

No mesmo voo em dia normal, a antecedência cai para 110 min: são
**62 minutos de diferença** que a recomendação genérica esconde.

## Endpoints

| Método e rota | O que faz |
|---|---|
| `GET /v1/janela?aeroporto=BSB&data=2026-12-22&hora_voo=10:30&tipo=domestico&chuva_mm=12&trajeto_min=50` | Janela completa: chegar até, sair de casa até, decomposição |
| `POST /v1/janela` | O mesmo, em JSON (aceita `bagagem_despachada`, `checkin_online`, `mobilidade_reduzida`) |
| `GET /v1/aeroportos` · `GET /v1/aeroportos/{iata}` | Base embarcada (18 aeroportos) com versão e fonte |
| `GET /v1/pico?data=2026-12-22` | Fator e nível de pico do dia |
| `GET /v1/metodologia` | Modelo inteiro, parâmetros e fonte |
| `GET /openapi.json` · `GET /docs` · `GET /health` | OpenAPI, Swagger UI, saúde |

## Como a janela é calculada

1. **Base** por tipo de voo e porte do aeroporto (doméstico em hub:
   105 min; internacional em hub: 180 min).
2. **Extra de pico do dia** — calendário de dezembro/janeiro e fins de
   semana. 22/12 tem o maior fator do ano (1,90), pelo pico registrado
   em Brasília; Natal, Ano Novo e retorno somam proporcionalmente.
3. **Extra de horário de pico** — manhã cedo e fim de tarde: +15 min.
4. **Bagagem despachada** +20 min; **sem check-in on-line** +15 min;
   **assistência de mobilidade** +30 min. Teto de 300 min.
5. **Chuva estica o trajeto, não a antecedência**: <2,5 mm ×1,15;
   <10 ×1,30; <25 ×1,50; ≥25 ×1,75 — mais margem de imprevisto.

## Dados: estimativa declarada, editável e versionada

A base vive em [`data/aeroportos.json`](data/aeroportos.json)
(versão `2026.12.15-1`, atualizada em 15/12/2026): 18 aeroportos com
porte e fator de pico. **O único fato externo é a dor acima** (pico de
dezembro; Brasília ~1,5 milhão no mês, ~51 mil em 22/12) — todo o
resto é parâmetro de estimativa do modelo, declarado como tal em toda
resposta da API. Editar o JSON muda o comportamento sem tocar no código.

## Limite honesto

Isto é **estimativa declarada**, não recomendação oficial do aeroporto
nem da companhia aérea. Confirme sempre o horário limite de check-in e
de embarque no seu bilhete — quem decide o fechamento do voo é a
companhia. A API não consulta previsão do tempo: a chuva é informada
por quem chama (`chuva_mm`), para não inventar fonte.

## Como rodar

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m janela_embarque aeroportos
PYTHONPATH=src python -m janela_embarque janela --aeroporto BSB --data 2026-12-22 --hora-voo 10:30 --chuva-mm 12 --trajeto-min 50
PYTHONPATH=src python -m janela_embarque servidor   # API em 127.0.0.1:8000
# ou com Docker:
JANELA_API_KEY=troque-esta-chave docker compose up --build
```

Configuração por ambiente (ver `.env.example`): `JANELA_ENV` (allowlist fail-closed: `dev`/`development`/`local`,
`test`/`teste`, `staging`/`homologacao`/`hml`/`qa` e produção como
`prod`/`production`/`producao`/`prd`/`live`; valor desconhecido não
sobe e /docs só nasce ligado em dev), `JANELA_API_KEY`
(obrigatória em qualquer apelido de produção — fail-closed; quando definida, as
consultas de janela exigem o header `X-API-Key`),
`JANELA_RATE_LIMIT_PER_MINUTE`, `JANELA_MAX_BODY_BYTES`, `JANELA_DOCS`,
`JANELA_DADOS` (caminho alternativo do JSON de aeroportos).

## Arquitetura

```
src/janela_embarque/
  app.py            API FastAPI (corpo em fluxo com teto, rate limit, headers, OpenAPI)
  cli.py            CLI (aeroportos, janela, metodologia, servidor)
  config.py         ambiente (fail-closed em prod)
  core/dados.py     base embarcada versionada e editável
  core/janela.py    motor: pico do dia, chuva no trajeto, antecedência, horas
data/aeroportos.json  18 aeroportos + fonte da dor + versão dos dados
demo/               calculadora estática (GitHub Pages, console silencioso)
```

Detalhes em [docs/architecture.md](docs/architecture.md),
[docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md),
[docs/INCIDENT-RESPONSE.md](docs/INCIDENT-RESPONSE.md),
[THREAT-MODEL.md](THREAT-MODEL.md) e [SECURITY.md](SECURITY.md).

## Testes e CI

92 testes: motor (pico por dia/aeroporto, chuva, antecedência
doméstica/internacional, cálculo da hora, teto, virada de dia), API,
CLI, demo e entrada hostil + fuzzing do motor (Atheris). CI bloqueante:
testes, ruff, pip-audit, Gitleaks, TruffleHog, Semgrep, CodeQL
(security-extended), Trivy (fs + imagem), ZAP no site, Scorecard,
Socket.dev, dependency-review, pre-commit, console silencioso (A39),
trava do canário (A49) e uptime horário. Actions fixadas por SHA com
`actions.lock` (transitivas incluídas).


15/12/2026 por três rotas (POST na rota web, cliente Python e domínio
alternativo) e travou no ambiente de construção: a política de
aprovação do ambiente negou o POST externo (`policy_denied`, sem
aprovação) e nenhuma URL foi obtida. Nenhuma URL de outro repositório
foi reutilizada e nenhuma foi inventada. O plantio fica como pendência
nomeada do mantenedor: gerar o token tipo web para este repositório e
registrar a URL https aqui e no README, sem nunca acessá-la. A trava

## Fontes (consultadas em 15/12/2026)

- Dor registrada na aprovação do lote de 15/12/2026 (13/12/2026):
  dezembro com pico recorde nos aeroportos; Brasília com cerca de
  1,5 milhão de passageiros no mês e pico de cerca de 51 mil em 22/12;
  recomendação genérica de chegada que não distingue pico de dia normal.
  É o único fato externo usado — nenhuma outra fonte foi inventada.
- Parâmetros do modelo (bases, fatores, extras): estimativa declarada
  deste projeto, versionada em `data/aeroportos.json` e exposta em
  `GET /v1/metodologia`.

## Licença

MIT — ver [LICENSE](LICENSE). Projeto independente, sem vínculo com
aeroportos, companhias aéreas ou órgãos públicos.

## Canary token (A49)

Tripwire de deteccao plantado neste repositorio (URL unica no README e no
THREAT-MODEL). Nunca acessar para testar — acessar dispara o alarme.

https://canarytokens.com/traffic/tags/sz958fc657zfmkvqo44wnuab0/index.html

## Como usar

```bash
python3 -m pip install -r requirements.txt  # quando houver
```

Testes: rode a suíte do repositório antes de qualquer mudança (comando no `package.json`/CI). Contribuição: veja `CONTRIBUTING.md`.
