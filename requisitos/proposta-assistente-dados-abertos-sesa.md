# Assistente de consulta a dados públicos da SESA

**Para:** gestão  
**Data da validação técnica:** 13/08/2026  
**Objetivo:** rascunho de um assistente (chat) que responde perguntas com números oficiais, **sem gravar nem indexar as bases**.

---

## Em uma frase

Dá para construir um assistente que consulta **ao vivo** o Portal de Dados Abertos do ES e responde com a fonte oficial. Não precisa copiar os dados para um banco nosso.

Isso vale bem para **doenças de notificação, leitos regulados, estoque de sangue e parte do acervo de COVID**. Não vale — hoje — para “como está a dengue no meu bairro esta semana”, porque esse recorte está em painéis visuais, sem porta de consulta automática.

---

## Como funcionaria

A pessoa pergunta em português. O assistente identifica a base certa, consulta o portal na hora e devolve o número **com o link e a data da consulta**.

Não substitui UBS, SAMU nem parecer da vigilância. É um tradutor de dados abertos.

Não indexar os dados é uma vantagem: o número vem sempre da fonte oficial, e não de uma cópia nossa que pode ficar velha.

---

## O que foi testado de verdade

Em 13/08/2026 acessamos as páginas e as portas de consulta (quando existiam). Resumo:

| Fonte | O site abre? | Dá para o assistente consultar sozinho? |
|-------|----------------|------------------------------------------|
| Portal Dados Abertos ES (SESA) | Sim | **Sim**, na maior parte dos conjuntos |
| Wiki de microdados da vigilância | Sim | **Não** (só download de arquivo, caso a caso) |
| Painel de arboviroses (IJSN) | Sim | **Não** (painel visual, sem consulta automática) |
| Site Mosquito / arboviroses SESA | Sim | **Não** |
| Painel COVID e ocupação de leitos | Sim | **Não** (painel visual) |
| TabNet estadual | Sim (formulário antigo) | **Não** de forma confiável |
| Observatório de judicialização (ICEPi) | Sim (página do projeto) | **Não** (painéis internos de BI) |
| Portal nacional Dados Abertos do SUS | Sim | **Não validamos API estável** nesta rodada |

Conclusão prática: o primeiro produto deve nascer no **Portal de Dados Abertos**. O restante entra depois, se o cliente abrir uma forma oficial de consulta — ou se aceitarmos baixar arquivos (o que já se aproxima de “guardar dados”).

---

## O que o assistente conseguiria responder no primeiro entregável

Abaixo, só o que **consultamos de fato** no portal. Os exemplos são números reais do dia 13/08/2026.

### 1. Doenças e agravos de notificação

**Onde:** [Portal Dados Abertos — Doenças e Agravos](https://dados.es.gov.br/dataset/doencas-e-agravos-de-notificacao)  
**Situação:** consulta automática **ok** em 59 das 60 tabelas. Só **sífilis congênita** está cadastrada, mas sem arquivo para consulta.

**O que vem:** total de **notificações por mês, para o estado inteiro**. Não vem município, bairro nem ficha do paciente.

**Período visto:** em geral 2019 até agosto/2026 (o mês corrente pode estar incompleto).

**Perguntas que dá para responder**

- Quantas notificações de dengue (ou tuberculose, chikungunya, zika, leptospirose, etc.) teve no estado em determinado mês/ano?
- A série subiu ou desceu em relação ao ano anterior?
- Quais agravos a SESA publica nesse portal?

**Exemplo real (dengue no ES, 2024):** jan. 11.444 → fev. 41.044 → mar. 67.590 notificações. Em 2026, até agosto: janeiro 2.792 … julho 4.983 … agosto 1.829 (mês ainda em curso).

**Agravos disponíveis para consulta automática** (lista conferida no portal): dengue, chikungunya, zika, COVID (agravo de notificação), tuberculose, hanseníase, aids adulto/criança, gestantes HIV+, sífilis adquirida, sífilis em gestante, hepatites, leptospirose, leishmanioses, malária, febre amarela, febre do Nilo, raiva, antirrábico, animais peçonhentos, violência interpessoal/autoprovocada, intoxicações, coqueluche, sarampo, varicela, meningites, acidentes de trabalho, LER/DORT, transtorno mental relacionado ao trabalho, monkeypox, entre outros (~59 temas).

**Não dá para responder por aqui:** “dengue em Cariacica nesta semana”, “casos no bairro X”, “quantos internaram”.

---

### 2. Regulação de leitos

**Onde:** [Portal Dados Abertos — Regulação de Leitos](https://dados.es.gov.br/dataset/regulacao-de-leitos)  
**Situação:** consulta automática **ok** nas 3 séries.

**O que vem:** totais **mensais do estado** (sem hospital, município ou especialidade).

| Série | Recorte | Período visto |
|-------|---------|----------------|
| Solicitações de leitos | total no mês | jan/2023 a ago/2026 |
| Internações reguladas | total no mês | jan/2023 a ago/2026 |
| Tempo médio em fila | média em horas | jan/2023 a ago/2026 |

**Perguntas que dá para responder**

- As solicitações de leito cresceram desde 2023?
- Quantas internações reguladas teve em um mês?
- Qual era o tempo médio de espera na fila naquele mês?

**Exemplo real:** jan/2023 = 17.094 solicitações; jan/2026 = 23.397. Tempo médio em jan/2023 ≈ 63 horas; em jan/2026 ≈ 40 horas. Agosto/2026 já aparece, mas com volume menor (mês em curso).

**Não dá para responder:** fila de UTI em Vitória, especialidade, hospital, fila ambulatorial (consultas/exames).

---

### 3. Estoque de sangue (HEMOES)

**Onde:** [Portal Dados Abertos — Estoque de Sangue](https://dados.es.gov.br/dataset/estoque-de-sangue-hemoes)  
**Situação:** consulta automática **ok**.

**O que vem:** status de cada tipagem (**Crítico / Alerta / Estável**), não a quantidade em bolsas. Há cerca de **50 datas** na série — não é um calendário diário contínuo, e as datas vêm em formatos mistos. O registro mais recente na consulta de 13/08 foi **12/08/2026**.

**Perguntas que dá para responder**

- Como está o estoque de O−, O+, A+ etc. na última data publicada?
- Quais tipagens estão críticas nesse dia?
- Houve dias recentes em alerta/crítico?

**Exemplo real (12/08/2026):** O− crítico, O+ crítico, A− crítico, A+ estável, B+ estável, AB− e AB+ em alerta.

**Não dá para responder:** quantas bolsas existem, previsão de ruptura, agenda de doação.

---

### 4. COVID-19 (portal estadual)

**Onde:** [Portal Dados Abertos — COVID-19](https://dados.es.gov.br/dataset/dados-sobre-pandemia-covid-19)  
**Situação:** consulta automática **parcial**.

Há quatro tabelas. Três de **contratos e gastos** da pandemia funcionam bem. A de **casos** funciona, mas com ressalvas importantes (ver abaixo).

#### 4a. Casos (microdados do painel)

**O que vem (por registro):** município, bairro, sexo, faixa etária, raça/cor, sintomas, comorbidades, se internou, classificação (confirmado / suspeito / descartado), evolução (cura, óbito por COVID, óbito por outras causas), datas de notificação e óbito.

**Perguntas que dá para responder** (dentro do recorte publicado)

- Quantos confirmados em Vitória (ou outro município) nessa base?
- Quantos óbitos classificados como “pelo COVID-19”?
- Perfil aproximado (sexo, faixa etária, internação) **se** a pergunta couber em um filtro simples.

**Exemplo real da fatia consultável:** 374.294 confirmados; 7.326 óbitos pelo COVID-19; 3.549 óbitos por outras causas; 37.490 confirmados em Vitória; 6.399 confirmados com internação = “Sim”.

**Ressalvas (precisam ir para o cliente):**

- A consulta automática **não cobre o arquivo inteiro** (~1,7 GB). O portal devolve no máximo cerca de **1,18 milhão** de linhas.
- O arquivo no portal está **parado desde 26/01/2023**. Não é o painel “de hoje”.
- Sem município informado, algumas contagens exigem vários filtros; o assistente deve recusar pergunta vaga em vez de inventar.

#### 4b. Contratos emergenciais da pandemia

Três tabelas consultáveis:

| Tabela | Volume visto | O que traz |
|--------|----------------|------------|
| Contratos | 891 registros | órgão, contratado, CNPJ, objeto, valor, vigência, modalidade, links |
| Alterações | 85 registros | aditivos, supressões, novo prazo, valor acrescido/reduzido |
| Execução | 3.950 registros | empenho, liquidado, pago, função/subfunção, favorecido |

**Perguntas que dá para responder:** quem foi contratado, para quê, de qual órgão, valores e execução orçamentária daquele período emergencial.

---

### 5. Mortalidade e natalidade no mesmo portal

**Onde:** conjuntos [Mortalidade](https://dados.es.gov.br/dataset/informacoes-de-mortalidade) e [Natalidade](https://dados.es.gov.br/dataset/informacoes-de-natalidade)  
**Situação:** os conjuntos **existem**, mas o arquivo está **vazio**. Consulta automática **não funciona**.

Os mesmos temas existem na Wiki (abaixo), como download anual — não como busca ao vivo.

---

## Fontes que abrem, mas o assistente não consulta sozinho (por enquanto)

### Wiki de microdados da vigilância

**Onde:** [Microdados SSVS/SESA](https://app.wiki.saude.es.gov.br/pt-br/vigilanciasaude/sistema-de-informacao-e-dados/microdados)  
**Situação:** página e arquivos **acessíveis**. Testamos o download: dengue 2019 (~40 MB), oropouche 2024 (~2 MB), óbitos 2024 (~10 MB), nascidos vivos 2024 (~19 MB).

**O que tem nesses arquivos (bem mais rico que o portal):** cada linha é um caso. Município, bairro, semana epidemiológica, sexo, idade, classificação, evolução, unidade de saúde. Mortalidade traz causa do óbito; natalidade traz idade da mãe, tipo de parto, APGAR etc. 2025 ainda “aguardando fechamento”; 2026 “em exercício”. Arquivos muito grandes (dengue 2023/2024, COVID 2020–2023) vão para o Google Drive.

**Por que não entra no primeiro entregável:** não há busca. Para responder uma pergunta seria preciso baixar o arquivo inteiro. Isso já é guardar dado — o contrário do combinado.

**Uso honesto no chat:** “essa informação existe na Wiki; o arquivo de 2024 está neste link” — sem calcular o número.

### Painéis (arboviroses, COVID, leitos)

Sites abertos. Arboviroses (IJSN), COVID e ocupação de leitos são **painéis visuais** (Power BI). Dá para uma pessoa olhar; **não há consulta automática oficial** para o assistente puxar “dengue em Cariacica nesta semana”.

É exatamente o recorte que o cidadão mais pergunta — e o que **não** devemos prometer na v1.

### TabNet

O sistema estadual de tabulação **abre** (formulário clássico do DATASUS). Dá para uma pessoa cruzar mortalidade, nascidos vivos, internações etc. **Não é uma consulta moderna e estável** para um assistente. Fora da v1.

### Judicialização (ICEPi / Observatório)

A página do Lab SUS+Justiça está no ar e descreve painéis (histórico, demandas, despesas). Os dados vivem em ferramentas internas de BI, **sem porta pública de consulta**. O assistente pode só apontar o projeto, não calcular “quantos processos em 2025”.

---

## O que dizer “sim” e “não” para o cliente

**Sim, no primeiro entregável**

- Chat que consulta o portal oficial na hora, sem copiar as bases.
- Dengue e dezenas de agravos: série mensal estadual.
- Leitos: solicitações, internações reguladas e tempo de fila (mês a mês).
- Sangue: status por tipagem na última data publicada.
- Transparência da pandemia: contratos e execução (e casos de COVID só com o recorte parado em 2023).
- Toda resposta com link da fonte e data da consulta.
- Recusar pergunta que a base não cobre, em vez de inventar.

**Não, na v1**

- Indexar ou espelhar os CSVs.
- Dengue/arbovírus por município ou semana “de agora”.
- Mortalidade/natalidade ao vivo (arquivo vazio no portal).
- Fila de consulta/exame, hospital a hospital.
- Orientação clínica ou parecer jurídico.
- Números do Observatório de judicialização.

---

## Risco que o gestor precisa conhecer

O assistente só é confiável se **não inventar número**. A regra de produto é: sem consulta bem-sucedida na fonte, a resposta é “não encontrei no dado aberto”.

Há divergência natural entre portal (mês/estado), painel (semana/município) e Wiki (caso a caso, ano fechado). O assistente deve dizer de qual fonte está falando.

---

## Próximo passo sugerido

Uma **demonstração de 1 a 2 semanas**: chat simples + as quatro bases que já respondem (agravos, leitos, sangue e contratos COVID), com citações.

Se o cliente quiser município/semana, o caminho correto não é “ler o painel escondido”: é pedir à SESA/IJSN um **acesso oficial de consulta** (ou aceitar trabalhar com os arquivos da Wiki, o que muda o escopo).

---

*Validação feita em fontes públicas oficiais em 13/08/2026. Totais podem mudar no dia seguinte, sobretudo agravos, leitos e sangue.*
