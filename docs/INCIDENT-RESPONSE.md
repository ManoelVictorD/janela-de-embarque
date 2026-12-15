# Resposta a incidente — janela-de-embarque

## 1. Quem age
O mantenedor (Manoel Victor Duarte). Reportes chegam pelo reporte
privado de vulnerabilidades do GitHub (PVR) ou pelo e-mail do
[SECURITY.md](../SECURITY.md). Alerta automático: workflow de uptime
horário abre issue quando a demo sai do ar.

## 2. Conter (nesta ordem)
1. **Site/demo adulterado ou suspeito** — despublicar o GitHub Pages
   (ou reverter para o último commit íntegro conhecido) antes de
   investigar: página adulterada vira isca.
2. **Segredo vazado** — revogar/rotacionar `JANELA_API_KEY` e qualquer
   token primeiro; apagar do histórico depois.
3. **Dependência comprometida** — fixar na última versão boa conhecida,
   rebuildar, republicar e conferir o SBOM contra a lista de versões
   maliciosas.
4. **Conta do mantenedor** — revogar sessões e tokens, trocar
   credenciais, revisar pushes e workflows recentes.
5. **Dado de pico errado induzindo perda de voo** — corrigir
   `data/aeroportos.json`, subir a versão dos dados, registrar no
   CHANGELOG e republicar demo + API na mesma passada.

## 3. Prazos
- Falha crítica explorável: contenção imediata, correção em até 7 dias.
- Demais falhas: próximo ciclo de manutenção, registrado no changelog.
- Resposta inicial a reporte: até 7 dias (SECURITY.md).

## 4. Comunicar
Sem usuários cadastrados, a comunicação é o próprio repositório:
changelog, nota no README quando o impacto for visível e crédito ao
relator, se desejado.

## 5. Registrar (post-mortem)
O que aconteceu, como entrou, o que foi contido, o que muda no
processo (baseline/checklist/CI) para não repetir — registrado no
repositório, com teste de regressão para o achado (A69).
