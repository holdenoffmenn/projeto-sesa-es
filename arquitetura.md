# Arquitetura — Assistente SESA Dados Abertos (MVP)

Documento de referência da arquitetura atual do assistente de consulta aos dados abertos da SESA/ES.

**Princípio do MVP:** consulta **ao vivo** no Portal Dados Abertos ES (CKAN). Não há índice local nem cópia das bases.

---

## 1. Visão geral

```mermaid
flowchart TB
  subgraph UI["Interface"]
    ST["Streamlit<br/>app/streamlit_app.py"]
  end

  subgraph Orq["Orquestração"]
    ASK["ask() + on_status"]
    LG["LangGraph<br/>router → especialista → synthesizer"]
  end

  subgraph LLM["Modelo"]
    GEM["Gemini 2.5 Flash<br/>Vertex AI · ADC · codeiard"]
  end

  subgraph Tools["Tools"]
    DATA["Dados: agravo, leitos,<br/>HEMOES, contratos, semestres"]
    MATH["Math: stats, variação,<br/>agregar ano, tendência"]
  end

  subgraph Ext["Externos"]
    CKAN["Portal Dados Abertos ES<br/>CKAN datastore_search"]
  end

  ST -->|pergunta + histórico| ASK
  ASK --> LG
  LG <--> GEM
  LG --> DATA
  LG --> MATH
  DATA --> CKAN
  ASK -->|status em tempo real| ST
  ASK -->|resposta + charts| ST
```

| Camada | Responsabilidade | Onde |
|--------|------------------|------|
| UI | Chat, starters, status, gráficos | `app/streamlit_app.py` |
| API do agente | Monta histórico, invoca grafo, callbacks de status | `assistente_sesa.graph.ask` |
| Orquestração | Multiagente LangGraph | `assistente_sesa.graph` |
| LLM | Planejamento e texto (não inventa números) | Gemini 2.5 Flash via Vertex AI |
| Tools de dados | Fetch CKAN tipado + filtros | `assistente_sesa.tools` |
| Tools matemáticas | Cálculos determinísticos | `assistente_sesa.tools` |
| Catálogo | `resource_id`s e aliases | `assistente_sesa.catalog` |
| Cliente HTTP | `datastore_search` paginado | `assistente_sesa.ckan_client` |
| Gráficos | Extrai `ChartSpec` dos ToolMessages | `assistente_sesa.charts` |

---

## 2. Fluxo do agente (LangGraph)

```mermaid
flowchart LR
  U[Usuário] --> R[router]

  R -->|catalog| C[catalog]
  R -->|analytics| A[analytics]
  R -->|refuse| F[refuse]

  C --> S[synthesizer]
  A --> S
  F --> S

  S --> OUT[Resposta final<br/>+ gráficos]
```

### Nós

| Nó | Papel |
|----|--------|
| **router** | Heurística + LLM. Classifica em `catalog`, `analytics` ou `refuse`. Follow-ups elípticos (“e em fevereiro?”) forçam `analytics` quando há histórico. |
| **catalog** | Explica o que o MVP consulta; tipicamente chama `listar_fontes_disponiveis`. |
| **analytics** | Loop LLM ↔ tools (até 8 passos): consulta CKAN e/ou tools matemáticas; produz rascunho com números vindos só das tools. |
| **refuse** | Recusa elegante para fora de escopo (município/bairro/semana “agora”, SIM/SINASC, clínica, etc.). |
| **synthesizer** | Formata a resposta final em PT-BR (Markdown), preservando fonte e `consulted_at`. |

### Estado do grafo

```text
AgentState:
  messages  — histórico LangChain (Human / AI / Tool)
  route     — catalog | analytics | refuse
  sources   — reservado para metadados de fonte
```

---

## 3. Camada de dados e cálculo

```mermaid
flowchart TB
  A[analytics / catalog] --> T{Tool}

  T --> TA[consultar_agravo]
  T --> TL[consultar_leitos]
  T --> TH[consultar_estoque_sangue]
  T --> TC[consultar_contratos_covid]
  T --> TS[comparar_semestres_agravo]
  T --> LF[listar_fontes_disponiveis]
  T --> TM[math tools]

  TA & TL & TH & TC & TS & LF --> CAT[catalog.py<br/>resource_ids + aliases]
  CAT --> CLI[ckan_client.py]
  CLI --> API["dados.es.gov.br"]

  TM --> NUM[soma / média / % / tendência]
  A --> CH[charts.py]
  CH --> UI[Streamlit charts]
```

### Tools de domínio

| Tool | Fonte | Observação |
|------|-------|------------|
| `consultar_agravo` | Agravos de notificação | Série mensal estadual; `encontrado` / `valor_periodo` |
| `consultar_leitos` | Regulação de leitos | `solicitacoes` / `internacoes` / `tempo_fila`; `media_periodo` para horas |
| `consultar_estoque_sangue` | HEMOES | Status qualitativo na data mais recente |
| `consultar_contratos_covid` | Transparência COVID | Amostra de contratos / alterações / execução |
| `comparar_semestres_agravo` | Agravos | Totais S1/S2 entre anos; flag `sem_dados` |
| `listar_fontes_disponiveis` | Catálogo estático | Escopo do MVP |

### Tools matemáticas

O LLM **não** deve somar de cabeça. Usa:

- `calcular_estatisticas_serie`
- `comparar_periodos`
- `agregar_por_ano`
- `tendencia_linear_simples`

---

## 4. Contexto de conversa e status

```mermaid
sequenceDiagram
  participant U as Usuário
  participant ST as Streamlit
  participant ASK as ask()
  participant G as LangGraph
  participant T as Tools / CKAN

  U->>ST: pergunta (+ histórico na sessão)
  ST->>ASK: question, history, on_status
  ASK->>G: invoke(state)
  loop a cada etapa
    G-->>ST: emit_status("Consultando leitos…")
  end
  G->>T: tool calls
  T-->>G: JSON + consulted_at
  G-->>ASK: messages finais
  ASK-->>ST: AskResult(answer, charts)
  ST-->>U: Markdown + gráficos
```

- **Histórico:** a UI envia turnos anteriores para `ask()`, permitindo follow-ups elípticos herdarem indicador/ano.
- **Status:** `emit_status()` via `ContextVar` atualiza a UI (“Roteando…”, “Consultando agravo…”, “Sintetizando…”).
- **Gráficos:** `charts.py` varre ToolMessages e monta séries linha/barra quando há pontos suficientes.

---

## 5. Contratos de qualidade (regras do MVP)

1. **Nunca inventar número** — só valores retornados pelas tools.
2. **Sempre citar** `source_url` + `consulted_at` da tool.
3. **Granularidade v1:** mensal estadual (HEMOES = status por tipagem na data publicada).
4. **Fora de escopo:** município/bairro/semana epidemiológica “agora”, SIM/SINASC ao vivo, TabNet, judicialização, orientação clínica.
5. **2025/2026 não são “futuro” a priori** — consultar o portal antes de afirmar ausência.

---

## 6. Estrutura de pastas (relevante)

```text
app/
  streamlit_app.py          # UI
src/assistente_sesa/
  graph.py                  # LangGraph + ask() + status
  tools.py                  # tools domínio + math
  catalog.py                # resource_ids / aliases
  ckan_client.py            # HTTP CKAN
  charts.py                 # ChartSpec
  config.py                 # settings (modelo, projeto GCP, …)
```

---

## 7. Stack resumida

**Streamlit** → **`ask()`** → **LangGraph (5 nós)** → **Gemini 2.5 Flash**
(Google AI Studio API key **ou** Vertex AI + ADC) + **tools determinísticas** →
**CKAN ao vivo** → texto + gráficos na UI.

### Auth do LLM

| Ambiente | Como |
|----------|------|
| Streamlit Cloud | Secret `GOOGLE_API_KEY` → `vertexai=False` |
| Local (padrão atual) | ADC / `gcloud auth application-default login` → Vertex |
| Local com key | `GOOGLE_API_KEY` no `.env` ou `.streamlit/secrets.toml` |
