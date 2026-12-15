# Threat Model — janela-de-embarque

## Ativos
- A integridade da janela (pico não pode virar "dia normal" por truque
  de entrada; estimativa nunca passa por dado oficial).
- A disponibilidade da API (consulta abusiva não derruba o serviço).
- A máquina de quem hospeda (entrada de terceiros não lê arquivo nem rede).
- A confiança de quem viaja (hora errada faz perder o voo).

## Ameaças e controles
| Ameaça | Probabilidade/impacto | Controle | Teste/evidência |
|---|---|---|---|
| Entrada hostil (IATA gigante, NUL, path traversal, emoji) | alta / baixo | Validação de domínio no núcleo; erro sem eco da entrada | `test_aeroporto_hostil_recusado`, `test_erro_nao_ecoa_entrada` |
| Números extremos (NaN, infinito, chuva absurda) | média / médio | Faixas fechadas e `isfinite` em chuva/trajeto/data | `test_numeros_extremos_recusados`, `test_entrada_invalida_recusada` |
| Corpo gigante / chunked (DoS) | alta / médio | Teto de bytes em fluxo antes do parsing; 413 | `test_corpo_grande_413` |
| Abuso de consultas (flood) | alta / médio | Rate limit por IP (429) | `test_rate_limit_429` |
| Estimativa lida como garantia oficial | alta / alto | Natureza, fonte, versão e aviso em toda resposta; limite honesto no README e na demo | `test_resposta_carrega_fonte_e_aviso` |
| Dado de pico desatualizado (calendário muda) | alta / médio | Dados versionados e editáveis sem código; versão na resposta | `data/aeroportos.json`, `test_metadados_declaram_estimativa_e_fonte` |
| XSS na demo via entrada | média / médio | Saída só com `textContent`, CSP `default-src 'self'`, sem recursos externos, frame-buster, console silencioso (A39) | `test_demo_espelha_o_motor`, console-check em CI |
| Chave de API ausente em produção | baixa / alto | Fail-closed: `JANELA_ENV=prod` sem `JANELA_API_KEY` não sobe; comparação em tempo constante | `test_prod_sem_chave_nao_sobe`, `test_chave_exigida_quando_configurada` |
| Supply chain (dependência/Action comprometida) | baixa / alto | Deps fixadas, pip-audit/Trivy/Socket, Actions por SHA + `actions.lock`, Gitleaks/TruffleHog, Dependabot com cooldown | CI bloqueante |
| Segredo vazado no repo | baixa / alto | Gitleaks + TruffleHog `--results=verified,unknown`, pre-commit, push protection | workflows `ci.yml`/`secret-scan.yml` |
| Config de agente/IDE plantada (A70) | baixa / alto | CODEOWNERS em workflows e caminhos de config; nenhum hook versionado | `.github/CODEOWNERS` |
| Vazamento de dado pessoal | baixa / médio | Sem cadastro, sem persistência, sem log do pedido; demo 100% no navegador | revisão de código; `test_post_com_tipos_errados_422` |

Superfícies inexistentes (N/A justificado): sem banco de dados, sem
upload de arquivo, sem autenticação de usuário final, sem pagamento,
sem IA/LLM, sem webhook de saída e sem chamada a serviço externo —
logo sem SSRF, sem SQLi e sem prompt injection nesta versão.

## Cobertura por catálogo (A57–A64)
- **A57 catálogo de ameaças:** superfície mapeada acima (API pública
  sem login, demo estática, CI/supply chain); cobertura declarada por
  superfície, nunca absoluta. Probabilidade baixa não exclui ameaça:
  cada linha tem prevenção, detecção (CI/alertas) e teste ou N/A por
  superfície inexistente.
- **A58 ASVS:** nível L1 aplicável (sem login/dados pessoais); achados
  mapeiam OWASP API Top 10 (validação de entrada, rate limiting,
  erro genérico).
- **A59 LLM/agente:** N/A — não há IA, LLM, MCP nem agente no produto.
- **A60 KEV∩inventário:** SBOM CycloneDX gerado no CI a cada push;
  dependências fixadas e auditadas (pip-audit/Trivy/Dependabot).
- **A61 SLSA:** sem release pública de artefato nesta versão (N/A
  registrado); imagem Docker construída e escaneada no CI.
- **A62 superfícies cloud/K8s/IoT/mobile/desktop:** N/A — só API
  HTTP + site estático; container roda sem privilégio, read-only,
  `cap_drop: ALL`.
- **A63 humano:** mantenedor único; CODEOWNERS nos workflows; PVR
  ligado; mudança sensível passa por revisão do dono.
- **A64 resposta exercitada:** plano em
  [docs/INCIDENT-RESPONSE.md](docs/INCIDENT-RESPONSE.md); uptime
  horário com issue de alerta; matriz de testes em
  [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md) (A65).

## Fora de escopo
- Previsão do tempo e trânsito em tempo real: a chuva e o trajeto são
  informados por quem chama — nenhuma fonte externa é inventada.
- Horário limite oficial de check-in/embarque: quem decide é a companhia.
- Persistência de consultas: a resposta é o resultado.

## Resposta a incidente
Ver [docs/INCIDENT-RESPONSE.md](docs/INCIDENT-RESPONSE.md). Resumo:
revogar `JANELA_API_KEY`, publicar correção com changelog e avisar
pelo SECURITY.md (PVR/e-mail).


15/12/2026 por três rotas (POST na rota web, cliente Python e domínio
alternativo) e travou no ambiente de construção: a política de
aprovação do ambiente negou o POST externo (`policy_denied`, sem
aprovação) e nenhuma URL foi obtida. Nenhuma URL de outro repositório
foi reutilizada e nenhuma foi inventada. O plantio fica como pendência
nomeada do mantenedor: gerar o token tipo web para este repositório e
registrar a URL https aqui e no README, sem nunca acessá-la. A trava

## Canary token (A49)

Tripwire de deteccao plantado neste repositorio (URL unica no README e no
THREAT-MODEL). Nunca acessar para testar — acessar dispara o alarme.

https://canarytokens.com/traffic/tags/sz958fc657zfmkvqo44wnuab0/index.html
