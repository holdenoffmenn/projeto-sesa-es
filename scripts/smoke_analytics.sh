#!/usr/bin/env bash
# Smoke test do MVP — rode no seu terminal (fora do sandbox do agente):
#   bash scripts/smoke_analytics.sh
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
export PYTHONPATH=src

python - <<'PY'
import json
from assistente_sesa.tools import (
    consultar_agravo,
    consultar_leitos,
    consultar_estoque_sangue,
    comparar_periodos,
)
from assistente_sesa.graph import ask

print("ADC/project ok — testando CKAN + gráfico\n")

d = json.loads(consultar_agravo.invoke({"agravo": "dengue", "ano": 2024, "mes": 3}))
print("DENGUE mar/2024:", "ok=", d.get("ok"), "total=", d.get("total_notificacoes"), "err=", d.get("error"))

l = json.loads(consultar_leitos.invoke({"serie": "solicitacoes"}))
pts = l.get("serie_temporal") or []
jan23 = next((p for p in pts if p["ano"] == 2023 and p["mes"] == 1), None)
jan26 = next((p for p in pts if p["ano"] == 2026 and p["mes"] == 1), None)
print("LEITOS:", "ok=", l.get("ok"), "jan23=", jan23, "jan26=", jan26, "err=", l.get("error"))
if jan23 and jan26:
    print("Δ%", comparar_periodos.invoke({"valor_atual": jan26["valor"], "valor_anterior": jan23["valor"]}))

h = json.loads(consultar_estoque_sangue.invoke({}))
print("HEMOES:", "ok=", h.get("ok"), "data=", h.get("data_referencia"), "criticos=", h.get("tipagens_criticas"))

print("\n--- ask(dengue) ---\n")
r1 = ask("Quantas notificações de dengue houve em março de 2024 no ES?")
print(r1.answer)
print("charts:", len(r1.charts), [c.title for c in r1.charts])
print("\n--- ask(leitos) ---\n")
r2 = ask("As solicitações de leitos cresceram de janeiro de 2023 para janeiro de 2026?")
print(r2.answer)
print("charts:", len(r2.charts), [c.title for c in r2.charts])
print("\n--- ask(série dengue 2024) ---\n")
r3 = ask("Mostre a série mensal de dengue em 2024 no ES")
print(r3.answer)
print("charts:", len(r3.charts), [c.title for c in r3.charts])
if r3.charts:
    print("pontos:", len(r3.charts[0].points), r3.charts[0].points[:3], "...")
PY
