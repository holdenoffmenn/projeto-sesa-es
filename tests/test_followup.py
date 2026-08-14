"""Testes de follow-up elíptico (sem rede / sem LLM)."""

from __future__ import annotations

import unittest

from assistente_sesa.graph import _is_elliptical_followup


class FollowupHeuristicTests(unittest.TestCase):
    def test_e_em_fevereiro(self) -> None:
        self.assertTrue(_is_elliptical_followup("e em fevereiro?"))

    def test_e_no_ano(self) -> None:
        self.assertTrue(_is_elliptical_followup("e no ano passado?"))

    def test_full_question_not_followup(self) -> None:
        self.assertFalse(
            _is_elliptical_followup(
                "Qual era o tempo médio em fila de leitos em janeiro de 2026?"
            )
        )

    def test_month_only(self) -> None:
        self.assertTrue(_is_elliptical_followup("fevereiro"))


if __name__ == "__main__":
    unittest.main()
