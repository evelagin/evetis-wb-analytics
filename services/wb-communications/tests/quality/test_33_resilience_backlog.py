"""3.3 (owner decision 18.12.2026): a tap that wrote nothing never strands a card; a WB moderation
rejection is reported; one WB or Telegram outage never costs a whole poll or a tap; ratings without
words still waiting from before auto-publication are answered by the same verified publisher."""
from datetime import datetime, timedelta, timezone

import httpx
import pytest

from app.domain.exceptions import WBApiError
from app.services import repository as repo_mod
from app.services.pipeline import run_poll
from tests.conftest import make_deps
from tests.quality.test_32_expert_mode import ExpertAI, GOOD, deps, negative
from tests.quality.test_r2_operator_draft import doc_of, last_trace, tap
from tests.quality.test_r24a1_completeness import rating_only


def _down(*_a, **_k):
    raise WBApiError("WB connect timeout", status_code=None)


def ago(hours):
    return (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()


# --- 1. a tap that wrote nothing -------------------------------------------------------------------------
def test_precheck_failure_returns_the_card_with_buttons_and_nothing_is_sent():
    d = deps([negative()], ExpertAI(GOOD), wb_feedback_fast_publish_enabled=True)
    run_poll(d)
    doc_id, doc = doc_of(d)
    real = d.wb.get_feedback
    d.wb.get_feedback = _down
    assert tap(d, f"pub:{doc_id}:{doc['generation_number']}")["status"] == "not_written"
    after = d.repo.get(doc_id)
    assert after["status"] == "pending_approval" and after["lock_token"] is None and d.wb.published == []
    text, markup = d.telegram.edits[-1][1], d.telegram.edit_markups[-1][1]
    assert "ничего не отправлено" in text and any(b["callback_data"].startswith("pub:")
                                                   for row in markup["inline_keyboard"] for b in row)
    assert last_trace(d)["write_attempted"] is False
    d.wb.get_feedback = real                                              # WB is back: the same tap works
    assert tap(d, f"pub:{doc_id}:{doc['generation_number']}")["status"] == "publish_accepted"
    assert len(d.wb.published) == 1


def _stranded(d, *, intent=False):
    """A card left «not confirmed» by the 3.2 code: publish_unknown with no write."""
    run_poll(d)
    doc_id, doc = doc_of(d)
    d.repo.docs[doc_id].update(status="publish_unknown", feedback_write_intent=intent, lock_token=None,
                               publish_trace=[{"phase": "publish", "write": "not_attempted", "write_attempted": False}])
    return doc_id


def test_stranded_card_from_before_gets_its_buttons_back_on_the_next_poll():
    d = deps([negative()], ExpertAI(GOOD))
    doc_id = _stranded(d)
    summary = run_poll(d)
    assert summary["feedback_verification"]["released_unwritten"] == 1
    assert d.repo.get(doc_id)["status"] == "pending_approval" and d.wb.published == []
    assert "ничего не отправлено" in d.telegram.edits[-1][1]


def test_a_card_that_may_have_been_written_is_never_released():
    d = deps([negative()], ExpertAI(GOOD))
    doc_id = _stranded(d, intent=True)
    run_poll(d)
    assert d.repo.get(doc_id)["status"] == "publish_unknown" and d.wb.published == []


def test_stranded_card_already_answered_on_wb_is_closed_not_released():
    d = deps([negative()], ExpertAI(GOOD))
    doc_id = _stranded(d)
    d.wb.feedback_answers[d.repo.get(doc_id)["source_id"]] = "Ответ из кабинета"
    run_poll(d)
    assert d.repo.get(doc_id)["status"] == "answered_externally"


# --- 2. WB moderation rejected the answer ----------------------------------------------------------------
def test_rejected_answer_is_reported_once_and_closes_when_fixed_in_the_cabinet():
    d = deps([negative()], ExpertAI(GOOD), wb_feedback_fast_publish_enabled=True)
    run_poll(d)
    doc_id, doc = doc_of(d)
    tap(d, f"pub:{doc_id}:{doc['generation_number']}")
    source = d.repo.get(doc_id)["source_id"]
    real = d.wb.get_feedback

    def rejected(fid, **k):
        data = real(fid, **k)
        if fid == source and data.get("answer"):
            data["answer"] = {**data["answer"], "state": "rejectedAntispam"}
        return data
    d.wb.get_feedback = rejected
    sent = len(d.telegram.sent)
    summary = run_poll(d)
    assert summary["feedback_verification"]["rejected_alerts"] == 1
    alert = d.telegram.sent[sent][1]
    assert "Wildberries отклонил ответ модерацией" in alert and "rejectedAntispam" in alert
    after = d.repo.get(doc_id)
    assert after["status"] == "publish_accepted" and after["wb_answer_rejected_state"] == "rejectedAntispam"
    run_poll(d)
    assert len([m for m in d.telegram.sent if "отклонил ответ модерацией" in m[1]]) == 1   # once
    d.wb.get_feedback = real
    d.wb.feedback_answers[source] = "Исправленный в кабинете ответ"
    run_poll(d)
    assert d.repo.get(doc_id)["status"] == "answered_externally"


# --- 3. one outage never costs the whole poll ------------------------------------------------------------
def test_unanswered_feed_outage_does_not_stop_the_rest_of_the_poll():
    d = deps([negative()], ExpertAI(GOOD), wb_rating_only_ingest_enabled=True)
    d.wb.answered_feedbacks = [rating_only("RO1")]
    d.wb.iter_unanswered_feedbacks = _down
    summary = run_poll(d)
    assert summary["feed_error"] == "WBApiError" and summary["errors"] == 1
    assert summary["rating_only"]["processed"] == 1                         # the other steps ran
    assert d.repo.get_poll_health()["status"] == "errors"


def test_questions_outage_does_not_stop_the_poll():
    d = make_deps([], wb_questions_enabled=True)
    d.wb.iter_unanswered_questions = _down
    summary = run_poll(d)
    assert summary["questions"]["errors"] == 1 and summary["questions"]["error_class"] == "WBApiError"


def test_network_clients_fail_a_dead_connection_fast():
    from app.config import Settings
    from app.services.telegram_client import TelegramClient
    from app.services.wb_client import WBClient
    wb, tg = WBClient(Settings(), "t")._client.timeout, TelegramClient("t")._client.timeout
    assert wb.connect == 5.0 and wb.read == 20.0 and tg.connect == 5.0 and tg.read == 15.0


@pytest.mark.parametrize("attempts,minutes,expected", [(4, 0, False), (5, 1, False), (5, 16, True), (60, 0, True)])
def test_a_tap_is_not_given_up_inside_a_short_telegram_outage(attempts, minutes, expected):
    rec = {"attempts": attempts, "received_at": (datetime.now(timezone.utc) - timedelta(minutes=minutes)).isoformat()}
    assert repo_mod._give_up(rec) is expected


def test_webhook_redeliveries_within_minutes_still_get_processed():
    repo = repo_mod.MemoryRepository()
    assert repo.begin_update(1) == "new"
    for _ in range(6):
        repo.release_update(1)
        assert repo.begin_update(1) == "new"                              # not «giveup» after 5 quick failures


# --- 4. ratings without words still waiting from before ---------------------------------------------------
def backlog_deps(n=3, **extra):
    d = deps([], ExpertAI(GOOD), wb_rating_only_ingest_enabled=True, **extra)
    d.wb.answered_feedbacks = [rating_only(f"OLD{i}", hours_ago=2 + i) for i in range(n)]
    run_poll(d)                                                           # cards created, auto-publish off
    for i, (cid, doc) in enumerate(sorted(d.repo.docs.items(), key=lambda x: x[1]["source_id"])):
        doc["first_seen_at"] = ago(24 * (10 - i))                         # OLD0 is the oldest
    assert all(doc["status"] == "pending_approval" for doc in d.repo.docs.values())
    d.settings.wb_rating_only_auto_publish_enabled = True
    d.settings.wb_rating_only_backlog_enabled = True
    return d


def test_backlog_is_answered_oldest_first_within_the_cap():
    d = backlog_deps(3, wb_rating_only_auto_publish_max_per_poll=2)
    summary = run_poll(d)
    assert summary["backlog_auto_published"] == 2 and summary["auto_published"] == 2
    assert sorted(fid for fid, _ in d.wb.published) == ["OLD0", "OLD1"]
    assert last_trace(d)["actor"]["action"] == "auto_publish_rating_only"
    assert run_poll(d)["backlog_auto_published"] == 1 and len(d.wb.published) == 3


def test_backlog_skips_what_wb_already_answered_or_what_changed():
    d = backlog_deps(3)
    d.wb.feedback_answers["OLD0"] = "Ответ из кабинета"
    d.wb.answered_feedbacks[1]["childFeedbackId"] = "NEW"                # the buyer rewrote OLD1
    d.wb.answered_feedbacks[2]["text"] = "Теперь с текстом"
    run_poll(d)
    assert d.wb.published == []


def test_backlog_rechecks_the_answer_with_the_current_policy():
    d = backlog_deps(1)
    cid = next(iter(d.repo.docs))
    d.publication_validator = lambda text, doc, settings, **k: {"verdict": "BLOCK", "violations": [{"rule_id": "V-CLAIM"}]}
    run_poll(d)
    assert d.wb.published == [] and d.repo.get(cid)["publication_preflight"]["verdict"] == "BLOCK"


def test_backlog_flag_off_leaves_old_cards_alone():
    d = backlog_deps(2)
    d.settings.wb_rating_only_backlog_enabled = False
    assert "backlog_auto_published" not in run_poll(d) and d.wb.published == []


def test_auto_publication_edits_each_card_once():
    d = backlog_deps(3)
    edits = len(d.telegram.edits)
    run_poll(d)
    assert len(d.wb.published) == 3 and len(d.telegram.edits) - edits == 3
    assert all("Автоответ на оценку" in text for _, text in d.telegram.edits[edits:])


def test_operator_publication_still_updates_the_card():
    d = deps([negative()], ExpertAI(GOOD), wb_feedback_fast_publish_enabled=True)
    run_poll(d)
    doc_id, doc = doc_of(d)
    tap(d, f"pub:{doc_id}:{doc['generation_number']}")
    assert "Отправлено в Wildberries" in d.telegram.edits[-1][1]
