#!/usr/bin/env python3
"""test_runner.py — Automated validation harness for FTO analysis (idea 212).

Runs unit tests against `tools/fto_helpers.py` and scenario-level assertions
matching `tests/test-scenarios.md`. No network calls or model inference are
performed, so it is safe to run in resource-constrained environments.

Usage:
    python tests/test_runner.py           # run all tests
    python tests/test_runner.py -v        # verbose
    python tests/test_runner.py --tb=short
"""
from __future__ import annotations

import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from fto_helpers import (  # type: ignore
    MatchType,
    PatentStatus,
    RiskLevel,
    classify_element_match,
    determine_status,
    estimate_expiry,
    is_blocking,
    jurisdiction_expiry_table,
    normalize_jurisdiction,
    parse_date,
    triage_claim,
)


class TestJurisdictionHelpers(unittest.TestCase):
    def test_normalize_common_aliases(self):
        self.assertEqual(normalize_jurisdiction("USA"), "US")
        self.assertEqual(normalize_jurisdiction("Europe"), "EP")
        self.assertEqual(normalize_jurisdiction("china"), "CN")

    def test_parse_date_iso(self):
        self.assertEqual(parse_date("2020-06-15"), date(2020, 6, 15))

    def test_parse_date_formats(self):
        for fmt in ("2020/06/15", "15/06/2020", "06/15/2020"):
            self.assertEqual(parse_date(fmt), date(2020, 6, 15))

    def test_estimate_expiry_us(self):
        filing = date(2005, 1, 1)
        self.assertEqual(estimate_expiry(filing, "US"), date(2025, 1, 1))

    def test_estimate_expiry_with_extension(self):
        filing = date(2005, 1, 1)
        self.assertEqual(estimate_expiry(filing, "US", extension_years=2), date(2027, 1, 1))


class TestStatusDetermination(unittest.TestCase):
    def test_expired_by_term(self):
        filing = date(2000, 1, 1)
        status = determine_status(filing, date(2003, 1, 1), "US")
        self.assertEqual(status, PatentStatus.EXPIRED)

    def test_in_force_current(self):
        filing = date(2020, 1, 1)
        status = determine_status(filing, date(2023, 1, 1), "US", is_fee_current=True)
        self.assertEqual(status, PatentStatus.IN_FORCE)

    def test_lapsed_unpaid_fees(self):
        filing = date(2020, 1, 1)
        status = determine_status(filing, date(2023, 1, 1), "US", is_fee_current=False)
        self.assertEqual(status, PatentStatus.LAPSED)

    def test_pending_no_grant(self):
        status = determine_status(date(2024, 1, 1), None, "EP")
        self.assertEqual(status, PatentStatus.PENDING)


class TestElementMatching(unittest.TestCase):
    def test_literal_match(self):
        result = classify_element_match(
            "a wireless transmitter",
            ["device includes a wireless transmitter"],
        )
        self.assertEqual(result, MatchType.LITERAL)

    def test_absent_no_features(self):
        result = classify_element_match(
            "a combustion engine",
            ["electric motor", "battery pack"],
        )
        self.assertEqual(result, MatchType.ABSENT)

    def test_doe_function_way_result(self):
        result = classify_element_match(
            "a screw fastener",
            ["bolt and nut assembly"],
            doe_function_match=True,
            doe_way_match=True,
            doe_result_match=True,
        )
        self.assertEqual(result, MatchType.DOE)

    def test_estoppel_bars_doe(self):
        result = classify_element_match(
            "a screw fastener",
            ["bolt and nut assembly"],
            doe_function_match=True,
            doe_way_match=True,
            doe_result_match=True,
            estoppel_bar=True,
        )
        self.assertEqual(result, MatchType.ABSENT)

    def test_equivocal_partial_doe(self):
        result = classify_element_match(
            "a screw fastener",
            ["bolt and nut assembly"],
            doe_function_match=True,
            doe_way_match=False,
            doe_result_match=True,
        )
        self.assertEqual(result, MatchType.EQUIVOCAL)


class TestRiskTriage(unittest.TestCase):
    def test_high_all_literal_in_force(self):
        risk = triage_claim(
            [MatchType.LITERAL, MatchType.LITERAL],
            PatentStatus.IN_FORCE,
        )
        self.assertEqual(risk, RiskLevel.HIGH)

    def test_medium_with_doe(self):
        risk = triage_claim(
            [MatchType.LITERAL, MatchType.DOE],
            PatentStatus.IN_FORCE,
        )
        self.assertEqual(risk, RiskLevel.MEDIUM)

    def test_low_absent_element(self):
        risk = triage_claim(
            [MatchType.LITERAL, MatchType.ABSENT],
            PatentStatus.IN_FORCE,
        )
        self.assertEqual(risk, RiskLevel.LOW)

    def test_low_expired(self):
        risk = triage_claim(
            [MatchType.LITERAL, MatchType.LITERAL],
            PatentStatus.EXPIRED,
        )
        self.assertEqual(risk, RiskLevel.LOW)

    def test_low_wrong_jurisdiction(self):
        risk = triage_claim(
            [MatchType.LITERAL, MatchType.LITERAL],
            PatentStatus.IN_FORCE,
            in_target_jurisdiction=False,
        )
        self.assertEqual(risk, RiskLevel.LOW)

    def test_is_blocking(self):
        self.assertTrue(is_blocking([MatchType.LITERAL], PatentStatus.IN_FORCE))
        self.assertFalse(is_blocking([MatchType.ABSENT], PatentStatus.IN_FORCE))
        self.assertFalse(is_blocking([MatchType.LITERAL], PatentStatus.EXPIRED))


class TestScenarioLevelAssertions(unittest.TestCase):
    """Scenario-level tests matching tests/test-scenarios.md."""

    def test_scenario_2_expired_patent_non_blocking(self):
        # Patent filed 22 years ago in US.
        filing = date.today() - timedelta(days=22 * 365)
        status = determine_status(filing, filing + timedelta(days=365), "US")
        self.assertIn(status, (PatentStatus.EXPIRED,))
        self.assertFalse(is_blocking([MatchType.LITERAL], status))

    def test_scenario_3_doctrine_of_equivalents(self):
        # Product uses equivalent; risk should be Medium.
        elements = [
            MatchType.LITERAL,
            classify_element_match(
                "a screw fastener",
                ["bolt and nut assembly"],
                doe_function_match=True,
                doe_way_match=True,
                doe_result_match=True,
            ),
        ]
        self.assertIn(MatchType.DOE, elements)
        risk = triage_claim(elements, PatentStatus.IN_FORCE)
        self.assertEqual(risk, RiskLevel.MEDIUM)

    def test_scenario_4_all_literal_blocking(self):
        elements = [MatchType.LITERAL, MatchType.LITERAL]
        self.assertTrue(is_blocking(elements, PatentStatus.IN_FORCE))

    def test_scenario_8_all_elements_rule_defeats_claim(self):
        elements = [MatchType.LITERAL, MatchType.ABSENT]
        self.assertFalse(is_blocking(elements, PatentStatus.IN_FORCE))
        risk = triage_claim(elements, PatentStatus.IN_FORCE)
        self.assertEqual(risk, RiskLevel.LOW)

    def test_jurisdiction_table_is_non_empty(self):
        table = jurisdiction_expiry_table()
        self.assertIn("US", table)
        self.assertIn("EP", table)
        self.assertIn("CN", table)


def run() -> int:
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run())
