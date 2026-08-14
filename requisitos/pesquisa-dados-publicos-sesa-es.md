# Pesquisa de Dados Públicos — SESA/ES

**Cliente:** SESA — Secretaria de Estado da Saúde do Espírito Santo  
**Escopo:** inventário de dados públicos, o que revelam e oportunidades de projetos com IA (LLM, ML, DL) e cruzamento de fontes  
**Data da pesquisa:** 10/08/2026  

---

## 1. Resumo executivo

O Espírito Santo possui um ecossistema de dados de saúde **acima da média nacional**: microdados de vigilância em CSV, painéis de arboviroses com atualização diária, série histórica de COVID (~1,7 GB), regulação de leitos, estoque de sangue, TabNet estadual/nacional e um observatório de judicialização com ~130 mil processos.

Há, porém, uma **assimetria crítica** para quem for construir produto:

| Camada | Onde está | Granularidade | Atualização |
|--------|-----------|---------------|-------------|
| **CKAN estadual** | [dados.es.gov.br](https://dados.es.gov.br/) | Agregada (ex.: dengue por `ano/mês`) | Frequente (diária em vários recursos) |
| **Microdados SSVS** | [Wiki SESA — Microdados](https://app.wiki.saude.es.gov.br/pt-br/vigilanciasaude/sistema-de-informacao-e-dados/microdados) | Individual (caso a caso, anonimizado) | Após fechamento do exercício |
| **Painéis** | Mosquito/IJSN, COVID, leitos | Município / bairro / semana epidemiológica | Quase tempo real |
| **TabNet / DATASUS** | [TabNet SESA](https://saude.es.gov.br/tabulacao-de-dados-tabnet) | Tabelas cruzadas | Conforme sistema nacional |

**Insight estratégico:** o CKAN sozinho não basta para ML de alto valor — os **microdados da Wiki** e o **painel de arboviroses (bairro/semana)** são o verdadeiro “combustível” para modelos preditivos. O CKAN serve bem a APIs, dashboards e LLMs de consulta.

---

## 2. Mapa das fontes oficiais

### 2.1 Portais e documentos-base

| Fonte | URL | Papel |
|-------|-----|--------|
| Portal Dados Abertos ES (CKAN) | https://dados.es.gov.br/ | Catálogo estadual, API CKAN |
| Organização SESA no CKAN | https://dados.es.gov.br/organization/sesa-secretaria-de-estado-da-saude | 6 conjuntos oficiais da SESA |
| Grupo Saúde | https://dados.es.gov.br/group/saude | SESA + TCEES + IJSN |
| Site institucional SESA | https://saude.es.gov.br/ | Notícias, protocolos, LAI, painéis |
| Plano de Dados Abertos 2025–2027 | https://saude.es.gov.br/plano-de-dados-abertos | PDA + portarias (Decreto 5139-R) |
| Microdados de Vigilância | https://app.wiki.saude.es.gov.br/pt-br/vigilanciasaude/sistema-de-informacao-e-dados/microdados | Download CSV por agravo/ano |
| TabNet | https://saude.es.gov.br/tabulacao-de-dados-tabnet | Tabulações SIM, SINASC, SIH, SIA, PNI… |
| Portal Arboviroses (Mosquito) | https://mosquito.saude.es.gov.br/ | Dengue/chik/zika/oropouche + boletins |
| Painel Arboviroses (IJSN) | https://ijsn.es.gov.br/paineis-interativos/monitoramento-das-arboviroses | Painel interativo diário |
| Painel COVID-19 ES | https://coronavirus.es.gov.br/painel-covid-19-es | Casos, óbitos, microdados CSV |
| Painel Ocupação de Leitos | https://coronavirus.es.gov.br/painel-ocupacao-de-leitos-hospitalares | Censo diário de leitos |
| ICEPi / Lab SUS+Justiça | https://icepi.es.gov.br/projeto-lab-sus-justica | Observatório de judicialização |

Contatos úteis (oficiais nos metadados):

- Notificações / e-SUS VS: `gevs.esusvs@saude.es.gov.br`
- SIM: `sim@saude.es.gov.br`
- SINASC: `sinasc@saude.es.gov.br`

API CKAN (exemplo):

```text
https://dados.es.gov.br/api/3/action/package_search?fq=organization:sesa-secretaria-de-estado-da-saude
```

---

## 3. Inventário dos dados públicos

### 3.1 CKAN — datasets da SESA (organização oficial)

#### A) Doenças e Agravos de Notificação  
**URL:** https://dados.es.gov.br/dataset/doencas-e-agravos-de-notificacao  
**Licença:** CC-BY · **~60 recursos CSV** · Fonte: e-SUS VS (2020+) + SINAN legado  

Schema observado (ex.: dengue): `ano, mes, agravo, notificacao` — **série mensal agregada estadual**.

Agraves disponíveis no CKAN (lista consolidada):

| Grupo | Agravos |
|-------|---------|
| **Arboviroses / vetores** | Dengue, Chikungunya, Zika, Oropouche (via microdados/painel), Febre Amarela, Febre do Nilo, Malária |
| **IST / HIV / TB** | Aids adulto/criança, Gestantes HIV+, Sífilis adquirida/gestante/congênita, Hepatites, Tuberculose, Hanseníase |
| **Respiratórias / exantemáticas** | COVID-19, Coqueluche, Difteria, Sarampo/Rubéola, Varicela, Meningites, PFA |
| **Zoonoses / ambientais** | Leptospirose, Leishmanioses, Chagas aguda/crônica, Raiva, Antirrábico, Animais peçonhentos, Esporotricose, Epizootias, Febre maculosa, Hantavirose, Tracoma, Esquistossomose |
| **Saúde do trabalhador** | Acidente de trabalho grave, Material biológico, LER/DORT, PAIR, Dermatoses, Pneumoconioses, Câncer ocupacional, Transtorno mental relacionado ao trabalho |
| **Toxicologia / violência** | Intoxicações exógenas, Violência interpessoal/autoprovocada, DTA-surtos |
| **Materno-infantil** | Toxoplasmose gestacional/congênita, Tétano neonatal/acidental, SRC |
| **Outros** | Botulismo, Cólera, Febre tifoide, DCJ, Mpox/Monkeypox, Peste |

#### B) Informações de Mortalidade (SIM)  
**URL:** https://dados.es.gov.br/dataset/informacoes-de-mortalidade  
Microdados anuais também na Wiki (2006–2024) com **dicionário de dados**.

#### C) Informações de Natalidade (SINASC)  
**URL:** https://dados.es.gov.br/dataset/informacoes-de-natalidade  
Idem — série 2006–2024 na Wiki + dicionário.

#### D) Regulação de Leitos  
**URL:** https://dados.es.gov.br/dataset/regulacao-de-leitos  

| Recurso | Conteúdo | Período |
|---------|----------|---------|
| Solicitações de leitos | Total mensal | Desde 01/2023 |
| Internações reguladas | Total mensal | Desde 2023 |
| Tempo médio em fila | Média de espera por leito | Desde 2023 |

Amostra (solicitações): jan/2023 = 17.094 → jan/2026 = 23.397 (**+37% em 3 anos**).

#### E) Estoque de Sangue HEMOES  
**URL:** https://dados.es.gov.br/dataset/estoque-de-sangue-hemoes  
Status diário por tipagem (`A-`, `A+`, … `O+`) em categorias: Crítico / Alerta / Estável.  
Amostra 2026: tipagens `O-`, `O+`, `A-`, `A+` frequentemente em **Crítico**.

#### F) COVID-19  
**URL:** https://dados.es.gov.br/dataset/dados-sobre-pandemia-covid-19  

- `microdados-painel-covid-19.csv` — **~1,72 GB**
- Contratos emergenciais + alterações + execução (transparência financeira)

Painel correspondente: https://coronavirus.es.gov.br/painel-covid-19-es  

---

### 3.2 Microdados de Vigilância (Wiki SSVS) — ouro para ML

**URL:** https://app.wiki.saude.es.gov.br/pt-br/vigilanciasaude/sistema-de-informacao-e-dados/microdados  

Iniciativa da Subsecretaria de Vigilância em Saúde (SSVS/SESA), com ênfase em pesquisa. Bases liberadas **após fechamento do exercício** pelo NESIS/SESA.

Cobertura típica:

- **Morbidade (SINAN / e-SUS VS):** dezenas de agravos, série ~2006–2024 (alguns a partir de 2014/2020)
- **Mortalidade (SIM-ES):** 2006–2024 + dicionário
- **Natalidade (SINASC-ES):** 2006–2024 + dicionário
- Arquivos grandes (dengue 2023/2024, COVID 2020–2023) em Google Drive

**Diferença vs CKAN:** aqui o registro é **por caso** (variáveis da ficha de notificação), não só contagem mensal. É a base correta para classificação de risco, clustering espacial, survival analysis e modelos de severidade.

---

### 3.3 Painéis e sistemas operacionais

| Painel / Sistema | O que entrega | Valor para IA |
|------------------|---------------|---------------|
| Monitoramento das Arboviroses (IJSN/CICC) | Dengue, chik, zika, oropouche; município; semana epidemiológica; incidência; óbitos; desde 2022 | Nowcasting, early warning |
| Site Mosquito SESA | Boletins + painel dengue (bairro em algumas visões) | Features espaciais finas |
| Painel COVID + ocupação de leitos | Casos, óbitos, UTI/enfermaria diária | Benchmark histórico de demanda |
| Regulação ambulatorial (SISREG/MV) | Filas de consultas/exames (acesso gestor; transparência parcial) | Predição de fila / absenteísmo |
| Vacina e Confia | Gestão de imunização/estoques | Cobertura × surtos imunopreveníveis |
| Observatório Capixaba de Direito à Saúde | ~130 mil processos desde 2013; gastos; tipo de demanda | NLP jurídico + priorização de oferta |
| Farmácia Cidadã / lista medicamentos SUS | Catálogo assistencial | Cruzamento com judicialização de medicamentos |

---

### 3.4 TabNet / DATASUS (via SESA)

Portal: https://saude.es.gov.br/tabulacao-de-dados-tabnet  

Principais blocos:

1. **Estatísticas vitais** — Mortalidade e Nascidos Vivos (TabNet ES local + Atlas INCA)
2. **Assistência** — SIH (internações/procedimentos), SIA (ambulatório), PNI (doses/cobertura)
3. **Atenção básica** — SIAB histórico, SISVAN / Bolsa Família nutricional
4. **Morbidade hospitalar** — CID por residência/internação; causas externas
5. **Epidemiologia** — Aids, demais notificações, Hiperdia
6. **Financeiro** — SIOPS, transferências SUS, BDAIH
7. **Demografia/socioeconomia** — população IBGE, saneamento, alfabetização

Complemento nacional: [Portal de Dados Abertos do SUS](https://dadosabertos.saude.gov.br/) (arboviroses, CNES, etc.).

---

### 3.5 Dados correlatos no portal estadual (não-SESA, grupo Saúde)

| Dataset | Órgão | Uso em cruzamento |
|---------|-------|-------------------|
| Análise Territorial da Saúde | IJSN | Densidade, aglomerados subnormais, déficit habitacional × SISPACTO/CID |
| Área temática Saúde | TCEES | Estabelecimentos, leitos, equipamentos, gastos municipais |
| Despesas saúde/educação/pessoal | TCEES | Capacidade fiscal municipal vs indicadores epidemiológicos |
| Enfrentamento COVID (finanças) | TCEES | Receitas/despesas/créditos extraordinários |

---

### 3.6 Fontes externas de alto valor para cruzamento

| Fonte | Dados | Cruzamento sugerido |
|-------|-------|---------------------|
| **INMET** | Temperatura, chuva, umidade | Arboviroses, leptospirose, respiratory |
| **IBGE / SIDRA / Censo** | População, renda, saneamento | Incidência padronizada, inequidade |
| **IJSN** | Território, pobreza, desastres | Análise espacial de risco |
| **Defesa Civil (CEPDEC)** | Desastres hidrometeorológicos | Surto pós-enchente (lepto) |
| **CNES / CNPJ saúde** | Capacidade instalada | Oferta vs demanda regulada |
| **SIOPS / TCEES** | Orçamento saúde | Eficiência e judicialização |
| **OpenStreetMap / satélite** | Uso do solo, água parada proxies | Hotspots de Aedes |

---

## 4. O que os dados revelam

### 4.1 Epidemiologia e sazonalidade

- Dengue no CKAN mostra explosões sazonais típicas do verão/outono (ex.: fev/2020 com milhares de notificações mensais no agregado).
- O estado mantém vigilância ativa de **quatro arboviroses** (incluindo Oropouche desde 2024) via CICC — sinal de prioridade política e operacional.
- Série histórica de ~20 anos (2006–2024) em dezenas de agravos permite estudar **antes/depois** de políticas, pandemias e mudanças climáticas locais.

### 4.2 Pressão sobre a rede assistencial

- Solicitações de leitos regulados cresceram de forma consistente 2023→2026.
- Absenteísmo histórico em consultas/exames especializados já chegou a patamares muito altos (reportagens oficiais citam >50% de slots desperdiçados em períodos anteriores) — problema de **gestão de demanda**, não só de oferta.
- HEMOES opera com tipagens críticas de forma recorrente — risco sistêmico de cirurgias e urgências.

### 4.3 Mortalidade, natalidade e ciclo de vida

- SIM + SINASC permitem indicadores clássicos (mortalidade infantil, materna, causas evitáveis, prematuridade, APGAR, tipo de parto) e cruzamento com sífilis/toxoplasmose/HIV gestacional.
- Violência e transtornos mentais relacionados ao trabalho aparecem como agravos notificados — ponte saúde ↔ segurança ↔ trabalho.

### 4.4 Judicialização como sensor de falha do sistema

- Observatório com ~130 mil processos (2013+); só em 2025, ordem de **~15 mil processos** e **> R$ 146 milhões**.
- Perfil dominante: consultas, internações/transferências e medicamentos — ou seja, a judicialização é um **proxy de fila e desabastecimento**.

### 4.5 Lacunas e assimetrias (importante para proposta comercial)

1. CKAN de agravos é **agregado estadual** — perde município/bairro (disponível nos painéis/microdados).
2. Microdados anuais fecham com atraso (ano corrente “em exercício”).
3. Filas ambulatoriais e SISREG têm transparência **mais restrita** ao cidadão do que leitos/COVID.
4. PDA 2025–2027 existe, mas o volume “premium” ainda vive na Wiki e em painéis BI — não 100% padronizado via API.

---

## 5. Projetos de IA — da incremental à disruptiva

Propostas ordenadas por **impacto × viabilidade com dados públicos**. Para cada projeto: problema, técnicas, **dados públicos utilizados**, **resultados esperados** e **riscos**.

### 5.1 Flagships disruptivos (recomendados para pitch SESA)

#### P1 — **Sentinel Arbovírus ES** (early warning multimodelo)

**Problema:** resposta a dengue, chikungunya, zika e oropouche ainda é majoritariamente reativa.  
**Disrupção:** “radar epidemiológico” estadual, não só dashboard.  
**Técnicas de IA:** nowcasting bayesiano / Prophet / TFT; Graph Neural Networks na malha municipal; anomaly detection em séries de notificação.

**Dados públicos a usar**

| Fonte | Recurso | Uso no modelo |
|-------|---------|---------------|
| CKAN SESA | Dengue, Chikungunya, Zika (+ outros arbovírus no dataset de agravos) | Série mensal estadual (baseline / validação) |
| Wiki Microdados SSVS | CSVs anuais de dengue, chik, zika, oropouche (fechamento por exercício) | Features por caso/município; retreino histórico |
| Painel IJSN / Mosquito SESA | Monitoramento das Arboviroses (município, semana epidemiológica, incidência, óbitos) | Nowcasting quase tempo real |
| INMET | Temperatura, chuva, umidade (estações ES) | Preditores climáticos com lag |
| IBGE / IJSN | População, densidade, aglomerados subnormais, déficit habitacional | Incidência padronizada e vulnerabilidade territorial |
| OSM / satélite (aberto) | Uso do solo, proxies de água parada | Hotspots de *Aedes* |

**Resultados que podemos conseguir**

- Score de risco 7–21 dias por município (e, onde o painel permitir, por bairro).
- Alertas operacionais para CICC / Defesa Civil / vigilâncias municipais.
- Simulador “e se chover X mm nas próximas 2 semanas?”.
- Antecipação de picos com ganho típico de **1–3 semanas** vs. leitura só de boletim retrospectivo.
- Ranking de municípios para priorizar mutirão de controle vetorial e leitos em surto.

**Riscos**

- Atraso do fechamento anual dos microdados limita retreino fino no ano corrente.
- Painéis podem não ter API estável — risco de scraping frágil ou dependência de export manual.
- Subnotificação e atraso de digitação no e-SUS VS geram falso negativo / falso positivo.
- Confundir correlação clima–caso com causalidade; alertas sem human-in-the-loop podem gerar “alarme falso” e desgaste político.
- Granularidade bairro exige cuidado com reidentificação e comunicação pública.

---

#### P2 — **RegulaAI — copiloto de filas e leitos**

**Problema:** solicitações de leitos sobem; absenteísmo e judicialização drenam capacidade.  
**Disrupção:** fecha o loop vigilância → assistência → justiça.  
**Técnicas de IA:** forecast de demanda (ML + deep forecasting); RL simulado / offline policy evaluation para cotas; LLM + RAG sobre protocolos de regulação.

**Dados públicos a usar**

| Fonte | Recurso | Uso no modelo |
|-------|---------|---------------|
| CKAN SESA | Regulação de Leitos (solicitações, internações reguladas, tempo médio em fila) | Target principal de previsão |
| CKAN SESA | Doenças/agravos + COVID (quando relevante) | Shock de demanda epidemiológica |
| TabNet / DATASUS | SIH (internações), SIA (ambulatório), CNES | Oferta, produção e perfil de procedimento |
| Observatório Capixaba / ICEPi | Painéis de judicialização (tipo de demanda, município, gasto) | Proxy de fila “estourada” |
| Site SESA | Protocolos e diretrizes de regulação (AVC, SCA, TRS, etc.) | Base RAG para o copiloto do regulador |
| TCEES | Estabelecimentos, leitos, equipamentos | Capacidade instalada por território |

**Resultados que podemos conseguir**

- Previsão mensal/semanal de solicitações e tempo de espera por leito.
- Recomendações de redistribuição de cotas / antecipação de contratualização.
- Alerta de “judicialização iminente” por município ou especialidade.
- Apoio textual ao regulador (“qual protocolo aplicar nesta fila?”) com citação da norma SESA.
- Redução potencial de ociosidade e de tempo médio em fila (métrica de gestão a negociar com a SESA).

**Riscos**

- CKAN de leitos é agregado (mês/total) — sem specialty/município o modelo fica grosso; pode exigir dados adicionais via parceria.
- Filas ambulatoriais (SISREG/MV) têm transparência pública limitada; sem acesso gestor o escopo fica só em leitos.
- RL/otimização mal calibrada pode sugerir alocações clinicamente inadequadas — exige validação médica.
- Confundir aumento de solicitações com piora assistencial (pode ser melhoria de registro).
- Responsabilidade jurídica se o copiloto for interpretado como decisão automática.

---

#### P3 — **Justiça Preventiva em Saúde** (NLP + causal ML)

**Problema:** ordem de R$ 146 mi+/ano em judicialização; demandas em grande parte previsíveis.  
**Disrupção:** transforma passivo jurídico em early warning de política pública.  
**Técnicas de IA:** LLM para classificação de pedidos; propensity/uplift modeling; knowledge graph município ↔ CID ↔ medicamento ↔ processo.

**Dados públicos a usar**

| Fonte | Recurso | Uso no modelo |
|-------|---------|---------------|
| Observatório Capixaba de Direito à Saúde (ICEPi/SESA) | Séries de processos, tipo de demanda, município, despesas | Target e features principais |
| SESA | Lista de medicamentos Farmácia Cidadã / SUS | Match pedido × cobertura administrativa |
| TabNet / DATASUS | SIA/SIH, PNI, produção ambulatorial | Oferta assistencial vs. judicialização |
| TCEES / SIOPS | Gastos com função saúde, RCL municipal | Capacidade fiscal e pressão orçamentária |
| CKAN SESA | Regulação de leitos | Correlação fila hospitalar × ações de internação |
| Site SESA | Notícias, protocolos, linhas de cuidado | Contexto documental para NLP |

**Resultados que podemos conseguir**

- Mapa da “dívida assistencial latente” (onde a fila vira processo).
- Ranking de intervenções com maior ROI jurídico estimado (ex.: +oferta de consulta X no município Y).
- Classificação automática do tipo de demanda (medicamento / consulta / internação / procedimento).
- Painel para SESA, MP, Defensoria e CIB com cenários de redução de gasto judicial.
- Subsidiar contratualização e mutirões com evidência quantitativa.

**Riscos**

- Painéis do Observatório podem não exportar microdados textuais completos dos processos — NLP fica limitado a metadados agregados.
- Inferência causal frágil (confounders socioeconômicos, cultura de ajuizamento local).
- Sensibilidade política: números mal comunicados geram atrito com Judiciário/municípios.
- LGPD se houver tentativa de cruzar com dados nominais de processos (fora do escopo aberto).
- Lista de medicamentos muda — modelo de match precisa de manutenção contínua.

---

#### P4 — **Gêmeo Digital da Rede Capixaba de Saúde**

**Problema:** decisões de expansão de leitos/OSS/contratos sem simulação integrada de impacto.  
**Disrupção:** sandbox de planejamento para secretário / CIB.  
**Técnicas de IA:** agent-based simulation; otimização; surrogates de DL para cenários “what-if”.

**Dados públicos a usar**

| Fonte | Recurso | Uso no modelo |
|-------|---------|---------------|
| TCEES / CNES | Estabelecimentos, leitos, equipamentos | Topologia da rede (nós e capacidade) |
| CKAN SESA | Regulação de leitos | Demanda e filas como fluxo |
| TabNet | SIH, SIA, população IBGE | Produção, morbidade e população atratriz |
| Wiki / CKAN | SIM (mortalidade) | Proxy de desfecho em cenários |
| OSM | Tempo/distância de deslocamento | Acessibilidade geográfica |
| IJSN | Análise territorial da saúde | Vulnerabilidade e equipamento público |

**Resultados que podemos conseguir**

- Simular “e se abrirmos 20 leitos UTI no Norte?” → impacto em fila, deslocamento, custo e óbitos evitáveis (estimados).
- Comparar cenários de regionalização vs. concentração metropolitana.
- Apoiar PPI, planos regionais da RUE e contratualização com OSS.
- Visualização executiva para CIB/SUS-ES.

**Riscos**

- Complexidade alta: MVP demora; risco de “modelo bonito e pouco usado”.
- Dados de capacidade (CNES/TCEES) podem estar desatualizados vs. operação real.
- Validação difícil — ausência de ground truth para óbitos evitáveis contrafactuais.
- Requer buy-in forte da gestão; sem isso vira exercício acadêmico.
- Custo computacional e de manutenção do gêmeo ao longo do tempo.

---

### 5.2 Projetos de alto valor (escopo menor, ROI rápido)

#### P5 — **HEMOES Predict** — previsão de ruptura de estoque por tipagem

**Problema:** tipagens frequentemente em status Crítico/Alerta, com risco a cirurgias e urgências.  
**Técnicas:** time series, classification de status, alertas.

**Dados públicos a usar**

| Fonte | Recurso | Uso |
|-------|---------|-----|
| CKAN SESA | Estoque de Sangue HEMOES (A−…O+, status diário) | Série-alvo |
| TabNet SIH | Procedimentos/cirurgias com alto uso transfusional | Demanda proxy |
| Calendário público | Feriados, campanhas de doação, eventos | Shocks exógenos |

**Resultados:** previsão 3–14 dias de ruptura por tipagem; agenda inteligente de campanhas; dashboard operacional HEMOES/SESA.  
**Riscos:** série de status (Crítico/Alerta/Estável) é ordinal e pode omitir volumes reais; sem dados internos de coleta/descarte o modelo fica grosseiro; falsa tranquilidade se “Estável” mascarar estoque baixo absoluto.

---

#### P6 — **Materno-Infantil 360** — risco de sífilis congênita / mortalidade infantil

**Problema:** agravos gestacionais e óbitos evitáveis exigem vigilância integrada pré-natal → parto → RN.  
**Técnicas:** gradient boosting, survival analysis, scores de risco territorial.

**Dados públicos a usar**

| Fonte | Recurso | Uso |
|-------|---------|-----|
| Wiki / CKAN | SINASC (natalidade) | Características do nascimento e mãe |
| Wiki / CKAN | SIM (mortalidade) | Óbitos infantis/maternos |
| Wiki / CKAN agravos | Sífilis em gestante, sífilis congênita, toxoplasmose gestacional/congênita, HIV gestante | Cadeia de risco perinatal |
| IBGE | População e indicadores sociais | Padronização e inequidade |

**Resultados:** mapa de risco municipal; identificação de falhas na cascata de cuidado (teste → tratamento → RN); apoio ao CEMMI e planos de sífilis congênita.  
**Riscos:** linkage SIM–SINASC–agravo só é possível de forma probabilística/agregada nos dados abertos; subnotificação de sífilis; estigmatização de municípios se ranking for publicado sem contexto.

---

#### P7 — **Trabalho & Saúde** — clusters de LER, acidentes e transtorno mental ocupacional

**Problema:** agravos relacionados ao trabalho são subutilizados para política intersetorial.  
**Técnicas:** clustering espacial, séries, NLP leve em descrições/CNAE quando houver.

**Dados públicos a usar**

| Fonte | Recurso | Uso |
|-------|---------|-----|
| CKAN / Wiki | Acidente de trabalho grave, material biológico, LER/DORT, PAIR, dermatoses, pneumoconioses, câncer ocupacional, transtorno mental relacionado ao trabalho | Núcleo epidemiológico |
| IBGE / RAIS-CAGED (se aberto no período) | Emprego formal por setor/município | Exposição populacional |
| TCEES / IJSN | Perfil econômico territorial | Interpretação de clusters |

**Resultados:** hotspots ocupacionais; priorização de inspeções e ações de saúde do trabalhador; boletins automáticos por regional.  
**Riscos:** forte subnotificação; RAIS/CAGED pode ter restrição de acesso/granularidade; correlação município–setor não prova nexo causal individual.

---

#### P8 — **LeptoFlood** — risco de leptospirose pós-chuva extrema

**Problema:** leptospirose sobe após eventos hidrometeorológicos; resposta ainda lenta.  
**Técnicas:** lagged regression, modelos espaciais, DL leve em grades territoriais.

**Dados públicos a usar**

| Fonte | Recurso | Uso |
|-------|---------|-----|
| CKAN / Wiki | Leptospirose | Casos |
| INMET | Chuva extrema, umidade | Gatilho climático |
| IJSN / CEPDEC | Painéis de desastres no ES; plano de contingência hidrometeorológica SESA | Eventos e vulnerabilidade |
| IBGE | Saneamento / aglomerados | Amplificadores de risco |

**Resultados:** alerta pós-enchente por município; janela de vigilância reforçada; integração saúde–defesa civil.  
**Riscos:** eventos raros → pouca amostra; lag entre chuva, exposição e notificação variável; dependência de qualidade do georreferenciamento do desastre.

---

#### P9 — **Cobertura Vacinal × Surto**

**Problema:** quedas de cobertura precedem retornos de imunopreveníveis (coqueluche, sarampo, varicela).  
**Técnicas:** synthetic control, interrupted time series, causal inference.

**Dados públicos a usar**

| Fonte | Recurso | Uso |
|-------|---------|-----|
| TabNet PNI | Cobertura e doses aplicadas (ES) | Exposição vacinal |
| CKAN / Wiki | Coqueluche, sarampo/rubéola, varicela, PFA, tétano | Desfechos |
| IBGE | População por faixa etária | Denominadores |

**Resultados:** detectar municípios em “dívida imunológica”; estimar casos evitados por ponto percentual de cobertura; apoiar Vacina e Confia / PEI com priorização.  
**Riscos:** mudança de calendário e denominadores distorce série; cobertura nominal ≠ efetividade; Vacina e Confia é sistema gestor (pode não expor microdados públicos).

---

#### P10 — **COVID Legacy Atlas** — aprendizado estrutural da pandemia

**Problema:** o ES gerou um dos melhores acervos COVID estaduais; o aprendizado operacional ainda está pouco sistematizado.  
**Técnicas:** survival analysis, excess mortality, forecast retrospectivo, NLP em contratos.

**Dados públicos a usar**

| Fonte | Recurso | Uso |
|-------|---------|-----|
| CKAN SESA | Microdados painel COVID (~1,7 GB) | Casos/evolução |
| coronavirus.es.gov.br | Painel de leitos / metodologia | Ocupação e regras |
| Wiki / CKAN | SIM + agravo COVID | Óbitos e consistência |
| CKAN | Contratos emergenciais + execução | Gasto × desfecho |
| TCEES | Receitas/despesas enfrentamento COVID | Camada fiscal |

**Resultados:** atlas de lições (o que antecipou colapso de leitos); playbook para próxima emergência; modelos reutilizáveis para influenza/arbovírus graves.  
**Riscos:** viés de testagem ao longo do tempo; arquivos grandes exigem infra; narrativas políticas sensíveis; risco de overfitting a um único evento histórico.

---

### 5.3 Camada LLM / GenAI (produto transversal)

#### P11 — **SESA Copilot (RAG institucional)**

**Problema:** protocolos, PDA, dicionários e bases estão espalhados; gestor perde tempo achando a fonte certa.  
**Técnicas:** embeddings, RAG com citações obrigatórias, function calling para queries no CKAN.

**Dados públicos a usar**

| Fonte | Recurso | Uso |
|-------|---------|-----|
| SESA | Plano de Dados Abertos, portarias, linhas de cuidado, protocolos de regulação | Corpus normativo |
| Wiki Microdados | Definições de caso + dicionários SIM/SINASC | Respostas técnicas |
| CKAN | Metadados e datastore dos 6 datasets SESA | Números com fonte |
| Boletins / notas técnicas (site Mosquito, COVID, vigilância) | Contexto epidemiológico recente | |

**Resultados:** chat interno que responde com link oficial; onboarding rápido de novos servidores; redução de tempo de busca documental; demonstração comercial rápida.  
**Riscos:** alucinação se o grounding falhar; corpus desatualizado após nova portaria; não substitui parecer jurídico/epidemiológico formal.

---

#### P12 — **Gerador automático de boletins epidemiológicos**

**Problema:** redação semanal/mensal consome analistas da vigilância.  
**Técnicas:** pipeline dados → indicadores → LLM redige → humano valida.

**Dados públicos a usar**

| Fonte | Recurso | Uso |
|-------|---------|-----|
| CKAN / painéis arboviroses | Séries de notificação, incidência, óbitos | Tabelas e gráficos do boletim |
| Wiki (fechados) | Microdados para análises especiais | Capítulos temáticos |
| Modelos P1 (se existir) | Scores de risco | Seção de tendência |

**Resultados:** rascunho de boletim em minutos; padronização de linguagem; ganho estimado de 70–90% no tempo de redação (com revisão humana).  
**Riscos:** erro numérico se o LLM “inventar” tabela — mitigar gerando números só via código; tom inadequado em óbitos; necessidade de fluxo de aprovação da SSVS.

---

#### P13 — **Assistente cidadão de transparência**

**Problema:** painéis existem, mas o cidadão comum não traduz gráfico em ação.  
**Técnicas:** RAG + UI conversacional; mapas; respostas só com dados abertos CC-BY.

**Dados públicos a usar**

| Fonte | Recurso | Uso |
|-------|---------|-----|
| Painéis públicos | Arboviroses, COVID, leitos, HEMOES | Perguntas do dia a dia |
| CKAN | Datasets SESA CC-BY | Citação e download |
| Observatório (visão pública) | Judicialização agregada | Transparência de gasto/demanda |

**Resultados:** chat público (“como está a dengue em Cariacica esta semana?”); maior adesão a campanhas; vitrine de governo aberto.  
**Riscos:** interpretação indevida como orientação clínica; pressão de disponibilidade 24/7; dados defasados geram desconfiança; necessidade de disclaimer claro (“não substitui UBS/SAMU”).

---

### 5.4 Matriz de priorização sugerida

| Prioridade | Projeto | Por quê começar |
|------------|---------|-----------------|
| **1** | P1 Sentinel Arbovírus | Dados ricos, dor política atual, CICC já existe |
| **2** | P11 SESA Copilot | Quick win, demonstra domínio do acervo |
| **3** | P2 RegulaAI | Alinha com agenda de redução de filas |
| **4** | P3 Justiça Preventiva | Narrativa forte (R$ 146 mi) + ICEPi parceiro natural |
| **5** | P5 HEMOES Predict | Dataset pequeno, impacto clínico imediato |

---

## 6. Arquitetura de referência (proposta técnica)

```text
┌─────────────────┐   ┌──────────────────┐   ┌─────────────────┐
│ CKAN API/CSV    │   │ Wiki Microdados  │   │ Painéis/TabNet  │
│ (agregado)      │   │ (caso a caso)    │   │ + INMET/IBGE    │
└────────┬────────┘   └────────┬─────────┘   └────────┬────────┘
         │                     │                      │
         └──────────────┬──────┴──────────┬───────────┘
                        ▼                 ▼
              ┌──────────────────────────────────┐
              │ Lakehouse (Bronze/Silver/Gold)   │
              │ - PII scrub / LGPD               │
              │ - Chaves: munícipio, semana, CID │
              └──────────────────┬───────────────┘
                                 ▼
              ┌──────────────────────────────────┐
              │ Feature Store + Model Registry   │
              │ (forecast, risk, NLP, GNN)       │
              └──────────────────┬───────────────┘
                                 ▼
         ┌───────────────┬───────────────────┬──────────────┐
         │ Dashboards    │ Alertas (CICC)    │ Copilot RAG  │
         │ gestores      │ WhatsApp/e-mail   │ protocolos   │
         └───────────────┴───────────────────┴──────────────┘
```

Princípios:
- **LGPD first:** trabalhar agregados públicos; microdados só com variáveis já anonimizadas pela SESA.
- **Reprodutibilidade:** pipelines versionados; cada número com `resource_id` CKAN ou hash do CSV Wiki.
- **Human-in-the-loop:** alertas epidemiológicos nunca disparam ação automática sem validação da vigilância.

---

## 7. Quick wins para as próximas 2–4 semanas

1. **Conector CKAN** — sync diário dos 6 datasets SESA + datastore SQL API.  
2. **Catálogo unificado** — tabela de agravos Wiki × recursos CKAN × dicionários.  
3. **MVP Sentinel** — forecast simples de dengue estadual (série mensal CKAN) + protótipo municipal (scrape/export do painel IJSN, se API não existir).  
4. **Demo Copilot** — RAG sobre PDA + página de microdados + 5 protocolos de regulação.  
5. **One-pager comercial** — “Do painel ao radar”: SESA como referência nacional em dados abertos + IA.

---

## 8. Riscos e cuidados

| Risco | Mitigação |
|-------|-----------|
| Divergência CKAN × painel × microdados | Documentar corte temporal e definição de caso |
| Atraso do fechamento anual | Usar painéis para nowcast; microdados para retreino |
| Reidentificação | Nunca cruzar microdados com bases nominais sem base legal |
| Alucinação de LLM em números | Ferramentas (function calling) obrigatórias para queries |
| Dependência de painel sem API | Negociar feed oficial com PRODEST/IJSN/SESA |

---

## 9. Conclusão

A SESA já publica o essencial para um **portfólio sério de IA em saúde pública**: vigilância profunda, assistência (leitos/sangue), estatísticas vitais e — diferencial raro — judicialização estruturada.

O salto disruptivo não é “mais um dashboard”. É construir o **sistema nervoso preditivo do SUS capixaba**: antecipar arbovírus, filas e ações judiciais com os mesmos dados que hoje só descrevem o passado.

O caminho mais forte comercialmente: **P1 (Sentinel) + P11 (Copilot)** como porta de entrada, evoluindo para **P2/P3** com ICEPi, CICC e Subsecretaria de Regulação.

---

## 10. Referências rápidas

- Portal Dados Abertos ES: https://dados.es.gov.br/  
- SESA: https://saude.es.gov.br/  
- Organização SESA no CKAN: https://dados.es.gov.br/organization/sesa-secretaria-de-estado-da-saude  
- Microdados: https://app.wiki.saude.es.gov.br/pt-br/vigilanciasaude/sistema-de-informacao-e-dados/microdados  
- Plano de Dados Abertos: https://saude.es.gov.br/plano-de-dados-abertos  
- TabNet: https://saude.es.gov.br/tabulacao-de-dados-tabnet  
- Arboviroses IJSN: https://ijsn.es.gov.br/paineis-interativos/monitoramento-das-arboviroses  
- Mosquito SESA: https://mosquito.saude.es.gov.br/  
- COVID ES: https://coronavirus.es.gov.br/painel-covid-19-es  
- ICEPi Lab SUS+Justiça: https://icepi.es.gov.br/projeto-lab-sus-justica  
- Dados Abertos SUS: https://dadosabertos.saude.gov.br/  
- INMET históricos: https://portal.inmet.gov.br/dadoshistoricos  

---

*Documento gerado a partir de pesquisa em fontes públicas oficiais do Governo do ES / SESA / IJSN / TCEES / DATASUS. Valores amostrais refletem o estado dos datasets na data da consulta e podem mudar com atualizações diárias do CKAN.*
