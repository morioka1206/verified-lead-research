"""Campaign settings and evidence-backed metadata for expansion partners."""

from __future__ import annotations

import re
import unicodedata
from typing import Any, Callable


OBJECTIVE = "find_expansion_partners"
ROLE_NAMES = {
    "import_wholesale": "輸入・卸",
    "sales_representation": "販売代理・販路開拓",
    "regulatory_support": "規制対応支援",
    "market_entry_support": "進出支援",
}
CATEGORY_NAMES = {
    "food_beverage": "食品・飲料",
    "lifestyle_crafts": "生活雑貨・工芸",
    "beauty_daily_goods": "美容・日用品",
    "machinery_parts_tools": "機械・部品・工具",
    "materials_ingredients": "素材・業務用原料",
    "cross_industry_support": "業界横断・進出支援",
    "other": "その他の分野",
}
PRESENCE_NAMES = {"local": "現地拠点あり", "cross_border": "他国から対応", "unconfirmed": "拠点未確認"}
PARTNER_COLUMNS = [
    "主な分野", "その他の分野", "拠点", "対応国", "対象国での拠点区分",
    "任せられる役割", "役割ごとの公式根拠URL",
]


def _text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def _string_list(value: Any) -> bool:
    return isinstance(value, list) and all(_text(item) for item in value)


def validate_requirements(requirements: Any) -> list[str]:
    if not isinstance(requirements, dict):
        return ["partner_requirements must be an object"]
    errors = []
    if not _text(requirements.get("scope")):
        errors.append("partner_requirements.scope is required")
    roles = requirements.get("roles")
    if not _string_list(roles) or not roles or any(role not in ROLE_NAMES for role in roles):
        errors.append("partner_requirements.roles must contain supported role codes")
    local_roles = requirements.get("local_required_roles", [])
    if not _string_list(local_roles) or any(role not in (roles if _string_list(roles) else []) for role in local_roles):
        errors.append("partner_requirements.local_required_roles must be a subset of roles")
    terms = requirements.get("market_terms")
    if not _string_list(terms) or not terms:
        errors.append("partner_requirements.market_terms must contain country or unambiguous place names")
    return errors


def _mentions_market(evidence: str, terms: list[str]) -> bool:
    evidence = unicodedata.normalize("NFKC", evidence).casefold()
    for term in terms:
        normalized = unicodedata.normalize("NFKC", term.strip()).casefold()
        pattern = re.escape(normalized)
        # Boundary checks for Latin names prevent Oman matching Romania.
        if normalized.isascii():
            pattern = rf"(?<![^\W\d_]){pattern}(?![^\W\d_])"
        if re.search(pattern, evidence):
            return True
    return False


def verify_partner(
    campaign: dict[str, Any],
    assessment: dict[str, Any],
    claims: list[dict[str, Any]],
    check_evidence: Callable[[dict[str, Any]], bool],
) -> tuple[dict[str, Any], list[str]]:
    requirements = campaign.get("partner_requirements")
    errors = validate_requirements(requirements)
    if errors:
        return {}, errors
    profile = assessment.get("partner")
    if not isinstance(profile, dict):
        return {}, ["Partner profile is missing"]
    if not any(
        _mentions_market(claim["evidence_text_original"], requirements["market_terms"])
        for claim in claims if claim["type"] == "target_market"
    ):
        errors.append("Partner evidence does not identify the target country")

    category = _text(profile.get("primary_category"))
    if category not in CATEGORY_NAMES:
        errors.append("Partner primary category is missing or invalid")
    other = profile.get("other_categories", [])
    if not _string_list(other) or any(code not in CATEGORY_NAMES for code in other):
        errors.append("Partner secondary categories are invalid")
        other = []

    presence = _text(profile.get("market_presence"))
    location = _text(profile.get("office_location"))
    if presence not in PRESENCE_NAMES:
        errors.append("Partner office classification is missing or invalid")
    office_claim = profile.get("office_evidence")
    if not isinstance(office_claim, dict) or not check_evidence(office_claim):
        office_claim = None
    if presence in {"local", "cross_border"} and (not location or not office_claim):
        errors.append("Partner office classification requires verified location evidence")
    elif presence == "local" and not _mentions_market(office_claim["evidence_text_original"], requirements["market_terms"]):
        errors.append("A local office requires verified evidence of its location in the target country")

    raw_roles = profile.get("roles")
    roles = {}
    for item in raw_roles if isinstance(raw_roles, list) else []:
        role = _text(item.get("role")) if isinstance(item, dict) else ""
        if role not in ROLE_NAMES or not check_evidence(item):
            errors.append("Partner role is invalid or lacks verified evidence")
            continue
        if role in roles:
            errors.append(f"Duplicate partner role: {role}")
            continue
        roles[role] = item
    eligible = set(roles).intersection(requirements["roles"])
    if presence != "local":
        eligible.difference_update(requirements.get("local_required_roles", []))
    if not eligible:
        errors.append("No verified partner role meets the campaign's market requirements")

    return {
        "target_market": (campaign.get("market") or {}).get("name"),
        "primary_category": category,
        "other_categories": list(dict.fromkeys(code for code in other if code != category)),
        "office_location": location,
        "office_evidence": office_claim,
        "market_presence": presence,
        "roles": list(roles.values()),
    }, errors


def unique_partners(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Choose one company, preferring a verified local office on equivalent rows."""
    ordered = sorted(records, key=lambda record: record["partner"]["market_presence"] != "local")
    known_names = set()
    known_urls = set()
    unique = []
    for record in ordered:
        name = " ".join(unicodedata.normalize("NFKC", _text(record.get("company_name"))).casefold().split())
        url = _text(record.get("canonical_url"))
        if (name and name in known_names) or (url and url in known_urls):
            continue
        known_names.add(name)
        known_urls.add(url)
        unique.append(record)
    return unique


def partner_columns(record: dict[str, Any]) -> dict[str, str]:
    partner = record.get("partner") or {}
    roles = partner.get("roles") or []
    return dict(zip(PARTNER_COLUMNS, (
        CATEGORY_NAMES.get(partner.get("primary_category"), ""),
        " / ".join(CATEGORY_NAMES[code] for code in partner.get("other_categories", []) if code in CATEGORY_NAMES),
        partner.get("office_location") or "",
        partner.get("target_market") or "",
        PRESENCE_NAMES.get(partner.get("market_presence"), ""),
        " / ".join(ROLE_NAMES[item["role"]] for item in roles),
        " / ".join(dict.fromkeys(item["evidence_url"] for item in roles)),
    )))
