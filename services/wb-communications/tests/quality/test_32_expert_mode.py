"""3.2 expert mode (owner decisions 13.12.2026): reviews with words and questions get a full GPT
draft grounded in the factory documents; findings are notes, not a wall; ratings without words
are published automatically; an accepted WB write no longer holds the Telegram tap."""
import json

import pytest

from app.expert import engine, policy
from app.expert.knowledge import percent_index, playbook, product_pack
from app.services.pipeline import auto_publish_eligible, run_poll
from app.services.wb_completeness import status_text
from app.v3.snapshot import load_snapshot
from tests.conftest import make_deps
from tests.quality.test_r2_operator_draft import FixedV2, buttons, doc_of, fb, last_trace, tap
from tests.quality.test_r21_primary_operator import edit
from tests.quality.test_r23_owner_authority import OWNER, OPERATOR, cb
from tests.quality.test_r24a1_completeness import rating_only

SNAP = load_snapshot()
ACNE_CREAM, CHERRY, TONIC = "438775617", "593111986", "535581675"
GOOD = ("Ирина, здравствуйте! Нам жаль, что крем не оправдал ожиданий. Крем Anti-Acne содержит ниацинамид 6% и "
        "салициловую кислоту 2,25%; ощущение прохлады может давать экстракт мяты полевой. Спасибо за отзыв!")
BAD_PERCENT = GOOD.replace("ниацинамид 6%", "ниацинамид 10%")
RATING_TEXT = "Спасибо за высокую оценку! Рады, что Вы выбрали EVETIS."


class ExpertAI(FixedV2):
    """structured(): the expert generator gets `answers` in order, the 3.1 renderer a rating thanks."""
    def __init__(self, *answers, unknowns=(), fail=False):
        super().__init__()
        self.answers, self.unknowns, self.fail, self.calls = list(answers), list(unknowns), fail, []

    def structured(self, system, user, name, schema, *, max_output_tokens=1500):
        self.calls.append((name, json.loads(user)))
        if name == "evetis_expert_answer":
            if self.fail:
                raise RuntimeError("openai down")
            text = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
            return {"text": text, "unknowns": self.unknowns}, {}, 5, "fake-gpt"
        return {"text": RATING_TEXT}, {}, 5, "fake-gpt"

    def expert_calls(self):
        return [body for name, body in self.calls if name == "evetis_expert_answer"]


def deps(feedbacks, ai, **extra):
    extra.setdefault("v32_expert_enabled", True)
    d = make_deps(list(feedbacks), openai=ai, v31_only_operator_enabled=True, v31_owner_override_enabled=True,
                  telegram_allowed_user_ids={str(OWNER), str(OPERATOR)}, **extra)
    d.settings.v31_owner_override_user_ids = {str(OWNER)}
    d.publication_validator = None
    return d


def negative(text="Вообще никакого эффекта, а крем для лица как будто с ментолом. Странные ощущения.", nm=ACNE_CREAM, rating=1):
    return fb(text=text, nm=int(nm), rating=rating)


# --- knowledge pack: factory documents only ------------------------------------------------------------
def test_pack_carries_factory_recipe_with_percentages():
    pack = product_pack(SNAP, "EVT-FC-ACNE-50")
    idx = percent_index(pack)
    assert idx["niacinamide"] == {"6"} and idx["salicylic_acid"] == {"2,25"}
    facts = pack["items"][0]["facts"]
    assert facts["срок годности"] and facts["объём"] == "50 мл"
    assert "pH" not in facts and not any("импорт" in k for k in facts)        # conflicting facts stay out
    described = " ".join(pack["items"][0]["manufacturer_description"]).lower()
    assert "воспален" not in described and "регулирует выработку себума" not in described   # medical/prohibited claims out


def test_set_pack_is_its_components_and_playbook_has_owner_positions():
    pack = product_pack(SNAP, "EVT-SET-4PC-ACNE")
    assert pack["is_set"] and len(pack["items"]) == 4
    ids = {p["id"] for p in playbook()["positions"]}
    assert {"shelf_life_short", "transit_or_packaging", "no_effect", "skin_reaction", "assortment"} <= ids
    assert any("врач" in rule for rule in playbook()["never"])


# --- grounding checks ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("text,product,rules", [
    (GOOD, "EVT-FC-ACNE-50", set()),
    (BAD_PERCENT, "EVT-FC-ACNE-50", {"X-PERCENT"}),
    ("В составе салициловая кислота 6%.", "EVT-FC-ACNE-50", {"X-PERCENT"}),           # 6% belongs to niacinamide
    ("В составе крема есть мочевина и глицерин.", "EVT-HC-CHERRY-300", {"X-INGREDIENT"}),
    ("Мочевина в состав крема не входит, а глицерин есть.", "EVT-HC-CHERRY-300", set()),
    ("Крем лечит акне.", "EVT-FC-ACNE-50", {"X-MEDICAL"}),
    ("Рекомендуем обратиться к дерматологу.", "EVT-FC-ACNE-50", {"X-DOCTOR"}),
    ("Мы вернём деньги и вышлем новый крем.", "EVT-FC-ACNE-50", {"X-PROMISE"}),
    ("Напишите нам в телеграм @evetis_care.", "EVT-FC-ACNE-50", {"X-CONTACT"}),
    ("", "EVT-FC-ACNE-50", {"X-LEN"}),
    ("а" * 1001, "EVT-FC-ACNE-50", {"X-LEN"}),
])
def test_grounding_rules(text, product, rules):
    assert {v["rule_id"] for v in policy.check(text, SNAP, product)} == rules


# --- eligibility -----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("msg,expected", [
    ({"entity_type": "question", "nm_id": TONIC, "text": "Тоник нужно смывать?"}, None),
    ({"entity_type": "review", "nm_id": ACNE_CREAM, "text": "Нет эффекта", "rating": 2}, None),
    ({"entity_type": "review", "nm_id": ACNE_CREAM, "text": "", "rating": 5}, "RATING_ONLY"),
    ({"entity_type": "review", "nm_id": "999000321", "text": "Плохо", "rating": 1}, "PRODUCT_NOT_VERIFIED"),
    ({"entity_type": "review", "nm_id": ACNE_CREAM, "text": "После крема стало трудно дышать", "rating": 1}, "SAFETY_ESCALATION"),
    ({"entity_type": "review", "nm_id": ACNE_CREAM, "text": "Подделка! Подам в суд.", "rating": 1}, "HUMAN_REVIEW_DOMAIN"),
    ({"entity_type": "review", "nm_id": ACNE_CREAM, "text": "После крема лицо обсыпало прыщами", "rating": 1}, None),
])
def test_who_gets_an_expert_draft(msg, expected):
    msg = {"pros": "", "cons": "", "tags": [], "buyer_name": "Анна", **msg}
    assert engine.eligibility(msg, SNAP)[4] == expected


# --- the operator card and publication --------------------------------------------------------------------
def test_negative_review_gets_a_grounded_expert_draft_and_publishes_with_one_tap():
    ai = ExpertAI(GOOD)
    d = deps([negative()], ai)
    run_poll(d)
    doc_id, doc = doc_of(d)
    draft = doc["v31_draft"]
    assert doc["expert_mode"] is True and draft["engine"] == "v32" and draft["findings"] == [] and draft["llm_calls"] == 1
    assert doc["final_answer"] == GOOD and doc["publication_preflight"]["mode"] == "v32_expert"
    assert doc["publication_preflight"]["verdict"] == "PASS"            # 2,25 % is in the factory recipe
    card = d.telegram.sent[0][1]
    assert "Экспертный ответ 3.2" in card and "2,25%" in card and "Проверьте перед публикацией" not in card
    body = ai.expert_calls()[0]
    assert body["product"]["items"][0]["composition_factory_recipe"] and body["playbook"]["positions"]
    assert tap(d, f"pub:{doc_id}:{doc['generation_number']}")["status"] == "published"
    assert [t for _, t in d.wb.published] == [GOOD] and last_trace(d)["publication_mode"] == "v32_expert"


def test_question_that_was_a_blank_card_now_has_an_answer(monkeypatch):
    import app.services.pipeline as pl
    monkeypatch.setattr(pl.time, "sleep", lambda *_: None)
    answer = "Здравствуйте! Нет, тоник смывать не нужно: наносите его на очищенную кожу перед сывороткой или кремом."
    q = {"id": "Q1", "createdDate": "2026-11-30T12:00:00Z", "text": "Здравствуйте! Тоник нужно смывать?",
         "productDetails": {"productName": "Тоник", "supplierArticle": TONIC, "nmId": int(TONIC), "imtId": 1,
                            "brandName": "EVETIS"}}
    d = make_deps(feedbacks=[], questions=[q], wb_questions_enabled=True, wb_question_publish_enabled=True,
                  openai=ExpertAI(answer), v31_only_operator_enabled=True, v32_expert_enabled=True)
    d.publication_validator = None
    run_poll(d)
    doc = next(iter(d.repo.docs.values()))
    assert doc["v31_draft"]["engine"] == "v32" and doc["final_answer"] == answer and doc["status"] == "pending_approval"


def test_wrong_percent_is_repaired_once():
    ai = ExpertAI(BAD_PERCENT, GOOD)
    d = deps([negative()], ai)
    run_poll(d)
    draft = doc_of(d)[1]["v31_draft"]
    assert draft["llm_calls"] == 2 and draft["findings"] == [] and draft["text"] == GOOD
    repair = ai.expert_calls()[1]
    assert repair["previous_answer"] == BAD_PERCENT and repair["violations"][0]["rule_id"] == "X-PERCENT"


def test_unrepaired_finding_is_a_note_not_a_wall_and_the_owner_decides():
    d = deps([negative()], ExpertAI(BAD_PERCENT))
    run_poll(d)
    doc_id, doc = doc_of(d)
    assert doc["v31_draft"]["findings"] == ["X-PERCENT"] and doc["final_answer"] == BAD_PERCENT   # the draft is kept
    card = d.telegram.sent[0][1]
    assert "Проверьте перед публикацией" in card and "процент, которого нет в заводской рецептуре" in card
    assert cb(d, f"pub:{doc_id}:{doc['generation_number']}", 30)["status"] == "policy_blocked"
    assert d.wb.published == []
    as_is = [c for c in buttons(d, d.telegram.edit_markups[-1][1]) if c.startswith("pa:")]
    assert as_is and cb(d, as_is[0], 31)["status"] == "published"
    assert last_trace(d)["owner_override"]["override"] is True and last_trace(d)["policy"]["verdict"] == "BLOCK"


def test_operator_text_in_the_owner_style_passes_the_expert_policy():
    d = deps([negative()], ExpertAI(GOOD))
    run_poll(d)
    manual = "Ирина, здравствуйте! В составе крема ниацинамид 6% и масло чайного дерева. Спасибо за отзыв!"
    doc = edit(d, manual, n=20)
    doc_id = doc_of(d)[0]
    assert cb(d, f"pub:{doc_id}:{doc['generation_number']}", 30)["status"] == "published"
    assert last_trace(d)["publication_mode"] == "v32_expert" and "owner_override" not in last_trace(d)


def test_severe_skin_complaint_gets_a_draft_with_a_strong_badge():
    text = "Изуродовала себе все лицо. За 29 лет первый раз так высыпало. Лечусь уже вторую неделю."
    reply = "Владлена, здравствуйте! Нам искренне жаль. При выраженных высыпаниях рекомендуем приостановить использование."
    ai = ExpertAI(reply)
    d = deps([negative(text)], ai)
    run_poll(d)
    draft = doc_of(d)[1]["v31_draft"]
    assert draft["attention"] == "SKIN_REACTION_SEVERE" and "Серьёзная жалоба на реакцию кожи" in d.telegram.sent[0][1]
    assert ai.expert_calls()[0]["situation"]["skin_reaction"]["severity"] == "persistent_or_severe"


def test_unknowns_are_shown_to_the_operator():
    d = deps([negative("Когда будет новая партия? Пришёл с истёкшим сроком.")],
             ExpertAI("Ольга, здравствуйте! Нам очень жаль. Информацию о поступлении уточним.",
                      unknowns=["Срок поступления новой партии"]))
    run_poll(d)
    assert "Нет в документах — проверьте или допишите:</b> Срок поступления новой партии" in d.telegram.sent[0][1]


def test_emergency_stays_with_a_human_and_no_expert_call():
    ai = ExpertAI(GOOD)
    d = deps([negative("После крема стало трудно дышать и опухли губы")], ai)
    run_poll(d)
    doc = doc_of(d)[1]
    assert ai.expert_calls() == [] and doc["expert_mode"] is False
    assert doc["v31_draft"]["restriction"] == "SERIOUS_SAFETY" and doc["v31_draft"]["text"] is None


def test_expert_failure_falls_back_to_the_previous_path():
    d = deps([negative("Крем не понравился, слишком жирный.", rating=2)], ExpertAI(GOOD, fail=True))
    run_poll(d)
    doc = doc_of(d)[1]
    assert doc["expert_mode"] is False and doc["v31_draft"].get("engine") != "v32" and len(d.telegram.sent) == 1


def test_flag_off_is_the_previous_behaviour():
    ai = ExpertAI(GOOD)
    d = deps([negative("Крем не понравился, слишком жирный.", rating=2)], ai, v32_expert_enabled=False)
    run_poll(d)
    assert ai.expert_calls() == [] and "expert_mode" not in doc_of(d)[1]


# --- auto-publication of ratings without words ---------------------------------------------------------
def auto_deps(feedbacks=(), answered=(), **extra):
    extra.setdefault("wb_rating_only_auto_publish_enabled", True)
    d = deps(feedbacks, ExpertAI(GOOD), wb_rating_only_ingest_enabled=True, **extra)
    d.wb.answered_feedbacks = list(answered)
    return d


def test_rating_without_words_is_published_without_a_tap():
    d = auto_deps(answered=[rating_only("RO1")])
    summary = run_poll(d)
    doc = next(iter(d.repo.docs.values()))
    assert summary["auto_published"] == 1 and doc["status"] == "published" and doc["auto_publish"]["result"] == "published"
    assert len(d.wb.published) == 1 and d.wb.published[0][0] == "RO1"
    assert last_trace(d)["actor"] == {"user_id": "auto", "role": "SYSTEM", "source": "auto_publish",
                                      "action": "auto_publish_rating_only"}
    assert "Автоответ на оценку 5★ без текста" in d.telegram.edits[-1][1] and d.telegram.edit_markups[-1][1] is None
    assert run_poll(d)["auto_published"] == 0 and len(d.wb.published) == 1          # never twice
    assert "Опубликовано автоматически (оценки без текста): " not in status_text(d)    # second poll published none


@pytest.mark.parametrize("change", [
    {"rating": 3}, {"text": "Хороший крем"}, {"bables": ["Хорошо пахнет"]}, {"wb_parent_feedback_id": "OLD"},
    {"status": "policy_blocked"}, {"expert_mode": True},
])
def test_everything_else_waits_for_a_human(change):
    d = auto_deps(answered=[rating_only("RO1")], wb_rating_only_auto_publish_enabled=False)
    run_poll(d)
    doc = next(iter(d.repo.docs.values()))
    d.settings.wb_rating_only_auto_publish_enabled = True
    assert auto_publish_eligible(d, doc) is True
    assert auto_publish_eligible(d, {**doc, **change}) is False


def test_auto_publish_needs_a_passing_strict_policy_and_respects_the_cap_and_the_flag():
    d = auto_deps(answered=[rating_only(f"RO{i}", hours_ago=1 + i) for i in range(4)],
                  wb_rating_only_auto_publish_max_per_poll=2)
    assert run_poll(d)["auto_published"] == 2 and len(d.wb.published) == 2
    statuses = sorted(doc["status"] for doc in d.repo.docs.values())
    assert statuses == ["pending_approval", "pending_approval", "published", "published"]
    off = auto_deps(answered=[rating_only("RO1")], wb_rating_only_auto_publish_enabled=False)
    assert "auto_published" not in run_poll(off) and off.wb.published == []
    blocked = auto_deps(answered=[rating_only("RO1")])
    doc_ok = {"entity_type": "review", "status": "pending_approval", "rating": 5}
    assert auto_publish_eligible(blocked, doc_ok) is False                # no draft, no preflight → never


def test_text_reviews_and_questions_are_never_auto_published():
    d = auto_deps(feedbacks=[negative(), fb(text="Очень хороший крем для рук.", rating=5)])
    assert run_poll(d)["auto_published"] == 0 and d.wb.published == []
    assert all(doc["status"] == "pending_approval" for doc in d.repo.docs.values())


# --- fast publication ---------------------------------------------------------------------------------------
def test_accepted_write_does_not_hold_the_tap_and_the_next_poll_confirms():
    d = deps([negative()], ExpertAI(GOOD), wb_feedback_fast_publish_enabled=True)
    run_poll(d)
    doc_id, doc = doc_of(d)
    reads = d.wb.get_feedback_calls
    assert tap(d, f"pub:{doc_id}:{doc['generation_number']}")["status"] == "publish_accepted"
    assert d.wb.get_feedback_calls - reads == 1                       # only the read-before-write
    trace = last_trace(d)
    assert trace["write"] == "accepted" and trace["verification_result"] == "deferred_to_poll"
    assert "Отправлено в Wildberries" in d.telegram.edits[-1][1] and "подтверждение придёт автоматически" in d.telegram.edits[-1][1]
    assert tap(d, f"pub:{doc_id}:{doc['generation_number']}")["status"] != "publish_accepted" and len(d.wb.published) == 1
    run_poll(d)                                                           # reconcile proves the publication
    assert d.repo.get(doc_id)["status"] == "published" and d.repo.get(doc_id)["verified_at"]


def test_without_the_flag_publication_is_verified_in_the_tap_as_before():
    d = deps([negative()], ExpertAI(GOOD))
    run_poll(d)
    doc_id, doc = doc_of(d)
    assert tap(d, f"pub:{doc_id}:{doc['generation_number']}")["status"] == "published"
