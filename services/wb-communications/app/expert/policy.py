"""Deterministic checks of an expert answer. Findings are NOTES for the operator (the card shows
them and the owner can publish as is), never a reason to throw the draft away.

X-PERCENT     a percentage that the factory recipe of this product does not contain, or that is
              attached to a different ingredient than in the recipe
X-INGREDIENT  an ingredient named as present that is not in this product's factory recipe
X-MEDICAL     treatment / medical-effect wording (cosmetics may not claim it)
X-DOCTOR      a referral to a doctor (owner decision 11.10.2026)
X-PROMISE     a promise of refund, replacement, compensation or a gift
X-CONTACT     a phone, e-mail, link, messenger or another marketplace
X-LEN         empty or longer than the WB limit
"""
from __future__ import annotations

import hashlib
import re

from app.expert import VERSION
from app.expert.knowledge import ingredient_ids, percent_index, product_pack
from app.v3.text import normalize

MAX_LEN = 1000
_PCT = re.compile(r"(\d{1,2}(?:[.,]\d{1,2})?)\s*%")
_MEDICAL = (r"\bлеч(?:ит|ат|ение|ебн)\w*|вылеч|излеч|терапевтич|противовоспалит|антибактериальн|антисептич"
            r"|(?:убира|снима|устраня)\w*\s+(?:воспален|акне|прыщ)|избавля\w*\s+от\s+(?:акне|прыщ|воспален)")
_DOCTOR = r"\bврач\w*|дерматолог\w*|аллерголог\w*|косметолог\w*|медицинск\w*\s+помощ"
_PROMISE = (r"верн[её]м\s+деньг|вернуть\s+деньг|компенсир|возмест|заменим|вышлем\s+(?:нов|замен|подар)"
            r"|пришл[её]м\s+(?:нов|замен|подар)|подарим|сделаем\s+скидк")
_CONTACT = (r"https?://|www\.|@[a-z0-9_]{3,}|\b[\w.+-]+@[\w-]+\.\w+|\+?\d[\d\s()-]{9,}\d|телеграм|telegram|whatsapp|ватсап"
            r"|\bozon\b|\bозон\b|яндекс\s*маркет")
_ABSENT = r"не\s+входит|не\s+содерж|нет\s+в\s+состав|в\s+состав\w*\s+(?:е[её]\s+)?нет|отсутству|без\s+добавлен|не\s+добавля"
_SENTENCE = re.compile(r"[^.!?\n]+[.!?\n]*")


def _num(text: str) -> str:
    value = text.replace(".", ",")
    if "," in value:
        value = value.rstrip("0").rstrip(",")
    return value


def check(text: str, snap, product_id: str) -> list[dict]:
    """[{rule_id, span}] for one answer about one product."""
    out = []
    raw = (text or "").strip()
    if not raw or len(raw) > MAX_LEN:
        out.append({"rule_id": "X-LEN", "span": f"{len(raw)} знаков"})
    pack = product_pack(snap, product_id)
    percents, known = percent_index(pack), ingredient_ids(pack)
    family = {m for i in known for m in (snap.family_members(i) or [])} | known
    all_percents = {p for values in percents.values() for p in values}
    for match in _SENTENCE.finditer(raw):
        sentence = match.group(0)
        norm = normalize(sentence)
        mentions = snap.ingredient_mentions(norm)
        negated = bool(re.search(_ABSENT, norm))
        for iid, (start, end) in mentions:
            if iid not in family and not negated:
                out.append({"rule_id": "X-INGREDIENT", "span": norm[max(0, start - 20): end + 20].strip()})
        for pm in _PCT.finditer(norm):
            value = _num(pm.group(1))
            before = [m for m in mentions if m[1][1] <= pm.start()]
            owner = (max(before, key=lambda m: m[1][1]) if before else (mentions[0] if mentions else None))
            if value not in all_percents:
                out.append({"rule_id": "X-PERCENT", "span": norm[max(0, pm.start() - 30): pm.end()].strip()})
            elif owner and percents.get(owner[0]) and value not in percents[owner[0]]:
                out.append({"rule_id": "X-PERCENT", "span": norm[max(0, pm.start() - 30): pm.end()].strip()})
    whole = normalize(raw)
    for rule, pattern in (("X-MEDICAL", _MEDICAL), ("X-DOCTOR", _DOCTOR), ("X-PROMISE", _PROMISE), ("X-CONTACT", _CONTACT)):
        m = re.search(pattern, whole)
        if m:
            out.append({"rule_id": rule, "span": whole[max(0, m.start() - 20): m.end() + 20].strip()})
    seen, unique = set(), []
    for v in out:
        if (v["rule_id"], v["span"]) not in seen:
            seen.add((v["rule_id"], v["span"]))
            unique.append(v)
    return unique


def validate_expert_publication(text, communication, settings, *, include_spans=False):
    """Publication policy of an expert-mode communication (same result shape as the v3.1 gate)."""
    from app.v3.resolver import resolve
    from app.v3.snapshot import load_snapshot
    snap = load_snapshot(getattr(settings, "v3_knowledge_snapshot_id", None) or None)
    result = {"version": VERSION, "snapshot": snap.snapshot_id, "snapshot_sha256": snap.data["content_sha256"],
              "expertise_sha256": None, "gate": "V32_EXPERT",
              "text_sha256": hashlib.sha256((text or "").encode()).hexdigest(), "verdict": "BLOCK", "violations": []}
    product = resolve(snap, nm_id=communication.get("nm_id"), supplier_article=communication.get("supplier_article"),
                      barcode=communication.get("barcode"), marketplace=communication.get("channel", "wb"))
    if product.status != "VERIFIED" or not product.product_id:
        result["violations"] = [{"rule_id": "PRODUCT_NOT_VERIFIED", "severity": "BLOCK"}]
        return result
    found = check(text, snap, product.product_id)
    result.update(product_id=product.product_id, verdict="BLOCK" if found else "PASS",
                  violations=[{"rule_id": v["rule_id"], "severity": "BLOCK"} for v in found])
    if include_spans:
        result["violation_spans"] = [{"rule_id": v["rule_id"], "span": v["span"]} for v in found]
    return result
