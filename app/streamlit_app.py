"""
Assistente SESA — interface Streamlit.

Executar:
  source .venv/bin/activate
  PYTHONPATH=src streamlit run app/streamlit_app.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

# Garante import do pacote sem instalar editável.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import streamlit as st

from assistente_sesa.charts import ChartSpec
from assistente_sesa.config import clear_settings_cache, get_settings
from assistente_sesa.graph import ask

st.set_page_config(
    page_title="SESA Dados · Assistente",
    page_icon="◈",
    layout="centered",
    initial_sidebar_state="collapsed",
)


def _hydrate_streamlit_secrets() -> None:
    """Copia Streamlit Secrets → os.environ (Cloud e .streamlit/secrets.toml local)."""
    try:
        secrets = st.secrets
    except Exception:  # noqa: BLE001 — sem secrets.toml / ainda não carregado
        return

    keys = (
        "GOOGLE_API_KEY",
        "GCP_PROJECT",
        "GCP_LOCATION",
        "GEMINI_MODEL",
        "USE_VERTEX_AI",
        "CKAN_BASE_URL",
    )
    changed = False
    for key in keys:
        if key not in secrets:
            continue
        value = secrets.get(key)
        if value is None or str(value).strip() == "":
            continue
        if not os.environ.get(key):
            os.environ[key] = str(value).strip()
            changed = True
    if changed:
        clear_settings_cache()


_hydrate_streamlit_secrets()


# ---------------------------------------------------------------------------
# Visual — gov-tech moderno: slate frio + teal institucional (sem cream/purple)
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&family=Syne:wght@600;700;800&display=swap');

:root {
  --ink: #0b1220;
  --muted: #5b6b7c;
  --soft: #8a97a8;
  --canvas: #f4f7fb;
  --surface: #ffffff;
  --line: rgba(15, 23, 42, 0.08);
  --line-strong: rgba(15, 23, 42, 0.14);
  --accent: #0f766e;
  --accent-deep: #115e59;
  --accent-soft: rgba(15, 118, 110, 0.10);
  --live: #0d9488;
  --warn: #b45309;
  --shadow: 0 1px 0 rgba(15,23,42,0.04), 0 12px 40px rgba(15, 23, 42, 0.06);
  --radius: 18px;
  --font-display: "Syne", sans-serif;
  --font-body: "Manrope", sans-serif;
}

html, body, [data-testid="stAppViewContainer"] {
  background:
    radial-gradient(900px 480px at 12% -8%, rgba(13,148,136,0.14), transparent 55%),
    radial-gradient(700px 420px at 92% 0%, rgba(14,165,233,0.08), transparent 50%),
    linear-gradient(180deg, #eef3f8 0%, var(--canvas) 38%, #e8eef5 100%);
  color: var(--ink);
  font-family: var(--font-body);
}

[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"] { right: 0.75rem; }

.block-container {
  padding-top: 1rem !important;
  padding-bottom: 5.5rem !important;
  max-width: 760px !important;
}

/* —— Top bar —— */
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.55rem 0.15rem 0.9rem;
  margin-bottom: 0.35rem;
  border-bottom: 1px solid var(--line);
  animation: fade-in 500ms ease both;
}
.topbar-brand {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  min-width: 0;
}
.mark {
  width: 2.1rem;
  height: 2.1rem;
  border-radius: 0.7rem;
  background: linear-gradient(145deg, #0f766e 0%, #0e7490 100%);
  color: #ecfeff;
  display: grid;
  place-items: center;
  font-family: var(--font-display);
  font-weight: 800;
  font-size: 0.95rem;
  letter-spacing: -0.04em;
  box-shadow: 0 8px 20px rgba(15, 118, 110, 0.28);
  flex-shrink: 0;
}
.brand-text {
  display: grid;
  gap: 0.05rem;
  min-width: 0;
}
.brand-name {
  font-family: var(--font-display);
  font-weight: 700;
  font-size: 1.05rem;
  letter-spacing: -0.03em;
  line-height: 1.1;
  color: var(--ink);
}
.brand-name span { color: var(--accent); }
.brand-meta {
  font-size: 0.72rem;
  font-weight: 500;
  color: var(--soft);
  letter-spacing: 0.02em;
}
.live-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.35rem 0.7rem;
  border-radius: 999px;
  border: 1px solid var(--line);
  background: rgba(255,255,255,0.72);
  backdrop-filter: blur(8px);
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--muted);
  white-space: nowrap;
}
.live-dot {
  width: 0.45rem;
  height: 0.45rem;
  border-radius: 50%;
  background: var(--live);
  box-shadow: 0 0 0 0 rgba(13, 148, 136, 0.55);
  animation: pulse 1.8s ease-out infinite;
}

/* —— Hero (empty state) —— */
.hero {
  text-align: center;
  padding: 2.4rem 0.5rem 1.6rem;
  animation: rise 650ms cubic-bezier(.2,.8,.2,1) both;
}
.hero-brand {
  font-family: var(--font-display);
  font-weight: 800;
  font-size: clamp(2.35rem, 6vw, 3.35rem);
  letter-spacing: -0.045em;
  line-height: 0.98;
  color: var(--ink);
  margin: 0 0 0.85rem;
}
.hero-brand span {
  background: linear-gradient(120deg, var(--accent) 0%, #0284c7 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
.hero-sub {
  margin: 0 auto;
  max-width: 28rem;
  color: var(--muted);
  font-size: 1.05rem;
  line-height: 1.5;
  font-weight: 500;
}
.hero-rail {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.45rem;
  margin-top: 1.15rem;
}
.chip {
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--accent-deep);
  background: var(--accent-soft);
  border: 1px solid rgba(15, 118, 110, 0.16);
  border-radius: 999px;
  padding: 0.32rem 0.7rem;
}

.section-label {
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--soft);
  margin: 0.4rem 0 0.75rem;
  text-align: center;
}

/* —— Prompt starters (grid estável, linha a linha) —— */
section.main [data-testid="stHorizontalBlock"] {
  align-items: stretch !important;
  gap: 0.65rem !important;
  margin-bottom: 0.65rem !important;
}
section.main [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
  display: flex !important;
  flex-direction: column !important;
}
section.main [data-testid="stHorizontalBlock"] .stButton {
  flex: 1 1 auto !important;
  width: 100% !important;
  height: 100% !important;
}
section.main [data-testid="stHorizontalBlock"] .stButton > button {
  border-radius: 14px !important;
  border: 1px solid var(--line) !important;
  background: var(--surface) !important;
  color: var(--ink) !important;
  font-family: var(--font-body) !important;
  font-weight: 600 !important;
  font-size: 0.88rem !important;
  line-height: 1.35 !important;
  padding: 0.9rem 1rem !important;
  text-align: left !important;
  justify-content: flex-start !important;
  align-items: flex-start !important;
  box-shadow: var(--shadow) !important;
  transition: transform 160ms ease, border-color 160ms ease, box-shadow 160ms ease !important;
  white-space: normal !important;
  height: 100% !important;
  min-height: 4.75rem !important;
  width: 100% !important;
}
section.main [data-testid="stHorizontalBlock"] .stButton > button:hover {
  transform: translateY(-2px);
  border-color: rgba(15, 118, 110, 0.45) !important;
  box-shadow: 0 14px 36px rgba(15, 118, 110, 0.12) !important;
}
section.main [data-testid="stHorizontalBlock"] .stButton > button:focus {
  box-shadow: 0 0 0 3px var(--accent-soft) !important;
}

/* botões genéricos (sidebar etc.) */
.stButton > button {
  border-radius: 14px !important;
  font-family: var(--font-body) !important;
  font-weight: 600 !important;
}

/* —— Chat: layout nativo do Streamlit (sem “bolha” custom que quebra padding) —— */
[data-testid="stChatMessage"] {
  background: transparent !important;
  padding-left: 0 !important;
  padding-right: 0 !important;
}
[data-testid="stChatMessageContent"] {
  margin: 0 !important; /* Streamlit usa margin:auto e desalinha o avatar */
  min-width: 0 !important;
  color: var(--ink) !important;
}
[data-testid="stChatMessageContent"] p,
[data-testid="stChatMessageContent"] li {
  font-size: 0.98rem;
  line-height: 1.55;
  color: var(--ink);
}
[data-testid="stChatMessageContent"] a {
  color: var(--accent-deep);
  font-weight: 600;
  text-decoration: none;
  border-bottom: 1px solid rgba(15, 118, 110, 0.35);
}
[data-testid="stChatMessageContent"] a:hover {
  border-bottom-color: var(--accent);
}

.chart-title {
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: var(--muted);
  margin: 0.85rem 0 0.15rem;
}

/* —— Input: uma barra só (textarea + enviar na mesma linha) —— */
[data-testid="stBottomBlockContainer"] {
  background: transparent !important;
  border-top: none !important;
  padding-top: 0.25rem !important;
  padding-bottom: 0.75rem !important;
}
[data-testid="stChatInput"] {
  background: transparent !important;
  padding: 0 !important;
  max-width: 760px !important;
  margin: 0 auto !important;
}
/* casca externa do widget (Streamlit 1.61 usa column; forçamos row) */
[data-testid="stChatInput"] > div {
  display: flex !important;
  flex-direction: row !important;
  flex-wrap: nowrap !important;
  align-items: flex-end !important;
  justify-content: space-between !important;
  gap: 0.5rem !important;
  width: 100% !important;
  max-width: 100% !important;
  background: rgba(255, 255, 255, 0.97) !important;
  border: 1px solid var(--line-strong) !important;
  border-radius: 18px !important;
  box-shadow: 0 10px 28px rgba(15, 23, 42, 0.08) !important;
  padding: 0.45rem 0.5rem 0.45rem 1rem !important;
  min-height: 0 !important;
}
/* área do texto cresce; botões ficam à direita */
[data-testid="stChatInput"] > div > div:first-child {
  flex: 1 1 auto !important;
  min-width: 0 !important;
  order: 0 !important;
  display: flex !important;
  flex-direction: column !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
}
[data-testid="stChatInput"] > div > div:last-child {
  flex: 0 0 auto !important;
  order: 1 !important;
  display: flex !important;
  flex-direction: row !important;
  align-items: center !important;
  gap: 0.35rem !important;
  padding: 0 !important;
  margin: 0 !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}
[data-testid="stChatInputTextArea"],
[data-testid="stChatInput"] textarea {
  width: 100% !important;
  border: none !important;
  outline: none !important;
  box-shadow: none !important;
  background: transparent !important;
  border-radius: 0 !important;
  font-family: var(--font-body) !important;
  font-size: 1rem !important;
  line-height: 1.45 !important;
  padding: 0.4rem 0 !important;
  color: var(--ink) !important;
  caret-color: var(--accent) !important;
}
[data-testid="stChatInput"] textarea:focus {
  border: none !important;
  box-shadow: none !important;
  outline: none !important;
}
[data-testid="stChatInputInstructions"] {
  display: none !important; /* some/enter hint polui a barra */
}
[data-testid="stChatInputSubmitButton"] button {
  width: 2.5rem !important;
  height: 2.5rem !important;
  min-width: 2.5rem !important;
  min-height: 2.5rem !important;
  border-radius: 12px !important;
  border: none !important;
  background: var(--accent) !important;
  color: #ecfeff !important;
  box-shadow: none !important;
  transform: none !important;
}
[data-testid="stChatInputSubmitButton"] button:hover {
  background: var(--accent-deep) !important;
  transform: none !important;
}

/* —— Sidebar —— */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0b1220 0%, #102033 55%, #0f2740 100%);
  border-right: 1px solid rgba(255,255,255,0.06);
}
[data-testid="stSidebar"] * { color: #e8eef6 !important; }
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] .stMarkdown li {
  color: #9fb0c3 !important;
  font-size: 0.9rem !important;
  line-height: 1.45 !important;
}
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
  font-family: var(--font-display) !important;
  letter-spacing: -0.02em;
}
[data-testid="stSidebar"] .stButton > button {
  background: rgba(255,255,255,0.06) !important;
  border: 1px solid rgba(255,255,255,0.12) !important;
  color: #f8fafc !important;
  text-align: center !important;
  box-shadow: none !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
  border-color: rgba(45, 212, 191, 0.45) !important;
  background: rgba(15, 118, 110, 0.25) !important;
}

.footnote {
  margin-top: 1.75rem;
  padding-top: 0.9rem;
  border-top: 1px solid var(--line);
  color: var(--soft);
  font-size: 0.8rem;
  line-height: 1.45;
  text-align: center;
}

.status-row {
  display: flex !important;
  flex-direction: row !important;
  align-items: center !important;
  gap: 0.55rem !important;
  color: var(--muted);
  font-size: 0.88rem;
  font-weight: 600;
  margin: 0 !important;
  line-height: 1.3;
}
.status-row .spinner {
  width: 0.85rem;
  height: 0.85rem;
  border: 2px solid rgba(15, 118, 110, 0.2);
  border-top-color: var(--accent);
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  flex-shrink: 0;
}

@keyframes rise {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}
@keyframes pulse {
  0% { box-shadow: 0 0 0 0 rgba(13, 148, 136, 0.55); }
  70% { box-shadow: 0 0 0 8px rgba(13, 148, 136, 0); }
  100% { box-shadow: 0 0 0 0 rgba(13, 148, 136, 0); }
}
@keyframes spin {
  to { transform: rotate(360deg); }
}

#MainMenu, footer { visibility: hidden; }

@media (max-width: 640px) {
  .hero { padding-top: 1.4rem; }
  .hero-brand { font-size: 2.15rem; }
  .live-pill span.hide-sm { display: none; }
}
</style>
""",
    unsafe_allow_html=True,
)

# (rótulo curto na UI, pergunta completa enviada ao assistente)
PROMPT_STARTERS: list[tuple[str, str]] = [
    ("Dengue · 1º semestre 2024–2026", "Comparativo de dengue no 1º semestre de 2024, 2025 e 2026"),
    ("Dengue · série mensal 2024", "Mostre a série mensal de dengue em 2024 no ES"),
    ("Leitos · jan/2023 → jan/2026", "As solicitações de leitos cresceram de jan/2023 para jan/2026?"),
    ("HEMOES · estoque atual", "Como está o estoque de sangue (HEMOES) na última data publicada?"),
    ("Tuberculose · tendência 2024", "A série de tuberculose em 2024 teve tendência de alta ou queda?"),
    ("Leitos · tempo em fila jan/2026", "Qual era o tempo médio em fila de leitos em janeiro de 2026?"),
]


def _render_chart(chart: ChartSpec | dict[str, Any], key: str) -> None:
    del key  # Streamlit charts não exigem key estável aqui
    spec = chart if isinstance(chart, ChartSpec) else ChartSpec.from_dict(chart)
    if not spec.points:
        return
    df = pd.DataFrame(spec.points)
    if "x" not in df.columns or "y" not in df.columns:
        return
    st.markdown(
        f'<p class="chart-title">{spec.title}</p>',
        unsafe_allow_html=True,
    )
    plot_df = df.set_index("x")[["y"]].rename(columns={"y": spec.y_label})
    if spec.kind == "bar":
        st.bar_chart(plot_df, color="#0f766e", height=260)
    else:
        st.line_chart(plot_df, color="#0f766e", height=260)


def _render_message(message: dict[str, Any], idx: int) -> None:
    role = message["role"]
    avatar = "assistant" if role == "assistant" else "user"
    with st.chat_message(role, avatar=avatar):
        st.markdown(message["content"])
        for c_i, chart in enumerate(message.get("charts") or []):
            _render_chart(chart, key=f"hist_{idx}_{c_i}")


def _topbar(*, compact: bool) -> None:
    meta = "Portal Dados Abertos ES · ao vivo" if not compact else "Consulta ao vivo"
    st.markdown(
        f"""
<div class="topbar">
  <div class="topbar-brand">
    <div class="mark">S</div>
    <div class="brand-text">
      <div class="brand-name">SESA <span>Dados</span></div>
      <div class="brand-meta">{meta}</div>
    </div>
  </div>
  <div class="live-pill"><span class="live-dot"></span><span class="hide-sm">CKAN ·</span> SESA/ES</div>
</div>
""",
        unsafe_allow_html=True,
    )


with st.sidebar:
    st.markdown("## Sobre")
    st.markdown(
        """
Consulta **ao vivo** o
[Portal Dados Abertos ES](https://dados.es.gov.br/organization/sesa-secretaria-de-estado-da-saude)
(organização SESA). **Não copia** as bases.

**Responde**
- Agravos (mensal estadual)
- Regulação de leitos
- Estoque HEMOES
- Contratos COVID

**Ainda não**
- Município / bairro / semana
- SIM / SINASC ao vivo
- Orientação clínica
"""
    )
    st.markdown("---")
    _settings = get_settings()
    _llm_mode = (
        "Google AI Studio (API key)"
        if not _settings.uses_vertex_ai
        else "Vertex AI (ADC)"
    )
    st.caption(f"Gemini · {_settings.gemini_model}")
    st.caption(_llm_mode)
    st.caption("LangGraph multiagente")
    if st.button("Nova conversa", use_container_width=True, type="primary"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

has_chat = bool(st.session_state.messages)
_topbar(compact=has_chat)

if not has_chat:
    st.markdown(
        """
<div class="hero">
  <div class="hero-brand">SESA <span>Dados</span></div>
  <p class="hero-sub">
    Pergunte em português. Consultamos o portal oficial na hora,
    calculamos com ferramentas e citamos a fonte — sem inventar número.
  </p>
  <div class="hero-rail">
    <span class="chip">Ao vivo</span>
    <span class="chip">Com fonte</span>
    <span class="chip">Gráficos</span>
  </div>
</div>
<div class="section-label">Comece por uma pergunta</div>
""",
        unsafe_allow_html=True,
    )
    # Linha a linha (evita desalinhamento das colunas empilhadas do Streamlit)
    for row_start in range(0, len(PROMPT_STARTERS), 2):
        pair = PROMPT_STARTERS[row_start : row_start + 2]
        cols = st.columns(2, gap="small")
        for col_i, (label, query) in enumerate(pair):
            with cols[col_i]:
                if st.button(
                    label,
                    key=f"ex_{row_start + col_i}",
                    use_container_width=True,
                ):
                    st.session_state.pending = query

for idx, message in enumerate(st.session_state.messages):
    _render_message(message, idx)

prompt = st.chat_input("Pergunte sobre agravos, leitos, HEMOES ou contratos…")
if "pending" in st.session_state and st.session_state.pending:
    prompt = st.session_state.pending
    st.session_state.pending = None

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt, "charts": []})
    with st.chat_message("user", avatar="user"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="assistant"):
        status = st.empty()

        def _show_status(message: str) -> None:
            # Escape mínimo para não quebrar HTML do status
            safe = (
                message.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )
            status.markdown(
                f'<div class="status-row"><span class="spinner"></span>{safe}</div>',
                unsafe_allow_html=True,
            )

        _show_status("Iniciando…")
        charts: list[Any] = []
        try:
            history = [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages[:-1]
            ]
            result = ask(prompt, history=history, on_status=_show_status)
            answer = result.answer
            charts = [c.to_dict() for c in result.charts]
        except Exception as exc:  # noqa: BLE001 — UX: mostra falha amigável
            answer = (
                "Não consegui concluir a consulta agora. "
                f"Detalhe técnico: `{exc}`.\n\n"
                "Verifique a autenticação do Gemini:\n"
                "- **Streamlit Cloud / API key:** `GOOGLE_API_KEY` em Secrets\n"
                "- **Local Vertex:** `gcloud auth application-default login` "
                "e projeto `codeiard`"
            )
        status.empty()
        st.markdown(answer)
        for c_i, chart in enumerate(charts):
            _render_chart(chart, key=f"live_{c_i}")

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "charts": charts}
    )
    st.rerun()

if has_chat:
    st.markdown(
        """
<div class="footnote">
  Não substitui UBS, SAMU nem parecer da vigilância.
  Números só com consulta bem-sucedida na fonte oficial · mês corrente pode estar incompleto.
</div>
""",
        unsafe_allow_html=True,
    )
