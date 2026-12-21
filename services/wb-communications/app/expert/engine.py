"""Expert-mode orchestration: who gets an expert draft, one generation, one repair, the draft record.

Not eligible (the previous route applies, a human writes): product not verified; an emergency
or special safety event (breathing, swelling, eye, ingestion, burn/blisters — SAFETY_ESCALATION);
legal threats, counterfeit accusations, authenticity and regulatory questions; a rating without
words (its own short path, auto-publishable).
"""
from __future__ import annotations

import hashlib
import re
import time
from datetime import datetime, timezone

from app.expert import VERSION, generator, policy
from app.expert.knowledge import playbook, product_pack

SKIN_REACTION = "SKIN_REACTION"
SKIN_REACTION_SEVERE = "SKIN_REACTION_SEVERE"
_SEVERE_CONTEXT = r"леч(?:усь|ила|ил|ение|имся)|втор\w+\s+недел|трет\w+\s+недел|уже\s+недел|месяц|изуродов|шрам|рубц|к\s+врач|дерматолог"


def has_words(msg: dict) -> bool:
    return any(str(msg.get(k) or "").strip() for k in ("text", "pros", "cons")) or bool(msg.get("tags"))


def eligibility(msg: dict, snap):
    """(eligible, resolution, classification, hard_plan, reason)."""
    from app.v3 import classifier, planner, resolver
    from app.v3.safety import moderate_discomfort
    from app.v3.text import customer_text
    is_question = (msg.get("entity_type") or "review") == "question"
    if not is_question and not has_words(msg):
        return False, None, None, None, "RATING_ONLY"
    res = resolver.resolve(snap, nm_id=msg.get("nm_id"), supplier_article=msg.get("supplier_article"),
                           barcode=msg.get("barcode"), marketplace=msg.get("channel") or msg.get("marketplace") or "WB")
    if res.status != "VERIFIED" or not res.product_id:
        return False, res, None, None, "PRODUCT_NOT_VERIFIED"
    cls = classifier.classify_rules(msg, snap)
    hard = planner.plan(snap, res, cls, msg)
    if hard.strategy == "HUMAN_REVIEW" and hard.failure_code == "HUMAN_REVIEW_DOMAIN":
        return False, res, cls, hard, "HUMAN_REVIEW_DOMAIN"
    if hard.strategy == "HUMAN_REVIEW" and hard.failure_code == "SAFETY_ESCALATION":
        uncertain_only = cls.safety and cls.safety.reasons == ["SAFETY_EVENT_UNCERTAIN"]
        if not uncertain_only and not moderate_discomfort(customer_text(msg), cls.safety):
            return False, res, cls, hard, "SAFETY_ESCALATION"
    return True, res, cls, hard, None


def situation(msg: dict, cls, hard) -> dict:
    from app.response_quality.core import aspects_of
    from app.v3.text import customer_text, normalize
    safety = cls.safety
    reaction = None
    if safety and safety.route:
        text = normalize(customer_text(msg))
        severe = safety.route == "S2" or bool(re.search(_SEVERE_CONTEXT, text))
        reaction = {"reported": [e.type for e in safety.events if e.active or e.temporal_state == "resolved"],
                    "severity": "persistent_or_severe" if severe else ("resolved" if safety.route == "S1R" else "mild")}
    return {"detected": sorted(set(cls.codes)), "customer_points": [a.key for a in aspects_of(msg)],
            "is_question": bool(cls.is_question), "skin_reaction": reaction,
            "service_case": hard.strategy == "SERVICE"}


def draft(msg: dict, snap, openai_client) -> dict | None:
    """The expert draft record for the operator card, or None when the message is not eligible."""
    ok, res, cls, hard, _reason = eligibility(msg, snap)
    if not ok:
        return None
    from app.v3.llm import V3LLM
    t0 = time.monotonic()
    llm = V3LLM(openai_client, generator_max_tokens=2500)
    sit = situation(msg, cls, hard)
    body = generator.payload(msg, product_pack(snap, res.product_id), playbook(), sit)
    text, unknowns, model, _ = generator.generate(llm, body)
    found = policy.check(text, snap, res.product_id)
    calls = 1
    if found:
        try:  # one repair pass; whatever remains becomes a note on the card
            text2, unknowns2, model, _ = generator.generate(llm, body, previous=text, violations=found)
            calls += 1
            found2 = policy.check(text2, snap, res.product_id)
            if len(found2) < len(found):
                text, unknowns, found = text2, unknowns2, found2
        except Exception:  # noqa: BLE001 — the first candidate stands
            pass
    if not text.strip():
        return None
    reaction = sit["skin_reaction"]
    attention = None
    if reaction:
        attention = SKIN_REACTION_SEVERE if reaction["severity"] == "persistent_or_severe" else SKIN_REACTION
    return {"status": "READY", "text": text, "text_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "route": "EXPERT", "hard_verdict": "BLOCK" if found else "PASS", "quality_verdict": None,
            "version": VERSION, "engine": "v32", "model": model, "llm_calls": calls, "attention": attention,
            "human_reason": None, "restriction": None, "unknowns": unknowns,
            "findings": [v["rule_id"] for v in found],
            "understanding": {"situation": sit, "product_id": res.product_id},
            "latency_ms": int((time.monotonic() - t0) * 1000),
            "created_at": datetime.now(timezone.utc).isoformat()}
