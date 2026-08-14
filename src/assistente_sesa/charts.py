"""Extração de gráficos a partir dos payloads das tools CKAN."""

from __future__ import annotations

import json
import unicodedata
from dataclasses import asdict, dataclass
from typing import Any, Literal

ChartKind = Literal["line", "bar"]


@dataclass(slots=True)
class ChartSpec:
    kind: ChartKind
    title: str
    x_label: str
    y_label: str
    points: list[dict[str, Any]]  # {"x": str|int, "y": float}

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ChartSpec:
        return cls(
            kind=data["kind"],
            title=data["title"],
            x_label=data["x_label"],
            y_label=data["y_label"],
            points=list(data.get("points") or []),
        )


def _period_label(ano: Any, mes: Any) -> str:
    try:
        return f"{int(ano):04d}-{int(mes):02d}"
    except (TypeError, ValueError):
        return f"{ano}-{mes}"


def charts_from_tool_payload(payload: dict[str, Any]) -> list[ChartSpec]:
    """Converte JSON de uma tool em 0..N ChartSpec plotáveis."""
    if not payload.get("ok"):
        return []

    charts: list[ChartSpec] = []

    # Agravo: serie mensal
    serie = payload.get("serie")
    if isinstance(serie, list) and len(serie) >= 2:
        points = [
            {
                "x": _period_label(row.get("ano"), row.get("mes")),
                "y": float(row.get("notificacoes") or 0),
            }
            for row in serie
            if row.get("ano") is not None and row.get("mes") is not None
        ]
        if len(points) >= 2:
            agravo = payload.get("agravo") or "Agravo"
            charts.append(
                ChartSpec(
                    kind="line",
                    title=f"{agravo} — notificações mensais (ES)",
                    x_label="Período",
                    y_label="Notificações",
                    points=points,
                )
            )

    # Leitos: serie_temporal
    serie_t = payload.get("serie_temporal")
    if isinstance(serie_t, list) and len(serie_t) >= 2:
        points = [
            {
                "x": _period_label(row.get("ano"), row.get("mes")),
                "y": float(row.get("valor") or 0),
            }
            for row in serie_t
            if row.get("ano") is not None and row.get("mes") is not None
        ]
        if len(points) >= 2:
            nome = payload.get("serie") or "Leitos"
            unidade = payload.get("unidade") or "valor"
            charts.append(
                ChartSpec(
                    kind="line",
                    title=f"{nome} — série mensal (ES)",
                    x_label="Período",
                    y_label="Horas" if unidade == "horas" else "Quantidade",
                    points=points,
                )
            )

    # Agregação anual
    por_ano = payload.get("por_ano")
    if isinstance(por_ano, list) and len(por_ano) >= 2:
        points = [
            {"x": str(row.get("ano")), "y": float(row.get("total") or 0)}
            for row in por_ano
            if row.get("ano") is not None
        ]
        if len(points) >= 2:
            charts.append(
                ChartSpec(
                    kind="bar",
                    title="Total por ano",
                    x_label="Ano",
                    y_label="Total",
                    points=points,
                )
            )

    # HEMOES: status por tipagem (categórico)
    status = payload.get("status_por_tipagem")
    if isinstance(status, dict) and status:
        points = []
        for tipagem, st in status.items():
            label = str(st).strip()
            folded_ascii = "".join(
                c
                for c in unicodedata.normalize("NFKD", label.lower())
                if not unicodedata.combining(c)
            )
            if folded_ascii.startswith("crit"):
                score = 3.0
            elif folded_ascii.startswith("alerta"):
                score = 2.0
            elif folded_ascii.startswith("estav") or folded_ascii.startswith("estab"):
                score = 1.0
            else:
                score = 0.0
            points.append({"x": str(tipagem), "y": score, "status": label})
        if points:
            data_ref = (
                payload.get("data_referencia_iso")
                or payload.get("data_referencia")
                or "última data"
            )
            charts.append(
                ChartSpec(
                    kind="bar",
                    title=f"HEMOES — status por tipagem ({data_ref})",
                    x_label="Tipagem",
                    y_label="Severidade (3=Crítico, 2=Alerta, 1=Estável)",
                    points=points,
                )
            )

    # Comparação de dois períodos
    if (
        "valor_atual" in payload
        and "valor_anterior" in payload
        and payload.get("diferenca") is not None
    ):
        charts.append(
            ChartSpec(
                kind="bar",
                title="Comparação entre períodos",
                x_label="Período",
                y_label="Valor",
                points=[
                    {"x": "Anterior", "y": float(payload["valor_anterior"])},
                    {"x": "Atual", "y": float(payload["valor_atual"])},
                ],
            )
        )

    return charts


def extract_charts_from_messages(messages: list[Any]) -> list[ChartSpec]:
    """Varre ToolMessages do LangGraph e monta gráficos."""
    from langchain_core.messages import ToolMessage

    charts: list[ChartSpec] = []
    seen_titles: set[str] = set()
    for msg in messages:
        if not isinstance(msg, ToolMessage):
            continue
        raw = msg.content
        if not isinstance(raw, str):
            continue
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if not isinstance(payload, dict):
            continue
        for chart in charts_from_tool_payload(payload):
            if chart.title in seen_titles:
                continue
            if len(chart.points) < 1:
                continue
            # linha exige >=2 pontos; barra de comparação pode ter 2
            if chart.kind == "line" and len(chart.points) < 2:
                continue
            seen_titles.add(chart.title)
            charts.append(chart)
    return charts
