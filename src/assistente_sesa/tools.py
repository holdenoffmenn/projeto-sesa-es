"""Tools de domínio + ferramentas matemáticas determinísticas."""

from __future__ import annotations

import json
import re
import unicodedata
from collections import defaultdict
from datetime import UTC, datetime
from statistics import mean, median
from typing import Any

from langchain_core.tools import tool

from assistente_sesa.catalog import (
    AGRAVO_RESOURCES,
    COVID_CONTRACT_RESOURCES,
    HEMOES_RESOURCE,
    LEITOS_RESOURCES,
    catalog_summary,
    resolve_agravo_key,
)
from assistente_sesa.ckan_client import CkanError, fetch_all_records


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, default=str)


def _fold(text: str) -> str:
    """Lowercase sem acentos."""
    normalized = unicodedata.normalize("NFKD", text.strip().lower())
    return "".join(c for c in normalized if not unicodedata.combining(c))


def _coerce_float_list(valores: Any) -> list[float]:
    """Aceita [1,2], '[1,2]' ou '1,2,3'."""
    if valores is None:
        return []
    if isinstance(valores, str):
        text = valores.strip()
        if not text:
            return []
        try:
            parsed = json.loads(text)
            return _coerce_float_list(parsed)
        except json.JSONDecodeError:
            parts = re.split(r"[,;\s]+", text)
            out: list[float] = []
            for part in parts:
                if not part:
                    continue
                num = _as_float(part)
                if num is not None:
                    out.append(num)
            return out
    if isinstance(valores, (list, tuple)):
        out = []
        for item in valores:
            num = _as_float(item)
            if num is not None:
                out.append(num)
        return out
    num = _as_float(valores)
    return [num] if num is not None else []


def _as_int(value: Any) -> int | None:
    if value is None:
        return None
    try:
        return int(float(str(value).replace(",", ".")))
    except (TypeError, ValueError):
        return None


def _as_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        return None


def _normalize_leitos_month(mes: str) -> tuple[int, int] | None:
    """Converte '01/2023' → (2023, 1)."""
    match = re.match(r"^(\d{1,2})/(\d{4})$", mes.strip())
    if not match:
        return None
    return int(match.group(2)), int(match.group(1))


def _coerce_anos(anos: Any) -> list[int]:
    """Aceita [2024,2025], '2024,2025,2026' ou ['2024','2025']."""
    if anos is None:
        return []
    if isinstance(anos, str):
        text = anos.strip()
        if text.startswith("["):
            try:
                parsed = json.loads(text)
                return _coerce_anos(parsed)
            except json.JSONDecodeError:
                pass
        parts = re.split(r"[,;\s]+", text)
        out: list[int] = []
        for part in parts:
            if not part:
                continue
            n = _as_int(part)
            if n is not None:
                out.append(n)
        return out
    if isinstance(anos, (list, tuple)):
        out = []
        for item in anos:
            n = _as_int(item)
            if n is not None:
                out.append(n)
        return out
    n = _as_int(anos)
    return [n] if n is not None else []


def _classify_hemoes_status(raw: Any) -> str:
    """Normaliza status HEMOES para critico | alerta | estavel | outro."""
    folded = _fold(str(raw or ""))
    if folded.startswith("crit"):
        return "critico"
    if folded.startswith("alerta"):
        return "alerta"
    if folded.startswith("estav") or folded.startswith("estab"):
        return "estavel"
    return "outro"


@tool
def listar_fontes_disponiveis() -> str:
    """Lista o que o assistente consegue consultar ao vivo no portal de dados abertos."""
    return _json(
        {
            "ok": True,
            "consulted_at": _now_iso(),
            "catalogo": catalog_summary(),
            "source_url": "https://dados.es.gov.br/organization/sesa-secretaria-de-estado-da-saude",
        }
    )


@tool
def consultar_agravo(
    agravo: str,
    ano: int | None = None,
    mes: int | None = None,
) -> str:
    """Busca notificações mensais de um agravo no Portal Dados Abertos (série estadual).

    Args:
        agravo: Nome do agravo (ex.: dengue, tuberculose, chikungunya).
        ano: Filtra por ano (opcional).
        mes: Filtra por mês 1-12 (opcional; use junto com ano).
    """
    if mes is not None and ano is None:
        return _json(
            {
                "ok": False,
                "error": "Para filtrar por mês, informe também o ano (ex.: ano=2026, mes=1).",
            }
        )

    key = resolve_agravo_key(agravo)
    if key is None:
        return _json(
            {
                "ok": False,
                "error": f"Agravo '{agravo}' não está no catálogo consultável do MVP.",
                "disponiveis": sorted(AGRAVO_RESOURCES.keys()),
                "consulted_at": _now_iso(),
            }
        )
    spec = AGRAVO_RESOURCES[key]
    try:
        raw = fetch_all_records(spec.resource_id)
    except (CkanError, OSError, Exception) as exc:  # noqa: BLE001 — superfície para o agente
        return _json({"ok": False, "error": str(exc), "resource": spec.name})

    series: list[dict[str, Any]] = []
    for row in raw["records"]:
        y = _as_int(row.get("ano"))
        m = _as_int(row.get("mes"))
        n = _as_int(row.get("notificacao"))
        if y is None or m is None or n is None:
            continue
        if ano is not None and y != ano:
            continue
        if mes is not None and m != mes:
            continue
        series.append({"ano": y, "mes": m, "notificacoes": n})

    series.sort(key=lambda r: (r["ano"], r["mes"]))
    total = sum(r["notificacoes"] for r in series)
    valor_periodo = series[0]["notificacoes"] if len(series) == 1 else None
    return _json(
        {
            "ok": True,
            "encontrado": len(series) > 0,
            "agravo": spec.name,
            "agravo_chave": key,
            "filtro": {"ano": ano, "mes": mes},
            "granularidade": "mensal_estadual",
            "source_url": spec.package_url,
            "resource_id": spec.resource_id,
            "consulted_at": raw.get("consulted_at", _now_iso()),
            "n_periodos": len(series),
            "total_notificacoes": total,
            "valor_periodo": valor_periodo,
            "serie": series,
            "aviso": (
                "Totais estaduais de notificação. Não inclui município/bairro/semana. "
                "Mês corrente pode estar incompleto. "
                "Se encontrado=false, não há registro no filtro (não invente zero como fato)."
            ),
        }
    )


def _parse_hemoes_date(raw: str) -> tuple[int, str] | None:
    """Converte data HEMOES (formatos mistos) em chave ordenável YYYYMMDD.

    O portal mistura MM/DD/YYYY e eventualmente DD/MM/YYYY. Heurística:
    - se a > 12 → DD/MM/YYYY
    - se b > 12 → MM/DD/YYYY
    - se ambos ≤ 12 → assume MM/DD/YYYY (padrão observado no CSV histórico)
    """
    data = raw.strip()
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", data)
    if m:
        a, b, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if a > 12 and 1 <= b <= 12:
            day, month = a, b
        elif b > 12 and 1 <= a <= 12:
            month, day = a, b
        elif 1 <= a <= 12 and 1 <= b <= 12:
            month, day = a, b  # MM/DD
        else:
            return None
        if not (1 <= month <= 12 and 1 <= day <= 31):
            return None
        return year * 10000 + month * 100 + day, f"{year:04d}-{month:02d}-{day:02d}"
    m2 = re.match(r"^(\d{4})-(\d{2})-(\d{2})", data)
    if m2:
        year, month, day = int(m2.group(1)), int(m2.group(2)), int(m2.group(3))
        return year * 10000 + month * 100 + day, f"{year:04d}-{month:02d}-{day:02d}"
    return None


@tool
def consultar_leitos(
    serie: str = "solicitacoes",
    ano: int | None = None,
    mes: int | None = None,
) -> str:
    """Consulta séries de regulação de leitos (solicitações, internações ou tempo_fila).

    Aceita filtro opcional por ano e mês. Ex.: janeiro/2026 → ano=2026, mes=1.

    Args:
        serie: Uma de: solicitacoes | internacoes | tempo_fila
        ano: Filtra por ano (opcional).
        mes: Filtra por mês 1-12 (opcional; idealmente com ano).
    """
    if mes is not None and ano is None:
        return _json(
            {
                "ok": False,
                "error": "Para filtrar por mês, informe também o ano (ex.: ano=2026, mes=1).",
            }
        )

    key_raw = _fold(serie)
    aliases = {
        "solicitacoes": "solicitacoes",
        "solicitacao": "solicitacoes",
        "solicitacoes de leitos": "solicitacoes",
        "pedidos": "solicitacoes",
        "pedidos de leito": "solicitacoes",
        "internacoes": "internacoes",
        "internacao": "internacoes",
        "internacoes reguladas": "internacoes",
        "internacoes_reguladas": "internacoes",
        "tempo": "tempo_fila",
        "espera": "tempo_fila",
        "fila": "tempo_fila",
        "tempo medio": "tempo_fila",
        "tempo medio de fila": "tempo_fila",
        "tempo_fila": "tempo_fila",
    }
    key = aliases.get(key_raw, key_raw)
    spec = LEITOS_RESOURCES.get(key)
    if spec is None:
        for cand, target in aliases.items():
            if cand in key_raw:
                key = target
                spec = LEITOS_RESOURCES.get(key)
                break
    if spec is None:
        return _json(
            {
                "ok": False,
                "error": f"Série '{serie}' inválida.",
                "opcoes": list(LEITOS_RESOURCES.keys()),
            }
        )
    try:
        raw = fetch_all_records(spec.resource_id)
    except Exception as exc:  # noqa: BLE001
        return _json({"ok": False, "error": str(exc)})

    points: list[dict[str, Any]] = []
    for row in raw["records"]:
        mes_label = str(row.get("MES") or row.get("mes") or "")
        parsed = _normalize_leitos_month(mes_label)
        if not parsed:
            continue
        year, month = parsed
        value = None
        for candidate in ("TOTAL", "total", "MEDIA", "media", "TEMPO", "tempo"):
            if candidate in row and row[candidate] not in (None, ""):
                value = _as_float(row[candidate])
                break
        if value is None:
            for k, v in row.items():
                if k.startswith("_") or k.lower() in {"mes"}:
                    continue
                num = _as_float(v)
                if num is not None:
                    value = num
                    break
        if value is None:
            continue
        points.append({"ano": year, "mes": month, "valor": value, "mes_label": mes_label})

    points.sort(key=lambda r: (r["ano"], r["mes"]))
    filtered = points
    if ano is not None:
        filtered = [p for p in filtered if p["ano"] == ano]
    if mes is not None:
        filtered = [p for p in filtered if p["mes"] == mes]

    valor_periodo = filtered[0]["valor"] if len(filtered) == 1 else None
    # tempo_fila é média em horas — nunca somar meses; use média do período.
    if not filtered:
        total_periodo = None
        media_periodo = None
    elif key == "tempo_fila":
        total_periodo = None
        media_periodo = mean(float(p["valor"]) for p in filtered)
        if len(filtered) > 1:
            valor_periodo = media_periodo
    else:
        total_periodo = sum(float(p["valor"]) for p in filtered)
        media_periodo = mean(float(p["valor"]) for p in filtered)

    return _json(
        {
            "ok": True,
            "encontrado": len(filtered) > 0,
            "serie": spec.name,
            "serie_chave": key,
            "filtro": {"ano": ano, "mes": mes},
            "unidade": "horas" if key == "tempo_fila" else "contagem",
            "source_url": spec.package_url,
            "resource_id": spec.resource_id,
            "consulted_at": raw.get("consulted_at", _now_iso()),
            "n_periodos": len(filtered),
            "valor_periodo": valor_periodo,
            "total_periodo": total_periodo,
            "media_periodo": media_periodo,
            "serie_temporal": filtered if (ano is not None or mes is not None) else points,
            "serie_completa_n": len(points),
            "aviso": (
                "Totais mensais estaduais. Sem hospital, município ou especialidade. "
                "Com ano+mês, use valor_periodo. Com só ano em contagens, use total_periodo. "
                "Em tempo_fila use media_periodo (nunca some horas). "
                "Se encontrado=false, não há registro no filtro."
            ),
        }
    )


@tool
def consultar_estoque_sangue() -> str:
    """Consulta o status mais recente do estoque HEMOES por tipagem sanguínea."""
    try:
        raw = fetch_all_records(HEMOES_RESOURCE.resource_id)
    except Exception as exc:  # noqa: BLE001
        return _json({"ok": False, "error": str(exc)})

    typed_rows: list[tuple[int, str, str, dict[str, Any]]] = []
    for row in raw["records"]:
        data_raw = str(row.get("Data") or row.get("data") or "")
        parsed = _parse_hemoes_date(data_raw)
        if not parsed:
            continue
        sort_key, iso = parsed
        typed_rows.append((sort_key, iso, data_raw, row))

    typed_rows.sort(key=lambda item: item[0])
    if not typed_rows:
        return _json({"ok": False, "error": "Nenhum registro HEMOES com data válida."})

    _sk, latest_iso, latest_raw, latest = typed_rows[-1]
    tipagens = {
        str(k).strip(): str(v).strip() if v is not None else ""
        for k, v in latest.items()
        if k not in {"Data", "data", "_id"} and not str(k).startswith("_")
    }
    criticos = [k for k, v in tipagens.items() if _classify_hemoes_status(v) == "critico"]
    alertas = [k for k, v in tipagens.items() if _classify_hemoes_status(v) == "alerta"]
    estaveis = [k for k, v in tipagens.items() if _classify_hemoes_status(v) == "estavel"]
    return _json(
        {
            "ok": True,
            "data_referencia": latest_raw,
            "data_referencia_iso": latest_iso,
            "status_por_tipagem": tipagens,
            "tipagens_criticas": criticos,
            "tipagens_alerta": alertas,
            "tipagens_estaveis": estaveis,
            "n_datas_na_serie": len(typed_rows),
            "datas_mais_recentes": [{"raw": r[2], "iso": r[1]} for r in typed_rows[-5:]],
            "source_url": HEMOES_RESOURCE.package_url,
            "resource_id": HEMOES_RESOURCE.resource_id,
            "consulted_at": raw.get("consulted_at", _now_iso()),
            "aviso": (
                "Status qualitativo (Crítico/Alerta/Estável), não quantidade de bolsas. "
                "Série não é diária contínua. Para falar de demanda hospitalar, "
                "cruze com consultar_leitos do mês mais recente."
            ),
        }
    )


@tool
def consultar_contratos_covid(tipo: str = "contratos", limite: int = 20) -> str:
    """Consulta tabelas de contratos/alterações/execução emergenciais da COVID-19.

    Args:
        tipo: contratos | alteracoes | execucao
        limite: máximo de registros retornados na amostra (após fetch).
    """
    key = _fold(tipo).replace(" ", "_")
    aliases = {
        "aditivos": "alteracoes",
        "alteracao": "alteracoes",
        "alteracoes": "alteracoes",
        "empenho": "execucao",
        "empenhos": "execucao",
        "pagamentos": "execucao",
        "execucao": "execucao",
        "contratos": "contratos",
        "contrato": "contratos",
    }
    key = aliases.get(key, key)
    spec = COVID_CONTRACT_RESOURCES.get(key)
    if spec is None:
        return _json(
            {
                "ok": False,
                "error": f"Tipo '{tipo}' inválido.",
                "opcoes": list(COVID_CONTRACT_RESOURCES.keys()),
            }
        )
    try:
        raw = fetch_all_records(spec.resource_id)
    except Exception as exc:  # noqa: BLE001
        return _json({"ok": False, "error": str(exc)})

    records = raw["records"][: max(1, min(limite, 100))]
    return _json(
        {
            "ok": True,
            "tabela": spec.name,
            "total_registros": raw.get("total"),
            "amostra": records,
            "source_url": spec.package_url,
            "resource_id": spec.resource_id,
            "consulted_at": raw.get("consulted_at", _now_iso()),
            "aviso": "Dados históricos da pandemia (transparência contratual).",
        }
    )


# ---------------------------------------------------------------------------
# Tools matemáticas — o LLM NÃO deve somar de cabeça; chama estas funções.
# ---------------------------------------------------------------------------


@tool
def calcular_estatisticas_serie(valores: list[float]) -> str:
    """Calcula soma, média, mediana, mín, máx e n de uma lista numérica.

    Use após obter a série de uma tool de consulta.
    """
    nums = _coerce_float_list(valores)
    if not nums:
        return _json({"ok": False, "error": "Lista vazia."})
    return _json(
        {
            "ok": True,
            "n": len(nums),
            "soma": sum(nums),
            "media": mean(nums),
            "mediana": median(nums),
            "min": min(nums),
            "max": max(nums),
        }
    )


@tool
def comparar_periodos(
    valor_atual: float,
    valor_anterior: float,
) -> str:
    """Compara dois totais: diferença absoluta e variação percentual.

    Exemplos de uso: jan/2026 vs jan/2023; ano 2024 vs 2023.
    """
    diff = float(valor_atual) - float(valor_anterior)
    if valor_anterior == 0:
        pct = None
    else:
        pct = (diff / float(valor_anterior)) * 100.0
    return _json(
        {
            "ok": True,
            "valor_atual": valor_atual,
            "valor_anterior": valor_anterior,
            "diferenca": diff,
            "variacao_percentual": pct,
            "direcao": "alta" if diff > 0 else "queda" if diff < 0 else "estavel",
        }
    )


@tool
def agregar_por_ano(serie_json: str) -> str:
    """Agrega uma série mensal [{"ano":2024,"mes":1,"notificacoes"|valor: N}, ...] por ano.

    Args:
        serie_json: JSON string da lista de pontos (campo notificacoes ou valor).
    """
    try:
        series = json.loads(serie_json)
    except json.JSONDecodeError as exc:
        return _json({"ok": False, "error": f"JSON inválido: {exc}"})

    buckets: dict[int, float] = defaultdict(float)
    for row in series:
        year = _as_int(row.get("ano"))
        if year is None:
            continue
        val = row.get("notificacoes", row.get("valor"))
        num = _as_float(val)
        if num is None:
            continue
        buckets[year] += num
    out = [{"ano": y, "total": buckets[y]} for y in sorted(buckets)]
    return _json({"ok": True, "por_ano": out})


@tool
def tendencia_linear_simples(valores: list[float]) -> str:
    """Estima inclinação linear (mínimos quadrados) para dizer se a série sobe ou desce.

    Args:
        valores: pontos ordenados no tempo.
    """
    ys = _coerce_float_list(valores)
    n = len(ys)
    if n < 2:
        return _json({"ok": False, "error": "Precisa de pelo menos 2 pontos."})
    xs = list(range(n))
    x_bar = mean(xs)
    y_bar = mean(ys)
    num = sum((x - x_bar) * (y - y_bar) for x, y in zip(xs, ys, strict=True))
    den = sum((x - x_bar) ** 2 for x in xs)
    slope = num / den if den else 0.0
    return _json(
        {
            "ok": True,
            "n": n,
            "inclinacao": slope,
            "interpretacao": (
                "tendência de alta"
                if slope > 0
                else "tendência de queda"
                if slope < 0
                else "estável"
            ),
            "primeiro": ys[0],
            "ultimo": ys[-1],
        }
    )


@tool
def comparar_semestres_agravo(
    agravo: str,
    anos: list[int],
    semestre: int = 1,
) -> str:
    """Compara totais de notificações de um agravo no 1º ou 2º semestre entre vários anos.

    Use para perguntas como "comparativo do 1º semestre de 2024, 2025 e 2026".
    NÃO assuma que um ano é futuro — consulte o portal.
    Se n_meses=0, diga que não há registro (não trate como zero casos confirmados).

    Args:
        agravo: Nome do agravo (ex.: dengue).
        anos: Lista de anos a comparar (ex.: [2024, 2025, 2026]).
        semestre: 1 (jan-jun) ou 2 (jul-dez).
    """
    if semestre not in {1, 2}:
        return _json({"ok": False, "error": "semestre deve ser 1 ou 2."})
    anos_norm = _coerce_anos(anos)
    if not anos_norm:
        return _json(
            {
                "ok": False,
                "error": "Informe pelo menos um ano válido (ex.: [2024, 2025, 2026]).",
            }
        )

    key = resolve_agravo_key(agravo)
    if key is None:
        return _json(
            {
                "ok": False,
                "error": f"Agravo '{agravo}' não está no catálogo.",
                "disponiveis": sorted(AGRAVO_RESOURCES.keys()),
            }
        )
    spec = AGRAVO_RESOURCES[key]
    try:
        raw = fetch_all_records(spec.resource_id)
    except Exception as exc:  # noqa: BLE001
        return _json({"ok": False, "error": str(exc), "resource": spec.name})

    month_lo, month_hi = (1, 6) if semestre == 1 else (7, 12)
    by_year: dict[int, list[dict[str, Any]]] = {int(y): [] for y in anos_norm}
    for row in raw["records"]:
        y = _as_int(row.get("ano"))
        m = _as_int(row.get("mes"))
        n = _as_int(row.get("notificacao"))
        if y is None or m is None or n is None:
            continue
        if y not in by_year:
            continue
        if month_lo <= m <= month_hi:
            by_year[y].append({"ano": y, "mes": m, "notificacoes": n})

    comparativo: list[dict[str, Any]] = []
    serie_plot: list[dict[str, Any]] = []
    for y in sorted(by_year):
        meses = sorted(by_year[y], key=lambda r: r["mes"])
        total = sum(r["notificacoes"] for r in meses)
        comparativo.append(
            {
                "ano": y,
                "semestre": semestre,
                "meses_presentes": [r["mes"] for r in meses],
                "n_meses": len(meses),
                "total_notificacoes": total,
                "sem_dados": len(meses) == 0,
                "completo": len(meses) == 6,
            }
        )
        for r in meses:
            serie_plot.append(
                {
                    "ano": r["ano"],
                    "mes": r["mes"],
                    "notificacoes": r["notificacoes"],
                    "periodo": f"{r['ano']}-{int(r['mes']):02d}",
                }
            )

    # variação vs ano anterior na lista
    for i, row in enumerate(comparativo):
        if i == 0:
            row["variacao_percentual_vs_anterior"] = None
            continue
        prev = comparativo[i - 1]["total_notificacoes"]
        cur = row["total_notificacoes"]
        if prev == 0:
            row["variacao_percentual_vs_anterior"] = None
        else:
            row["variacao_percentual_vs_anterior"] = ((cur - prev) / prev) * 100.0

    return _json(
        {
            "ok": True,
            "agravo": spec.name,
            "semestre": semestre,
            "anos_solicitados": sorted(anos_norm),
            "comparativo": comparativo,
            "serie": [  # reusa extrator de gráfico (linha mensal)
                {"ano": r["ano"], "mes": r["mes"], "notificacoes": r["notificacoes"]}
                for r in serie_plot
            ],
            "por_ano": [  # reusa gráfico de barras anuais
                {"ano": c["ano"], "total": c["total_notificacoes"]} for c in comparativo
            ],
            "source_url": spec.package_url,
            "resource_id": spec.resource_id,
            "consulted_at": raw.get("consulted_at", _now_iso()),
            "aviso": (
                "Totais estaduais do semestre. Mês corrente pode estar incompleto. "
                "Se n_meses < 6, o semestre ainda não fechou ou faltam registros. "
                "Se sem_dados=true (n_meses=0), não diga 'zero casos' — diga ausência de registro."
            ),
        }
    )


DATA_TOOLS = [
    listar_fontes_disponiveis,
    consultar_agravo,
    consultar_leitos,
    consultar_estoque_sangue,
    consultar_contratos_covid,
    comparar_semestres_agravo,
]

MATH_TOOLS = [
    calcular_estatisticas_serie,
    comparar_periodos,
    agregar_por_ano,
    tendencia_linear_simples,
]

ALL_TOOLS = DATA_TOOLS + MATH_TOOLS
