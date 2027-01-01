# Produto — janela-de-embarque ✈



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: feature toggles com ciclo de vida (2026-12-25)

Nenhum toggle de experimento ativo hoje, sem hipótese de experimento ligada e sem métrica de guarda coletada. Todo toggle novo nasce registrado com tipo (release, experimento, operação com kill switch ou permissão), dono, prazo de remoção e teste nos dois estados antes de ligar. Experimento só liga com hipótese e métrica de guarda escritas antes. Fonte: Hodgson e Fowler, Feature Toggles, martinfowler.com.

Toggle candidato nomeado: aeroporto recém coberto, tipo release, dono mantenedor, remoção após entrar com fonte e data conferidas, teste nos dois estados (aeroporto fora e dentro da base). Kill switch de operação: retirar o aeroporto da resposta se a fonte de pico for revogada.

## ESP-01 Produto: árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): recomendações de hora de chegada por aeroporto e dia com decomposição completa entendidas, definição registrada sem telemetria coletada hoje e medição apenas local quando houver.

Oportunidades a partir da dor real:
- recomendação genérica de chegada não distingue dia de pico de dia normal em dezembro
- chuva no trajeto e tempo de deslocamento ficam fora da conta que o passageiro recebe
- número único sem decomposição não gera confiança para sair mais cedo
- pico previsto por aeroporto muda por dia e ninguém mostra a fonte nem a data

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| API livre por aeroporto e dia cruzando pico previsto, chuva e horário do voo, com decomposição, fonte e data | adotada | mostra de onde cada minuto veio e distingue o dia de pico |
| recomendação fixa de duas ou três horas para todos | descartada | é justamente a recomendação genérica que falha no pico |
| mapa de trânsito em tempo real como única fonte | descartada por enquanto | sem fonte estável e gratuita, prometeria tempo real que não confirma |
| cadastro com voo e telefone para alerta | descartada | exigiria dado pessoal para conta que a consulta resolve |

Hipótese: ver a decomposição minuto a minuto faz o passageiro aceitar sair mais cedo no dia de pico. Teste de suposição: pessoa consulta Brasília em 22/12 e explica por que a hora recomendada é mais cedo que num dia normal; limiar hipotético de citar pico ou chuva sem ajuda. Sem amostra coletada.

## ESP-01 Produto: Kano (hipótese, sem amostra)

Classificação hipotética de produto, sem questionário aplicado, sem par funcional e disfuncional coletado e sem coeficiente inventado. Regra de decisão: funcionalidade da classe obrigatória incompleta reprova o lançamento; item das classes indiferente e reversa só permanece ou é recusado com a justificativa registrada na tabela. Fonte: Kano, Seraku, Takahashi e Tsuji, Attractive Quality and Must-Be Quality, 1984.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| decomposição completa de cada minuto recomendado | obrigatória | número sem origem não muda comportamento |
| fonte e data junto à recomendação | obrigatória | pico previsto sem proveniência vira chute |
| pico previsto por aeroporto e dia | desempenho | quanto mais aeroporto coberto, mais útil a janela |
| chuva no trajeto e tempo de deslocamento na conta | desempenho | trajeto pior pede chegada mais cedo, de forma proporcional |
| calculadora no navegador sem nada sair da página | atrativa | consulta sem entregar voo nem trajeto |
| quadro de embarque com a decomposição visual | atrativa | lê como painel de aeroporto, não como fórmula |
| resposta em JSON para outros sistemas | indiferente | útil para integrar, não decide uso direto; mantida por ser API |
| porte do aeroporto na resposta | indiferente | contexto de leitura; justificado sem virar regra |
| promessa de não perder o voo | reversa | criaria garantia falsa; recusada |
| hora única sem decomposição nem fonte | reversa | voltaria à recomendação genérica; recusada |

## ESP-01 Produto: CD3 (custo de atraso dividido pela duração)

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto (unidade relativa de 1 a 10), sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila ordenada da maior para a menor razão, com recálculo quando escopo ou prazo mudar. Fonte: Donald G. Reinertsen, The Principles of Product Development Flow, 2009.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| aviso de frescor vencido da previsão de pico | 9 | 1 | 9,00 |
| exemplo guiado de dia de pico contra dia normal | 8 | 1 | 8,00 |
| cobertura de novos aeroportos com fonte confirmada | 10 | 2 | 5,00 |
| margem por bagagem despachada e voo internacional | 7 | 2 | 3,50 |
| histórico de pico previsto contra realizado quando houver fonte | 6 | 3 | 2,00 |

## ESP-01 Produto: pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas, escritas antes da discussão, agrupadas e convertidas em mitigação, sinal de alerta precoce ou decisão registrada com dono. Fonte: Gary Klein, Performing a Project Premortem, Harvard Business Review, setembro de 2007.

- Causa: passageiro perde o voo achando que a hora recomendada era garantia. Resposta: mitigação: recomendação rotulada como estimativa com decomposição; dono: mantenedor.
- Causa: pico previsto muda e a base fica velha na semana do Natal. Resposta: sinal precoce: fonte e data visíveis; decisão: revisar a previsão a cada coleta; dono: mantenedor.
- Causa: chuva informada é lida como previsão oficial do produto. Resposta: mitigação: chuva rotulada como entrada do usuário; dono: mantenedor.
- Causa: fuso ou virada de dia desloca a janela em uma hora. Resposta: mitigação: testes de timezone e virada de dia na suíte; dono: mantenedor.
- Causa: aeroporto pequeno recebe margem de hub sem aviso. Resposta: mitigação: porte declarado na resposta; dono: mantenedor.

## ESP-01 Produto: mapeamento de suposições

Cada crença classificada em desejabilidade, viabilidade ou factibilidade e posicionada por importância e por evidência observável. Opinião sem observação conta como ausência de evidência. O quadrante importante e sem evidência é testado primeiro, e a decisão de perseverar, pivotar ou encerrar fica registrada com o resultado do teste quando ele rodar. Fonte: David J. Bland e Alexander Osterwalder, Testing Business Ideas, Strategyzer.

| Suposição | Tipo | Importância | Evidência observável | Teste | Decisão registrada |
|---|---|---|---|---|---|
| passageiro quer hora de chegada do dia, não recomendação genérica | desejabilidade | alta | sem evidência observável | teste do quadrante importante sem evidência: consultar dia de pico e explicar a diferença | perseverar se citar pico ou chuva; pivotar a decomposição se não citar |
| pico previsto por aeroporto é localizável em fonte pública | factibilidade | alta | parcial, fonte e data por recomendação | revisar a base a cada coleta de dezembro | perseverar sem inventar pico onde não há fonte |
| API gratuita sustenta manutenção sem receita | viabilidade | média | sem evidência observável | medir esforço de atualização da base de aeroportos | perseverar enquanto couber em uma passada |
| decomposição gera confiança para sair mais cedo | desejabilidade | alta | sem evidência observável | teste de explicação da hora recomendada | pivotar para comparação com dia normal se não convencer |

## ESP-01 Produto: mapa de impacto

Objetivo mensurável: toda recomendação com decomposição, fonte e data, distinguindo dia de pico de dia normal, conferida na API e na calculadora do navegador. Sem entrega órfã de objetivo, ator e impacto. Replanejamento registrado quando o impacto for atingido ou a entrega não mover o comportamento. Fonte: Gojko Adzic, Impact Mapping, gojko.net.

| Ator | Impacto (mudança de comportamento observável) | Entregável | Suposição testável |
|---|---|---|---|
| passageiro | sai mais cedo no dia de pico porque entende de onde veio cada minuto | janela por aeroporto e dia com decomposição | suposição testável: ele explica a diferença para um dia normal |
| mantenedor | atualiza pico previsto só com fonte localizada | base com fonte e data por aeroporto | suposição testável: aeroporto sem fonte não ganha pico inventado |
| sistema que integra a API | consome a janela em JSON com a mesma decomposição | endpoint versionado com fonte e data | suposição testável: a resposta traz os fatores separados |
| companhia aérea | recebe passageiro mais cedo no pico, sem promessa do produto | recomendação rotulada como estimativa | suposição testável: nenhum texto promete embarque garantido |

## ESP-01 Produto: teste de porta falsa e sensibilidade de preço de Van Westendorp (passada de 28/12/2026)

Registro de produto sem número inventado: hipótese aparece como hipótese, sem exposição feita, sem amostra coletada e sem demanda, clique ou preço afirmado como fato. As duas práticas desta passada completam as nove do catálogo ESP-01 neste repo.

### Teste de porta falsa

Candidata ainda sem demanda provada: alerta de mudança da hora recomendada quando o pico previsto ou a chuva do trajeto mudarem depois da primeira consulta. Ponto de entrada real na calculadora da demonstração, junto ao quadro de embarque com a decomposição dos minutos, sugerindo disponibilidade sem cobrar por algo inexistente. Fonte: Testing Business Ideas, seção 2.5 Fake Door.

- Hipótese declarada antes da exposição: quem consulta a janela dias antes quer saber se a recomendação mudou, em vez de guardar uma hora que o pico de dezembro já moveu.
- Limiar de decisão definido antes da exposição: construir só se, na janela registrada, os pedidos de aviso superarem os cliques sem pedido e houver pedidos para mais de um aeroporto; expostos, cliques e pedidos anotados antes de decidir.
- Clique leva a aviso honesto de que ainda não existe, com pedido de aviso opcional, sem cobrança e sem coleta além do pedido.
- Registro do resultado: hipótese, limiar, expostos, cliques e pedidos anotados nesta seção ao fim da janela; sem exposição feita até 28/12/2026, nenhum número é afirmado e a decisão fica pendente da janela.
- Retirada do artefato: a porta sai do ar ao fim da janela do teste, construída ou não a candidata, sem manter promessa no lugar onde a necessidade aparece.

### Sensibilidade de preço de Van Westendorp

Decisão de preço ainda sem faixa provada. Conceito precificado declarado antes da coleta: acesso hospedado à API da janela de embarque, com pico previsto, chuva no trajeto e decomposição completa por aeroporto e dia. Unidade de cobrança declarada: reais por mês, por mil consultas. Perfil e tamanho da amostra: agência pequena, transfer executivo e aplicativo de viagem que hoje usa recomendação genérica de chegada; amostra alvo declarada como estimativa de coleta: 25 respondentes desse perfil, sem amostra coletada até 28/12/2026. Fonte: CRAN, pacote pricesensitivitymeter, Van Westendorp Price Sensitivity Meter Analysis.

Quatro perguntas abertas, nesta ordem, sem valor sugerido na pergunta:
1. Barato demais a ponto de duvidar da qualidade: abaixo de que valor mensal por mil consultas você duvidaria que o pico por aeroporto e dia é dado conferido, e não chute?
2. Barato: a partir de que valor a API pareceria barata diante de um cliente que perde o voo no pico de dezembro?
3. Caro: a partir de que valor ela começaria a parecer cara, mas ainda cogitável para a operação de fim de ano?
4. Caro demais para considerar: acima de que valor você nem cogitaria assinar e voltaria à recomendação genérica igual para todo dia?

- Respostas fora da ordem crescente entre as quatro perguntas são contadas como inválidas, registradas com a contagem e excluídas das curvas por critério declarado antes da coleta, sem correção silenciosa do valor respondido.
- Leitura: curvas acumuladas das quatro respostas sobre a mesma escala de preço; faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal; ponto de indiferença e ponto ótimo lidos só como referência de percepção, nunca como demanda provada.
- Decisão final cruzada com custo de manter o conceito, margem necessária e teste real de compra antes de qualquer preço virar oferta; percepção de preço sozinha não autoriza cobrar.
- Registro do resultado: conceito, unidade, perfil, tamanho da amostra, respostas inválidas, curvas, os quatro pontos e a decisão tomada anotados nesta seção quando a coleta rodar; sem coleta feita até 28/12/2026, nenhuma faixa é afirmada.

## ESP-01 Produto: análise conjunta de escolha (passada de 30/12/2026)

Decisão que a análise precisa sustentar: decidir o pacote da API de hora recomendada de chegada ao aeroporto que agência, companhia e viajante frequente escolheriam em dia de pico e chuva. Registro sem número inventado: atributo e nível abaixo são do produto real já descrito neste documento, hipótese aparece como hipótese e nenhum respondente, escolha, demanda ou preço é afirmado como fato. Fonte: Stanford Graduate School of Business, Conjoint Analysis in Marketing Research: A Review of New Developments, Working Paper 1070.

Atributos poucos e independentes, com níveis realistas e concretos:
- base da recomendação: só horário do voo; voo mais pico previsto do aeroporto no dia; voo, pico e chuva no trajeto com decomposição dos minutos.
- atualização: consulta única; aviso se a hora recomendada mudar depois da primeira consulta; aviso mais nova decomposição com fonte e data.
- integração: calculadora na demonstração; API por aeroporto e dia; API mais quadro de embarque para exibir ao passageiro.
- preço: três níveis em reais por mês por aeroporto acompanhado, fixados antes da coleta a partir da faixa de percepção quando ela existir, sem valor afirmado nesta seção.

Combinações impossíveis ou proibidas declaradas antes da coleta: perfil com recomendação genérica igual em dia de pico e dia normal é proibido, assim como nível sem fonte e data da decomposição apresentada. Perfil combinado fora dessas proibições é montado só com os níveis acima, sem nível novo criado na hora da tarefa.

Tarefa de escolha repetida: em cada tarefa, escolher entre três perfis completos do pacote ou nenhum deles, imaginando orientar passageiro num dia de pico de dezembro com chuva no trajeto. A opção de nenhum fica sempre visível, porque recusar todos os perfis é resposta real e não erro de coleta. A ordem dos perfis e das tarefas varia entre respondentes para a posição não virar atributo escondido.

- Hipótese declarada antes da coleta: quem orienta passageiro valoriza a decomposição auditável dos minutos e o aviso de mudança acima de integrar um quadro bonito sem explicação.
- Perfil e tamanho da amostra: agência, companhia e viajante frequente que hoje recebe recomendação genérica de chegada; amostra alvo declarada como estimativa de coleta: 25 respondentes desse perfil, sem coleta até 30/12/2026.
- Leitura só após a coleta: utilidades parciais estimadas por nível e importância relativa de cada atributo lida pela amplitude entre seus níveis, com a contagem de escolhas de nenhum relatada junto, sem transformar preferência declarada em demanda provada.
- Simulação de preferência só dentro dos níveis testados, nunca extrapolada para nível, preço ou combinação fora da tarefa, e nunca lida como receita ou venda provada.
- Decisão final cruzada com o custo de entregar cada nível escolhido e com teste real de compra ou uso antes de qualquer perfil virar oferta, plano ou preço público.
- Registro do resultado: NÃO executado e sem coleta até 30/12/2026. Quando rodar, atributos, níveis, proibições, tarefas, perfil, tamanho da amostra, utilidades parciais, importâncias relativas, simulações dentro dos níveis testados e decisão tomada serão anotados nesta seção; até lá nenhuma utilidade, importância ou preferência é afirmada.

## ESP-01 Produto: priorização MoSCoW por prazo fixo (passada de 31/12/2026)

Prazo que manda nesta classificação: o prazo nomeado é a janela de entrega declarada da próxima versão, fechada antes do pico de embarques de fim de ano que o próprio produto trata, quando aeroporto cheio e chuva no trajeto tornam a recomendação genérica mais perigosa. A data é o marco declarado do produto, não promessa a cliente nomeado, e nenhum requisito abaixo inventa usuário, demanda, métrica ou preço. Fonte: Agile Business Consortium, What is MoSCoW Prioritization.

Must Have, só o que sem ele a entrega perde o sentido ou fica ilegal, insegura ou inviável, somando no máximo sessenta por cento do esforço da janela:
- hora recomendada de chegada calculada por aeroporto e dia, com pico previsto e chuva no trajeto, porque recomendação igual em dia de pico e dia normal é o defeito que o produto existe para corrigir.
- decomposição dos minutos com fonte e data de cada parcela, porque número sem explicação não é auditável por agência nem por companhia.
- recusa de responder com dado vencido em vez de chutar horário, porque horário velho apresentado como atual faz passageiro perder voo.

Should Have, importante e esperado, mas a entrega ainda se sustenta sem ele se a janela apertar:
- aviso quando a hora recomendada mudar depois da primeira consulta, porque protege quem já se programou, sem impedir a primeira resposta.
- API por aeroporto e dia para integração de agência e companhia, porque amplia o alcance, mas a calculadora já entrega a decisão ao viajante.

Could Have, desejável e primeiro a sair, reservado em torno de vinte por cento do esforço como contingência da janela:
- quadro de embarque para exibir ao passageiro, porque vitrine bonita para o balcão, dispensável para a conta estar certa.
- comparação entre aeroportos da mesma cidade, porque ajuda quem pode trocar de aeroporto, nicho dentro da janela.

Won't Have this time, fora desta entrega com exclusão registrada para não voltar de forma informal:
- reserva de transporte até o aeroporto: exclusão registrada: vender traslado é outro negócio, fora desta versão.
- previsão de atraso do voo em si: exclusão registrada: o produto calcula chegada, não opera a malha aérea.

Na reta final do pico, quadro de exibição e comparação entre aeroportos saem primeiro; decomposição auditável e recusa com dado vencido não saem. Escopo encolhe, a data do pico não, e reclassificação só com registro escrito aqui.

## ESP-01 Produto: pontuação RICE e OKR (passada de 01/01/2027)

Pontuação RICE das iniciativas reais deste produto, na fórmula Reach vezes Impact vezes Confidence dividido por Effort. Reach é alcance estimado por trimestre, Impact segue a escala de 0,25 a 3, Confidence é percentual de confiança na estimativa e Effort é semanas-pessoa. Todos os números são estimativa de planejamento declarada para ordenar o trabalho, nunca métrica de usuário coletada, porque nenhuma telemetria de uso existe hoje neste produto. Fonte do método: Intercom, RICE scoring model.

| Iniciativa | Reach | Impact | Confidence | Effort | RICE | Leitura |
|---|---|---|---|---|---|---|
| aviso quando a hora recomendada mudar depois da primeira consulta | 800 | 3 | 70% | 3 | 560 | quem já se programou é quem mais perde se o pico mudar e ninguém avisar |
| API por aeroporto e dia para agência e companhia | 400 | 2 | 80% | 2 | 320 | integração leva a recomendação auditável para onde a passagem é vendida |
| chuva no trajeto com fonte alternativa quando a principal cair | 600 | 2 | 60% | 3 | 240 | sem chuva no trajeto a decomposição perde a parcela que mais varia |
| comparação entre aeroportos da mesma cidade | 350 | 1 | 80% | 2 | 140 | quem pode trocar de aeroporto ganha opção real em dia de pico |
| quadro de embarque para exibir ao passageiro | 250 | 0,5 | 90% | 1 | 112,5 | vitrine de balcão bonita, mas não melhora a hora calculada |

Ordenação resultante: 1º aviso quando a hora recomendada mudar depois da primeira consulta (560); 2º API por aeroporto e dia para agência e companhia (320); 3º chuva no trajeto com fonte alternativa quando a principal cair (240); 4º comparação entre aeroportos da mesma cidade (140); 5º quadro de embarque para exibir ao passageiro (112,5). Limiar de corte deste ciclo: RICE de pelo menos 190; acima dele a iniciativa entra na fila do ciclo, abaixo espera a próxima rodada de pontuação, sem entrar por entusiasmo informal. Recalcular qualquer número pede registro nesta seção com motivo, para a ordenação não mudar em silêncio.

OKR do ciclo. Objetivo: Hora de chegada que o viajante entende e a agência consegue auditar, minuto a minuto, em dia de pico e em dia normal.
Resultados-chave: (1) linha de base hoje, recomendação com decomposição, fonte e data entregues, sem aviso de mudança posterior; meta, aviso entregue ou registrado como inviável sem dado pessoal, com a razão escrita. (2) linha de base hoje, nenhuma contagem publicada de aeroportos cobertos com fonte conferida; meta, contagem publicada e 100% das respostas com fonte e data de cada parcela. (3) linha de base hoje, zero iniciativas acima do corte RICE entregues; meta, as duas primeiras da ordenação entregues com CI verde e recusa mantida quando o dado vencer.
Sem telemetria de consulta hoje, o OKR mede cobertura provada, proveniência e entrega, nunca passageiro atendido inventado.
