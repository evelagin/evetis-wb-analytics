"""Per-product knowledge pack for the expert generator, derived from the validated snapshot.

Owner decision 13.12.2026: composition and percentages are used in answers «согласно составу по
документам от завода» — the factory recipe (TU) is the only source of ingredients and shares.
Conflicting / undisclosable facts (importer, disputed pH, stale declarations) and medical or
prohibited manufacturer claims never enter the pack.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

PLAYBOOK_FILE = Path(__file__).with_name("playbook.yaml")
_SKIP_FACTS = {"product_name_t1", "packaging", "importer", "regulatory_declaration"}
_CLAIM_OK = {"FACT_CLAIM", "APPROVED_CANDIDATE", "COSMETIC_CLAIM_PENDING"}
_FACT_RU = {"volume": "объём", "net_mass": "масса нетто", "container_volume": "флакон", "intended_use": "назначение",
            "directions": "способ применения", "precautions": "меры предосторожности", "shelf_life": "срок годности",
            "pao": "после вскрытия", "storage": "хранение", "country_of_origin": "страна производства",
            "manufacturer": "производитель", "ph": "pH", "fragrance_profile": "аромат", "organoleptics": "описание",
            "frequency": "частота применения", "rinse_off": "смывать", "commercial_age_marker": "возрастная отметка в карточке"}


def pct_ru(value) -> str:
    """2.25 → «2,25», 6.0 → «6»."""
    text = f"{float(value):.4f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


@lru_cache(maxsize=1)
def playbook() -> dict:
    return yaml.safe_load(PLAYBOOK_FILE.read_text(encoding="utf-8"))


def _single(snap, product_id: str) -> dict:
    p = snap.product(product_id) or {}
    facts = {}
    for f in p.get("facts", []):
        if f["fact_type"] in _SKIP_FACTS or f.get("disclosure_policy") == "DO_NOT_DISCLOSE" \
                or f.get("fact_status") == "CONFLICT":
            continue
        value = f.get("customer_value_ru") or (f.get("value") if f["fact_type"] == "commercial_age_marker" else None)
        if value:
            facts[_FACT_RU.get(f["fact_type"], f["fact_type"])] = value
    composition = []
    for row in sorted(snap.ingredient_rows(product_id), key=lambda r: r.get("position") or 0):
        ing = snap.ingredients.get(row["ingredient_id"]) or {}
        entry = {"id": row["ingredient_id"], "inci": row.get("inci_as_written") or ing.get("inci"),
                 "name_ru": ing.get("ru_name") or ""}
        if row.get("concentration_pct") is not None:
            entry["percent"] = pct_ru(row["concentration_pct"])
        composition.append(entry)
    described = [c["text_ru"] for c in snap.data.get("claims", [])
                 if c.get("source_id") == p.get("primary_source") and c.get("claim_class") in _CLAIM_OK]
    return {"product_id": product_id, "name": p.get("customer_name_ru"), "type": p.get("product_type"),
            "line": p.get("line"), "facts": facts, "composition_factory_recipe": composition,
            "manufacturer_description": described,
            "notes": list((playbook().get("product_notes") or {}).get(product_id) or [])}


def product_pack(snap, product_id: str) -> dict:
    """Everything the model may state about this product (a set = its components)."""
    p = snap.product(product_id) or {}
    parts = [_single(snap, pid) for pid in snap.components(product_id)]
    return {"product_id": product_id, "name": p.get("customer_name_ru"), "is_set": p.get("kind") == "bundle",
            "items": parts}


def percent_index(pack: dict) -> dict[str, set[str]]:
    """ingredient_id → the percentages the factory documents give it in this product."""
    out: dict[str, set[str]] = {}
    for item in pack["items"]:
        for row in item["composition_factory_recipe"]:
            if "percent" in row:
                out.setdefault(row["id"], set()).add(row["percent"])
    return out


def ingredient_ids(pack: dict) -> set[str]:
    return {row["id"] for item in pack["items"] for row in item["composition_factory_recipe"]}
