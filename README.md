# Assistente de Dados Abertos — SESA/ES (MVP)

Chat que consulta **ao vivo** o [Portal Dados Abertos do ES](https://dados.es.gov.br/) (organização SESA), calcula indicadores com tools determinísticas e responde com fonte + data da consulta. **Não indexa** as bases.

## Arquitetura

```text
Pergunta
   │
   ▼
┌──────────┐
│  Router  │  Gemini Flash — catalog | analytics | refuse
└────┬─────┘
     ├─ catalog  → lista fontes (tool)
     ├─ analytics → tools CKAN + math tools (loop)
     └─ refuse   → fora de escopo (sem inventar número)
           │
           ▼
     Synthesizer → resposta final em Markdown
```

### Quando as tools matemáticas entram

O analista **não** deve somar/variar % “de cabeça”. Ele chama:

| Tool | Uso típico | Exemplo de pergunta |
|------|------------|---------------------|
| `calcular_estatisticas_serie` | soma/média/min/max | “Qual o total de dengue em 2024?” |
| `comparar_periodos` | Δ e variação % | “Solicitações jan/2026 vs jan/2023?” |
| `agregar_por_ano` | mensal → anual | “Compare o total anual de tuberculose” |
| `tendencia_linear_simples` | alta/queda | “A série de 2024 está subindo?” |

### Escopo v1 (consultável)

- Agravos — série **mensal estadual**
- Regulação de leitos
- Estoque HEMOES (status)
- Contratos COVID (transparência)

### Fora da v1

Município/bairro/semana “de agora”, SIM/SINASC ao vivo, TabNet, judicialização numérica, orientação clínica.

## Pré-requisitos

1. Python 3.11+
2. `gcloud` autenticado no projeto com Vertex AI:

```bash
gcloud auth application-default login
gcloud config set project codeiard
# se necessário: gcloud services enable aiplatform.googleapis.com
```

## Autenticação do Gemini

### Local (Vertex + ADC) — como você já usa

```bash
gcloud auth application-default login
gcloud config set project codeiard
```

Sem `GOOGLE_API_KEY` no `.env`, o app usa **Vertex AI**.

### Streamlit Cloud / API key (recomendado no deploy)

1. Crie uma chave em [Google AI Studio](https://aistudio.google.com/apikey)
2. No Cloud: **Manage app → Settings → Secrets**:

```toml
GOOGLE_API_KEY = "sua-chave"
GEMINI_MODEL = "gemini-2.5-flash"
```

3. Localmente (opcional): copie `.streamlit/secrets.toml.example` → `.streamlit/secrets.toml`
   ou defina `GOOGLE_API_KEY` no `.env`.

Com `GOOGLE_API_KEY` definida, o app usa **`vertexai=False`** (Google AI Studio).

## Deploy no Streamlit Community Cloud

1. Suba o código para o GitHub
2. Em [share.streamlit.io](https://share.streamlit.io) → **New app**
   - Main file: `app/streamlit_app.py`
   - Python 3.11+
3. Configure o Secret `GOOGLE_API_KEY` (acima)
4. Deploy — CKAN público (`dados.es.gov.br`) não precisa de secret


```bash
cd /home/holden/projetos-cet/buscador-dados-sesa
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Rodar

```bash
source .venv/bin/activate
PYTHONPATH=src streamlit run app/streamlit_app.py
```

Smoke test sem UI:

```bash
PYTHONPATH=src python -c "from assistente_sesa.tools import consultar_agravo; print(consultar_agravo.invoke({'agravo':'dengue','ano':2024,'mes':3}))"
PYTHONPATH=src python -c "from assistente_sesa.graph import ask; print(ask('Quais bases você consulta?'))"
```

## Stack

- **UI:** Streamlit
- **Orquestração:** LangGraph (multiagente: router → catalog|analytics|refuse → synthesizer)
- **LLM:** Gemini Flash via `langchain-google-genai`
  - **Cloud / simples:** `GOOGLE_API_KEY` (Google AI Studio, `vertexai=False`)
  - **Local Vert:** Vertex AI + ADC (`gcloud auth application-default login`)
- **Dados:** CKAN Datastore API (`dados.es.gov.br`) — ao vivo, sem índice local
- **Gráficos:** quando a tool devolve série (≥2 pontos), a UI plota linha/barra automaticamente
  (dengue/agravos, leitos, HEMOES, comparação de períodos)
