"""Grafo multiagente LangGraph + Gemini Flash (Vertex AI / ADC)."""

from __future__ import annotations

import json
import logging
import operator
from collections.abc import Callable
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import datetime
from typing import Annotated, Any, Literal, TypedDict
from zoneinfo import ZoneInfo

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from assistente_sesa.charts import ChartSpec, extract_charts_from_messages
from assistente_sesa.config import get_settings
from assistente_sesa.tools import ALL_TOOLS

logger = logging.getLogger(__name__)

TZ_BR = ZoneInfo("America/Sao_Paulo")

StatusCallback = Callable[[str], None]
_STATUS_CB: ContextVar[StatusCallback | None] = ContextVar("sesa_status_cb", default=None)

TOOL_STATUS_LABELS: dict[str, str] = {
    "listar_fontes_disponiveis": "Listando fontes disponíveis no portal…",
    "consultar_agravo": "Consultando série de agravo (CKAN)…",
    "consultar_leitos": "Consultando regulação de leitos (CKAN)…",
    "consultar_estoque_sangue": "Consultando estoque HEMOES…",
    "consultar_contratos_covid": "Consultando contratos COVID…",
    "comparar_semestres_agravo": "Comparando semestres do agravo…",
    "calcular_estatisticas_serie": "Calculando estatísticas da série…",
    "comparar_periodos": "Comparando períodos…",
    "agregar_por_ano": "Agregando totais por ano…",
    "tendencia_linear_simples": "Estimando tendência da série…",
}


def emit_status(message: str) -> None:
    """Atualiza o status na UI (se um callback estiver registrado)."""
    callback = _STATUS_CB.get()
    if callback is None:
        return
    try:
        callback(message)
    except Exception:  # noqa: BLE001 — status nunca deve derrubar a consulta
        logger.debug("status callback failed", exc_info=True)


def _tool_status(name: str) -> str:
    return TOOL_STATUS_LABELS.get(name, f"Chamando tool `{name}`…")


def _today_context() -> str:
    now = datetime.now(TZ_BR)
    return (
        f"Data/hora de referência (America/Sao_Paulo): {now.isoformat()} "
        f"({now.strftime('%d/%m/%Y')}). "
        "Anos como 2024, 2025 e 2026 NÃO são automaticamente 'futuro'. "
        "O portal SESA já publica séries nesses anos — sempre consulte as tools "
        "antes de dizer que não há dados."
    )


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]
    route: str
    sources: Annotated[list[dict[str, Any]], operator.add]


@dataclass(slots=True)
class AskResult:
    answer: str
    charts: list[ChartSpec]

    def to_dict(self) -> dict[str, Any]:
        return {
            "answer": self.answer,
            "charts": [c.to_dict() for c in self.charts],
        }


def _router_system() -> str:
    return f"""Você é o roteador de um assistente de dados abertos da SESA/ES.
{_today_context()}

Classifique a pergunta do usuário em UMA rota:

- catalog: pergunta o que existe / quais bases / o que consegue responder
- analytics: pergunta que exige número, série, comparação, tendência, estoque, leitos,
  contratos, semestre, ano (incluindo 2025 e 2026)
- refuse: SOMENTE fora do escopo de granularidade/tema
  (município/bairro/semana de dengue "agora", SIM/SINASC ao vivo, orientação clínica,
  judicialização numérica, fila de hospital específico, TabNet)

NUNCA use refuse só porque o ano parece futuro (ex.: 2025, 2026). Isso é analytics.

Follow-ups elípticos ("e em fevereiro?", "e no ano passado?", "e o HEMOES?")
herdam o tema da conversa anterior → quase sempre analytics (não catalog).

Responda APENAS com JSON: {{"route":"catalog"|"analytics"|"refuse","reason":"..."}}
"""


def _analyst_system() -> str:
    return f"""Você é o analista de dados abertos da SESA (Espírito Santo).
{_today_context()}

Regras obrigatórias:
1. NUNCA invente números. Só use valores retornados pelas tools.
2. NUNCA diga que 2025 ou 2026 são "dados futuros" sem consultar o portal.
   Se a tool retornar série vazia para um ano, aí sim informe que não há registro.
3. Para somas, médias, variações % e tendências, SEMPRE chame as tools matemáticas
   (calcular_estatisticas_serie, comparar_periodos, agregar_por_ano, tendencia_linear_simples)
   OU use comparar_semestres_agravo quando a pergunta for de semestre.
4. Consulte o portal ao vivo via tools de dados (consultar_agravo, consultar_leitos,
   consultar_estoque_sangue, consultar_contratos_covid, listar_fontes_disponiveis,
   comparar_semestres_agravo).
5. Comparativos de 1º/2º semestre entre anos → chame comparar_semestres_agravo
   (ex.: dengue, anos=[2024,2025,2026], semestre=1).
6. Perguntas de leitos com mês/ano (ex.: "solicitações em janeiro de 2026") →
   chame consultar_leitos(serie="solicitacoes", ano=2026, mes=1) e use o campo
   valor_periodo da resposta. A tool SUPORTA filtro por ano e mês.
7. Se a pergunta cruzar HEMOES com demanda hospitalar / leitos / pressão assistencial →
   chame consultar_estoque_sangue E consultar_leitos do mês mais recente disponível
   (sem inventar causalidade; descreva o que cada base mostra lado a lado).
8. Se a pergunta pedir município, bairro, semana epidemiológica atual, mortalidade/natalidade
   ao vivo, fila hospitalar específica ou parecer clínico/jurídico: diga que está fora do
   escopo v1 e indique a fonte alternativa (painel/Wiki) sem inventar o número.
9. Em toda resposta final inclua: valor(es), período, granularidade (ex.: mensal estadual),
   link da fonte e data/hora da consulta (consulted_at das tools).
10. Responda em português do Brasil, claro e direto.
11. Para tendência/série/gráfico, chame consultar_agravo/consultar_leitos com o ano
    (sem filtrar um único mês).
12. Se a pergunta for de um mês específico de agravo, faça também uma chamada só com o ano
    para a UI plotar o contexto anual.
13. Se a tool retornar encontrado=false ou sem_dados=true, diga que não há registro no
    filtro — NÃO invente zero como número de casos/solicitações.
14. Em tempo_fila (leitos), use media_periodo / valor_periodo; nunca some horas entre meses.
15. Follow-ups elípticos ("e em fevereiro?", "e em 2025?", "e as internações?")
    HERDAM indicador/série, agravo e ano implícitos do turno anterior.
    Ex.: se perguntaram tempo médio em fila em jan/2026 e depois "e em fevereiro?",
    chame consultar_leitos(serie="tempo_fila", ano=2026, mes=2) — NÃO mude para dengue
    nem invente outro ano. Só mude o tema se o usuário disser explicitamente.
"""


def _refusal_system() -> str:
    return f"""Você recusa com elegância perguntas fora do escopo do MVP.
{_today_context()}

Refuse apenas falta de granularidade/tema (município, bairro, clínica, etc.).
NÃO recuse pedidos de 2025/2026 ou "primeiro semestre" — isso deveria ter ido para analytics.
Cite alternativas (painéis IJSN/Mosquito, Wiki) quando couber. Sem números inventados. PT-BR.
"""


def _synth_system() -> str:
    return f"""Você é o sintetizador final. Recebe o rascunho do analista/catálogo/recusa
e produz a resposta final ao usuário.
{_today_context()}

Formato sugerido em Markdown:
- Resposta direta (1-3 frases com o número principal)
- Tabela curta se for comparativo (ano | total | variação %)
- Fonte (link) + consulted_at **exatamente como veio da tool** (não invente data)
- Limitações relevantes em 1 linha (ex.: semestre incompleto se n_meses < 6)

Não invente dados nem datas. Não diga que 2025/2026 são futuros se a tool trouxe números.
Se o rascunho não trouxe números/consulted_at de tool, não complete com chute.
Preserve o tema do follow-up (ex.: se a pergunta era sobre tempo em fila, a resposta
final também deve ser sobre tempo em fila).
"""


def _last_human(state: AgentState) -> HumanMessage:
    for msg in reversed(state["messages"]):
        if isinstance(msg, HumanMessage):
            return msg
    return HumanMessage(content="")


def _conversation_turns(state: AgentState) -> list[BaseMessage]:
    """Perguntas do usuário + respostas finais anteriores (sem router/tools)."""
    turns: list[BaseMessage] = []
    for msg in state["messages"]:
        if isinstance(msg, HumanMessage):
            turns.append(msg)
        elif (
            isinstance(msg, AIMessage)
            and msg.name == "assistant"
            and not getattr(msg, "tool_calls", None)
        ):
            turns.append(AIMessage(content=str(msg.content)))
    return turns


def _is_elliptical_followup(text: str) -> bool:
    """Detecta follow-ups curtos que dependem do turno anterior."""
    lowered = text.strip().lower().rstrip("?!.")
    if not lowered:
        return False
    prefixes = (
        "e em ",
        "e no ",
        "e na ",
        "e o ",
        "e a ",
        "e os ",
        "e as ",
        "e do ",
        "e da ",
        "e dos ",
        "e das ",
        "e quanto",
        "e qual",
        "e como",
        "e para",
        "mesmo para",
        "agora em ",
        "agora o ",
        "agora a ",
    )
    if any(lowered.startswith(p) for p in prefixes):
        return True
    months = (
        "janeiro",
        "fevereiro",
        "marco",
        "março",
        "abril",
        "maio",
        "junho",
        "julho",
        "agosto",
        "setembro",
        "outubro",
        "novembro",
        "dezembro",
    )
    # só o mês (ou "fevereiro/2026")
    compact = lowered.replace("/", " ").replace(" de ", " ")
    tokens = compact.split()
    if len(tokens) <= 3 and any(m in lowered for m in months):
        return True
    return len(lowered) <= 40 and lowered.startswith("e ")


def build_llm(*, temperature: float = 0.1) -> ChatGoogleGenerativeAI:
    """Gemini Flash via Google AI Studio (API key) ou Vertex AI (ADC)."""
    settings = get_settings()
    common: dict[str, Any] = {
        "model": settings.gemini_model,
        "temperature": temperature,
        "max_output_tokens": 4096,
    }
    if settings.uses_vertex_ai:
        return ChatGoogleGenerativeAI(
            **common,
            project=settings.gcp_project,
            location=settings.gcp_location,
            vertexai=True,
        )
    return ChatGoogleGenerativeAI(
        **common,
        google_api_key=settings.require_google_api_key(),
        vertexai=False,
    )


def _parse_route(text: str) -> str:
    text = text.strip()
    try:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            payload = json.loads(text[start : end + 1])
            route = str(payload.get("route", "analytics")).lower()
            if route in {"catalog", "analytics", "refuse"}:
                return route
    except json.JSONDecodeError:
        pass
    lowered = text.lower()
    if "refuse" in lowered or "recus" in lowered:
        return "refuse"
    if "catalog" in lowered or "catálogo" in lowered or "catalogo" in lowered:
        return "catalog"
    return "analytics"


def router_node(state: AgentState) -> dict[str, Any]:
    emit_status("Roteando a pergunta…")
    llm = build_llm(temperature=0)
    user_msg = _last_human(state)
    content = str(user_msg.content)
    turns = _conversation_turns(state)
    # Heurística: comparativo/semestre/ano → analytics (evita falso refuse por "futuro")
    lowered = content.lower()
    force_analytics_keys = (
        "semestre",
        "comparativ",
        "compar",
        "notifica",
        "dengue",
        "2024",
        "2025",
        "2026",
        "leito",
        "série",
        "serie",
        "tendência",
        "tendencia",
        "hemoes",
        "sangue",
        "tubercul",
        "fila",
        "tempo medio",
        "tempo médio",
    )
    refuse_keys = (
        "bairro",
        "cariacica",
        "esta semana",
        "nessa semana",
        "meu município",
        "meu municipio",
    )
    has_prior = len(turns) > 1
    if _is_elliptical_followup(content) and has_prior:
        route = "analytics"
        logger.info("route=%s (followup-heuristic)", route)
        emit_status("Rota: analista de dados")
        return {
            "route": route,
            "messages": [AIMessage(content=f"[router] {route}", name="router")],
        }
    if any(k in lowered for k in force_analytics_keys) and not any(
        k in lowered for k in refuse_keys
    ):
        route = "analytics"
        logger.info("route=%s (heuristic)", route)
        emit_status("Rota: analista de dados")
        return {
            "route": route,
            "messages": [AIMessage(content=f"[router] {route}", name="router")],
        }

    emit_status("Classificando intenção com o modelo…")
    result = llm.invoke([SystemMessage(content=_router_system()), *turns])
    route = _parse_route(str(result.content))
    logger.info("route=%s raw=%s", route, result.content)
    route_labels = {
        "analytics": "Rota: analista de dados",
        "catalog": "Rota: catálogo de fontes",
        "refuse": "Rota: fora de escopo",
    }
    emit_status(route_labels.get(route, f"Rota: {route}"))
    return {
        "route": route,
        "messages": [AIMessage(content=f"[router] {route}", name="router")],
    }


def refuse_node(state: AgentState) -> dict[str, Any]:
    emit_status("Preparando resposta de escopo…")
    llm = build_llm(temperature=0.2)
    turns = _conversation_turns(state)
    result = llm.invoke([SystemMessage(content=_refusal_system()), *turns])
    return {"messages": [AIMessage(content=str(result.content), name="refusal")]}


def catalog_node(state: AgentState) -> dict[str, Any]:
    """Catálogo: chama listar_fontes e responde."""
    emit_status("Agente de catálogo em execução…")
    llm = build_llm(temperature=0.1).bind_tools(ALL_TOOLS)
    turns = _conversation_turns(state) or [HumanMessage(content="O que você consegue consultar?")]
    emit_status("Modelo decidindo quais fontes listar…")
    first = llm.invoke(
        [
            SystemMessage(
                content=_analyst_system()
                + "\nPara perguntas de catálogo, chame listar_fontes_disponiveis."
            ),
            *turns,
        ]
    )
    messages: list[BaseMessage] = [first]
    if getattr(first, "tool_calls", None):
        for call in first.tool_calls:
            emit_status(_tool_status(str(call.get("name", ""))))
        tool_node = ToolNode(ALL_TOOLS)
        tool_result = tool_node.invoke({"messages": [first]})
        messages.extend(tool_result["messages"])
        emit_status("Interpretando o catálogo…")
        final = llm.invoke(
            [
                SystemMessage(content=_analyst_system()),
                *turns,
                *messages,
            ]
        )
        messages.append(final)
    return {"messages": messages}


def analytics_node(state: AgentState) -> dict[str, Any]:
    """Analista com loop de tools (dados + matemática)."""
    emit_status("Agente analista em execução…")
    llm = build_llm(temperature=0).bind_tools(ALL_TOOLS)
    tool_node = ToolNode(ALL_TOOLS)

    turns = _conversation_turns(state)
    working: list[BaseMessage] = [
        SystemMessage(content=_analyst_system()),
        *turns,
    ]
    emitted: list[BaseMessage] = []

    for step in range(8):
        emit_status(
            "Analista planejando a próxima ação…"
            if step == 0
            else "Analista revisando os dados obtidos…"
        )
        ai = llm.invoke(working)
        emitted.append(ai)
        working.append(ai)
        tool_calls = getattr(ai, "tool_calls", None) or []
        if not tool_calls:
            emit_status("Analista concluiu o rascunho…")
            break
        for call in tool_calls:
            emit_status(_tool_status(str(call.get("name", ""))))
        tool_out = tool_node.invoke({"messages": [ai]})
        emit_status("Processando retorno das tools…")
        for tm in tool_out["messages"]:
            emitted.append(tm)
            working.append(tm)
    return {"messages": emitted}


def synthesizer_node(state: AgentState) -> dict[str, Any]:
    emit_status("Sintetizando a resposta final…")
    llm = build_llm(temperature=0.2)
    draft = ""
    for msg in reversed(state["messages"]):
        if not isinstance(msg, AIMessage):
            continue
        # Ignora router e respostas finais de turnos anteriores (name=assistant).
        if msg.name in {"router", "assistant"}:
            continue
        if getattr(msg, "tool_calls", None):
            continue
        draft = str(msg.content)
        break
    turns = _conversation_turns(state)
    transcript = "\n".join(
        f"{'Usuário' if isinstance(m, HumanMessage) else 'Assistente'}: {m.content}" for m in turns
    )
    result = llm.invoke(
        [
            SystemMessage(content=_synth_system()),
            HumanMessage(
                content=(f"Conversa:\n{transcript}\n\nRascunho interno desta rodada:\n{draft}")
            ),
        ]
    )
    emit_status("Quase pronto…")
    return {"messages": [AIMessage(content=str(result.content), name="assistant")]}


def route_after_router(state: AgentState) -> Literal["catalog", "analytics", "refuse"]:
    route = state.get("route") or "analytics"
    if route not in {"catalog", "analytics", "refuse"}:
        return "analytics"
    return route  # type: ignore[return-value]


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("router", router_node)
    graph.add_node("catalog", catalog_node)
    graph.add_node("analytics", analytics_node)
    graph.add_node("refuse", refuse_node)
    graph.add_node("synthesizer", synthesizer_node)

    graph.add_edge(START, "router")
    graph.add_conditional_edges(
        "router",
        route_after_router,
        {
            "catalog": "catalog",
            "analytics": "analytics",
            "refuse": "refuse",
        },
    )
    graph.add_edge("catalog", "synthesizer")
    graph.add_edge("analytics", "synthesizer")
    graph.add_edge("refuse", "synthesizer")
    graph.add_edge("synthesizer", END)
    return graph.compile()


_GRAPH = None


def get_graph():
    global _GRAPH
    if _GRAPH is None:
        _GRAPH = build_graph()
    return _GRAPH


def reset_graph() -> None:
    """Invalida o grafo compilado (útil após reload em dev)."""
    global _GRAPH
    _GRAPH = None


def ask(
    question: str,
    *,
    history: list[dict[str, Any]] | None = None,
    max_history_turns: int = 6,
    on_status: StatusCallback | None = None,
) -> AskResult:
    """API síncrona para o Streamlit — texto + gráficos quando houver série.

    Args:
        question: pergunta atual do usuário.
        history: turnos anteriores [{"role":"user"|"assistant","content":"..."}].
            Não inclua a pergunta atual (já vai em `question`).
        max_history_turns: máximo de mensagens anteriores (user+assistant).
        on_status: callback opcional para progresso em tempo real na UI.
    """
    reset_graph()
    graph = get_graph()

    messages: list[BaseMessage] = []
    prior = list(history or [])
    if max_history_turns > 0:
        prior = prior[-max_history_turns:]
    for turn in prior:
        role = str(turn.get("role", "")).lower()
        content = str(turn.get("content") or "").strip()
        if not content:
            continue
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content, name="assistant"))
    messages.append(HumanMessage(content=question))

    token = _STATUS_CB.set(on_status)
    try:
        emit_status("Iniciando o grafo multiagente…")
        result = graph.invoke(
            {
                "messages": messages,
                "route": "",
                "sources": [],
            }
        )
        emit_status("Preparando visualizações…")
        charts = extract_charts_from_messages(result["messages"])
    finally:
        _STATUS_CB.reset(token)

    answer = "Não foi possível gerar resposta."
    for msg in reversed(result["messages"]):
        if isinstance(msg, AIMessage) and msg.name == "assistant":
            answer = str(msg.content)
            break
    else:
        for msg in reversed(result["messages"]):
            if isinstance(msg, AIMessage) and not getattr(msg, "tool_calls", None):
                answer = str(msg.content)
                break

    return AskResult(answer=answer, charts=charts)
