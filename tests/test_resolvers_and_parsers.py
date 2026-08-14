"""Testes unitários de matching/parsers (sem rede)."""

from __future__ import annotations

import unittest

from assistente_sesa.catalog import resolve_agravo_key
from assistente_sesa.charts import charts_from_tool_payload
from assistente_sesa.tools import (
    _classify_hemoes_status,
    _coerce_anos,
    _coerce_float_list,
    _fold,
    _parse_hemoes_date,
)


class ResolveAgravoTests(unittest.TestCase):
    def test_sifilis_gestante_not_adquirida(self) -> None:
        self.assertEqual(resolve_agravo_key("sífilis em gestante"), "sifilis_gestante")
        self.assertEqual(resolve_agravo_key("sifilis gestante"), "sifilis_gestante")

    def test_sifilis_adquirida_default(self) -> None:
        self.assertEqual(resolve_agravo_key("sífilis"), "sifilis_adquirida")

    def test_dengue_exact(self) -> None:
        self.assertEqual(resolve_agravo_key("Dengue"), "dengue")


class HemoEsDateTests(unittest.TestCase):
    def test_mm_dd_yyyy(self) -> None:
        parsed = _parse_hemoes_date("08/14/2026")
        assert parsed is not None
        key, iso = parsed
        self.assertEqual(iso, "2026-08-14")
        self.assertEqual(key, 20260814)

    def test_dd_mm_when_day_gt_12(self) -> None:
        parsed = _parse_hemoes_date("14/08/2026")
        assert parsed is not None
        key, iso = parsed
        self.assertEqual(iso, "2026-08-14")
        self.assertEqual(key, 20260814)

    def test_iso(self) -> None:
        parsed = _parse_hemoes_date("2026-01-05")
        assert parsed is not None
        _, iso = parsed
        self.assertEqual(iso, "2026-01-05")


class StatusAndCoerceTests(unittest.TestCase):
    def test_classify_accented(self) -> None:
        self.assertEqual(_classify_hemoes_status("Crítico"), "critico")
        self.assertEqual(_classify_hemoes_status("Estável"), "estavel")
        self.assertEqual(_classify_hemoes_status("Alerta"), "alerta")
        # não confundir "cr" em palavras aleatórias
        self.assertEqual(_classify_hemoes_status("ocre"), "outro")

    def test_coerce_anos_string(self) -> None:
        self.assertEqual(_coerce_anos("2024,2025,2026"), [2024, 2025, 2026])
        self.assertEqual(_coerce_anos("[2024, 2025]"), [2024, 2025])

    def test_coerce_float_list_json(self) -> None:
        self.assertEqual(_coerce_float_list("[1, 2, 3.5]"), [1.0, 2.0, 3.5])

    def test_fold_accents(self) -> None:
        self.assertEqual(_fold("Execução"), "execucao")


class ChartsHemoEsTests(unittest.TestCase):
    def test_hemoes_accent_scores(self) -> None:
        charts = charts_from_tool_payload(
            {
                "ok": True,
                "status_por_tipagem": {"A+": "Crítico", "O-": "Estável", "B+": "Alerta"},
                "data_referencia_iso": "2026-08-10",
            }
        )
        self.assertEqual(len(charts), 1)
        by_x = {p["x"]: p["y"] for p in charts[0].points}
        self.assertEqual(by_x["A+"], 3.0)
        self.assertEqual(by_x["B+"], 2.0)
        self.assertEqual(by_x["O-"], 1.0)


if __name__ == "__main__":
    unittest.main()
