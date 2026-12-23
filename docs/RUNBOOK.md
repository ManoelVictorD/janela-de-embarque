# Runbook de operação: janela-de-embarque

Procedimento derivado do README, dos workflows em `.github/workflows/`
e de `docs/SLO.md` e `docs/ROLLBACK.md` deste repositório. Nada aqui
foi inventado: sem endpoint, contato ou etapa que o repositório não
tenha. A URL do canário de segurança nunca é acessada nem citada
neste roteiro.

## Escopo

API livre que devolve a hora recomendada de chegada ao aeroporto por aeroporto e dia, cruzando pico previsto, chuva no trajeto e horário do voo, com a decomposição completa, a fonte e a data. A demonstração estática fica em https://manoelvictord.github.io/janela-de-embarque/ e nada sai da página nela.

## Subida local

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m janela_embarque aeroportos
PYTHONPATH=src python -m janela_embarque servidor
```

A API local sobe em 127.0.0.1:8000. A configuração por ambiente está em `.env.example`, com `JANELA_ENV` em allowlist fail-closed.

## Publicação

Push na branch principal dispara `ci.yml`, `canary-trava.yml`, `dependency-review.yml`, `elevacao-esp.yml`, `elevacao.yml`, `fuzz.yml`, `pre-commit.yml`, `scorecard.yml`, `secret-scan.yml`, `socket-pip.yml` e `zap.yml`. O workflow `pages.yml` publica a demonstração e `release.yml` cuida das releases.
Não publique com CI vermelho.

## Saúde e verificação

Confira `uptime.yml`, a demonstração abrindo com console limpo e uma consulta conhecida conferindo com a decomposição do README: pico, chuva e trajeto somando a antecedência recomendada.
O `docs/SLO.md` pede demonstração e serviço disponíveis e íntegros,
com orçamento de erro mensal de 1% das verificações de uptime.
Falha de uptime só fecha com recuperação verificada, nunca por
silêncio.

## Incidente

- Recomendação errada: reproduza pela CLI com os mesmos aeroporto, data, hora do voo, chuva e trajeto antes de mexer na regra; a decomposição mostra de onde cada minuto veio.
- Dado de pico vencido: atualize a base com fonte e data e registre no `CHANGELOG.md`.
- Roteiro geral em `docs/INCIDENT-RESPONSE.md`.
- Registre o observado, o commit em produção e o horário antes de
  corrigir. Correção entra pelo fluxo normal, com CI verde, nunca por
  edição direta no artefato publicado.
- Vulnerabilidade ou segredo exposto nunca vai para issue pública:
  siga o canal privado de `SECURITY.md`.

## Rollback

- Identifique a última release ou tag boa em GitHub Releases.
- Restaure o artefato dela: no Pages, redeploy do commit da tag; no
  serviço, a imagem ou o binário da release, sem tocar dado do
  usuário, conforme `docs/ROLLBACK.md`.
- Verifique depois: demonstração abrindo, console limpo e suíte
  verde no commit restaurado.
- Registre causa e correção no `CHANGELOG.md` antes de nova release.
- Exercite este roteiro a cada release maior, como pede
  `docs/ROLLBACK.md`.

## Contatos e papéis

- Mantenedor: conta `ManoelVictorD` no GitHub, dona do repositório.
- Dúvida de uso e bug: templates de issue do repositório, sem dado
  pessoal nem segredo, conforme `SUPPORT.md`.
- Segurança: somente o relato privado descrito em `SECURITY.md`.
- Não há plantão, telefone nem e-mail de suporte publicados neste
  repositório; não prometa prazo fora de `SUPPORT.md` e `docs/SLO.md`.
