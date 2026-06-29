"""fto_helpers.py — shared Freedom-to-Operate logic utilities.

This module contains pure, stateless helpers for:
- patent status / expiry checks,
- claim-element matching classification,
- all-elements-rule infringement triage,
- jurisdiction expiry-rule lookups.

No network calls or heavy ML models are invoked here.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from enum import Enum
from typing import Iterable, Optional


class MatchType(str, Enum):
    LITERAL = "literal"
    DOE = "doe"
    ABSENT = "absent"
    EQUIVOCAL = "equivocal"


class RiskLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class PatentStatus(str, Enum):
    IN_FORCE = "in-force"
    EXPIRED = "expired"
    LAPSED = "lapsed"
    PENDING = "pending"
    WITHDRAWN = "withdrawn"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class JurisdictionRule:
    code: str
    name: str
    base_term_years: int
    term_adjustment_note: str
    maintenance_note: str


JURISDICTION_RULES: dict[str, JurisdictionRule] = {
    "US": JurisdictionRule("US", "United States", 20, "PTA for USPTO delay; PTE for regulatory delay", "Fees due 3.5/7.5/11.5 yrs; lapse if unpaid"),
    "EP": JurisdictionRule("EP", "European Patent Office", 20, "SPC extensions possible; national validation required", "Annual renewal fees to national offices after grant"),
    "CN": JurisdictionRule("CN", "China", 20, "No PTA; conditional pharmaceutical term extension", "Annual fees from grant/3rd year; 6-month surcharge restoration"),
    "JP": JurisdictionRule("JP", "Japan", 20, "PTE possible for pharma/agrochemicals", "Annual renewal fees; 6-month surcharge restoration"),
    "KR": JurisdictionRule("KR", "South Korea", 20, "Extension possible for regulatory approval", "Annual fees from registration"),
    "WO": JurisdictionRule("WO", "PCT (no direct patent)", 0, "Term governed by national law after national-phase entry", "N/A"),
}


def normalize_jurisdiction(code: str) -> str:
    """Return a canonical two-letter jurisdiction code."""
    code = code.strip().upper()
    mapping = {
        "USA": "US", "UNITED STATES": "US",
        "EPO": "EP", "EUROPE": "EP", "EU": "EP",
        "CHINA": "CN", "PRC": "CN",
        "JAPAN": "JP",
        "KOREA": "KR", "SOUTH KOREA": "KR", "ROK": "KR",
        "PCT": "WO", "WIPO": "WO",
    }
    return mapping.get(code, code)


def parse_date(value: str | date | datetime | None) -> Optional[date]:
    """Best-effort parser for ISO, US, and common patent date strings."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    value = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%Y%m%d"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    # Try extracting a 4-to-8 digit date fragment as last resort.
    m = re.search(r"(20\d{2})(\d{2})(\d{2})", value)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None


def estimate_expiry(
    filing_date: str | date | datetime | None,
    jurisdiction: str,
    term_adjustment_days: int = 0,
    extension_years: float = 0.0,
) -> Optional[date]:
    """Estimate earliest patent expiry using jurisdiction rules.

    Returns None if filing_date cannot be parsed or jurisdiction is PCT/WO.
    """
    d = parse_date(filing_date)
    if d is None:
        return None
    code = normalize_jurisdiction(jurisdiction)
    rule = JURISDICTION_RULES.get(code)
    if rule is None or rule.base_term_years == 0:
        return None
    base = d.replace(year=d.year + rule.base_term_years)
    if term_adjustment_days:
        base = base + timedelta(days=term_adjustment_days)
    if extension_years:
        base = base.replace(year=base.year + int(extension_years))
    return base


def determine_status(
    filing_date: str | date | datetime | None,
    grant_date: str | date | datetime | None,
    jurisdiction: str,
    is_fee_current: Optional[bool] = None,
    term_adjustment_days: int = 0,
    extension_years: float = 0.0,
    reference_date: Optional[date] = None,
) -> PatentStatus:
    """Return a status estimate from available metadata.

    This is a heuristic for triage only; authoritative status must be verified
    against the relevant patent office register.
    """
    reference_date = reference_date or date.today()
    expiry = estimate_expiry(filing_date, jurisdiction, term_adjustment_days, extension_years)
    if expiry and reference_date > expiry:
        return PatentStatus.EXPIRED

    code = normalize_jurisdiction(jurisdiction)
    rule = JURISDICTION_RULES.get(code)
    if rule is None:
        return PatentStatus.UNKNOWN

    grant = parse_date(grant_date)
    if grant is None:
        return PatentStatus.PENDING

    if is_fee_current is False:
        return PatentStatus.LAPSED

    return PatentStatus.IN_FORCE


def classify_element_match(
    claim_element: str,
    product_features: Iterable[str],
    doe_function_match: bool = False,
    doe_way_match: bool = False,
    doe_result_match: bool = False,
    estoppel_bar: bool = False,
) -> MatchType:
    """Classify a single claim element against product features.

    Args:
        claim_element: The claim limitation text.
        product_features: Candidate product feature descriptions.
        doe_*: Graver Tank function-way-result indicators.
        estoppel_bar: Whether prosecution-history estoppel likely bars DoE.

    Returns:
        MatchType.LITERAL if a feature clearly covers the element.
        MatchType.DOE if function-way-result is satisfied and no estoppel.
        MatchType.ABSENT if no plausible mapping.
        MatchType.EQUIVOCAL if evidence is insufficient to decide.
    """
    element_lower = claim_element.lower()
    for feature in product_features:
        if feature and element_lower in feature.lower():
            return MatchType.LITERAL

    if estoppel_bar:
        return MatchType.ABSENT

    if doe_function_match and doe_way_match and doe_result_match:
        return MatchType.DOE

    if doe_function_match or doe_way_match or doe_result_match:
        return MatchType.EQUIVOCAL

    return MatchType.ABSENT


def triage_claim(
    element_matches: Iterable[MatchType],
    status: PatentStatus,
    in_target_jurisdiction: bool = True,
) -> RiskLevel:
    """Return infringement risk for a claim given element matches and status."""
    if status in (PatentStatus.EXPIRED, PatentStatus.LAPSED, PatentStatus.WITHDRAWN):
        return RiskLevel.LOW
    if not in_target_jurisdiction:
        return RiskLevel.LOW

    matches = list(element_matches)
    if any(m == MatchType.ABSENT for m in matches):
        return RiskLevel.LOW

    if all(m == MatchType.LITERAL for m in matches):
        return RiskLevel.HIGH

    if MatchType.EQUIVOCAL in matches or MatchType.DOE in matches:
        return RiskLevel.MEDIUM

    return RiskLevel.LOW


def is_blocking(
    element_matches: Iterable[MatchType],
    status: PatentStatus,
    in_target_jurisdiction: bool = True,
) -> bool:
    """Return True if the claim is a blocking concern (High or Medium risk)."""
    return triage_claim(element_matches, status, in_target_jurisdiction) in (
        RiskLevel.HIGH,
        RiskLevel.MEDIUM,
    )


def jurisdiction_expiry_table() -> str:
    """Return a Markdown table of jurisdiction expiry rules."""
    rows = ["| Code | Name | Base term | Adjustment notes | Maintenance notes |", "|------|------|-----------|------------------|-------------------|"]
    for rule in JURISDICTION_RULES.values():
        rows.append(f"| {rule.code} | {rule.name} | {rule.base_term_years}y | {rule.term_adjustment_note} | {rule.maintenance_note} |")
    return "\n".join(rows)
