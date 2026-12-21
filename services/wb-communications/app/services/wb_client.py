"""Wildberries Feedbacks API client.

Endpoints used:
  GET   {base}/api/v1/feedbacks?isAnswered=false&take=&skip=&order=dateDesc
  {method} {base}{answer_path}   body {"id": <feedback_id>, "text": <answer>}
  GET   {base}/api/v1/questions?isAnswered=false&...
  PATCH {base}/api/v1/questions  body {"id", "answer": {"text"}, "state": "wbRu"}
  GET   {base}/api/v1/question?id=<question_id>   (post-write verification)

Defaults for the answer call follow the current WB OpenAPI spec: a FIRST answer
to a feedback is `POST /api/v1/feedbacks/answer` (editing a published answer is
PATCH on the same path). Our flow only posts a first answer. The method/path/body
stay configurable in Settings because the exact contract MUST still be confirmed
against the live official Swagger before the first real publish. Reviews /
questions / buyer-chats are three DIFFERENT WB APIs and are never merged.

Auth: WB expects the raw API token in the `Authorization` header (no "Bearer").

Retry policy. Reads: 429, 5xx and transport errors are retried; 401/403 and
other 4xx are NOT. Writes (publish): only 429 and connect-phase failures are
retried; anything that may have reached WB raises ``WBPublishOutcomeUnknown``.
"""
from __future__ import annotations

import hashlib
import json
import threading
import time

import httpx

from app.config import Settings
from app.domain.exceptions import (
    WBApiError,
    WBAuthError,
    WBPublishOutcomeUnknown,
    WBRateLimitError,
    WBServerError,
)
from app.utils.logging import audit_event, get_logger, safe_ref
from app.utils.retry import retry_call

logger = get_logger(__name__)

_RETRY_ON = (WBServerError, httpx.TransportError)  # WBRateLimitError ⊂ WBServerError
# Writes are retried ONLY when WB provably did not process them.
_WRITE_RETRY_ON = (WBRateLimitError, httpx.ConnectError, httpx.ConnectTimeout)


def _body_sha256(body: dict) -> str:
    return hashlib.sha256(
        json.dumps(body, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()


class WBClient:
    def __init__(self, settings: Settings, token: str, client: httpx.Client | None = None):
        self._s = settings
        self._token = token
        # 3.3: a dead connection fails in 5 s (x retries), not 4 x 30 s — the whole poll has 180 s.
        self._client = client or httpx.Client(base_url=settings.wb_api_base_url,
                                              timeout=httpx.Timeout(20.0, connect=5.0))
        self._lock = threading.Lock()
        self._last_call = 0.0

    def _throttle(self) -> None:
        with self._lock:
            wait = self._s.wb_min_interval_seconds - (time.monotonic() - self._last_call)
            if wait > 0:
                time.sleep(wait)
            self._last_call = time.monotonic()

    @property
    def _headers(self) -> dict:
        return {"Authorization": self._token, "Content-Type": "application/json"}

    def _request(self, method: str, url: str, **kwargs) -> httpx.Response:
        self._throttle()
        resp = self._client.request(method, url, headers=self._headers, **kwargs)
        if resp.status_code == 429:
            err = WBRateLimitError("WB rate limit (429)", status_code=429)
            retry_after = resp.headers.get("Retry-After")
            if retry_after:
                try:
                    err.retry_after = float(retry_after)
                except ValueError:
                    pass
            raise err
        if resp.status_code in (401, 403):
            # non-retriable auth failure; never echo the token
            raise WBAuthError("WB auth failed", status_code=resp.status_code)
        if resp.status_code >= 500:
            raise WBServerError("WB server error", status_code=resp.status_code)
        return resp

    def get_unanswered_feedbacks(self, take: int | None = None, skip: int = 0) -> list[dict]:
        take = take or self._s.wb_poll_batch_size
        params = {"isAnswered": "false", "take": take, "skip": skip, "order": "dateDesc"}

        def _do() -> httpx.Response:
            return self._request("GET", self._s.wb_feedbacks_path, params=params)

        resp = retry_call(_do, retries=3, retry_on=_RETRY_ON)
        if resp.status_code >= 400:
            raise WBApiError("WB feedbacks fetch failed", status_code=resp.status_code)
        data = resp.json() or {}
        feedbacks = ((data.get("data") or {}).get("feedbacks")) or []
        return feedbacks

    def get_recent_answered_feedbacks(self, date_from: int, take: int = 100, skip: int = 0) -> list[dict]:
        """R2.4A.1: one page of the ANSWERED feed since ``date_from`` (unix seconds). WB puts
        rating-only reviews here without any seller answer; callers must check the answer."""
        params = {"isAnswered": "true", "take": take, "skip": skip, "order": "dateDesc", "dateFrom": int(date_from)}

        def _do() -> httpx.Response:
            return self._request("GET", self._s.wb_feedbacks_path, params=params)

        resp = retry_call(_do, retries=3, retry_on=_RETRY_ON)
        if resp.status_code >= 400:
            raise WBApiError("WB answered feedbacks fetch failed", status_code=resp.status_code)
        return (((resp.json() or {}).get("data") or {}).get("feedbacks")) or []

    def iter_recent_answered_feedbacks(self, date_from: int, max_items: int = 300) -> list[dict]:
        """Bounded: at most ``max_items`` answered reviews created since ``date_from``."""
        collected: list[dict] = []
        skip, take = 0, 100
        while len(collected) < max_items:
            batch = self.get_recent_answered_feedbacks(date_from, take=take, skip=skip)
            collected.extend(batch)
            if len(batch) < take:
                break
            skip += take
        return collected[:max_items]

    def iter_unanswered_feedbacks(self) -> list[dict]:
        """Paginate through unanswered feedbacks up to max_pages / max_items.

        WB returns `dateDesc`-ordered pages; we walk `skip` until a short page or
        a configured cap. If the cap truncates results, that is logged (never a
        silent cut).
        """
        take = self._s.wb_poll_batch_size
        collected: list[dict] = []
        pages = 0
        skip = 0
        while pages < self._s.wb_max_pages and len(collected) < self._s.wb_max_items:
            batch = self.get_unanswered_feedbacks(take=take, skip=skip)
            pages += 1
            if not batch:
                break
            collected.extend(batch)
            if len(batch) < take:
                break
            skip += take
        if len(collected) > self._s.wb_max_items:
            logger.warning(
                "WB pagination capped: collected=%d capped_to=%d (increase WB_MAX_ITEMS)",
                len(collected), self._s.wb_max_items,
            )
            collected = collected[: self._s.wb_max_items]
        if pages >= self._s.wb_max_pages and len(collected) and len(collected) % take == 0:
            logger.warning("WB pagination hit WB_MAX_PAGES=%d; more may remain", self._s.wb_max_pages)
        logger.info("fetched %d unanswered feedbacks across %d page(s)", len(collected), pages)
        return collected

    def _write_once(self, method: str, path: str, body: dict) -> httpx.Response:
        """Send a publish WRITE without ever blindly repeating it.

        Retried only when WB provably did not process the request: 429 (rate
        limited) and connect-phase failures (the request never left). A read
        timeout, dropped connection or 5xx AFTER sending may mean WB accepted the
        answer, so it becomes ``WBPublishOutcomeUnknown`` and the caller verifies
        by reading state back instead of re-sending (duplicate-answer guard).
        """
        def _do() -> httpx.Response:
            return self._request(method, path, json=body)

        audit = {"mutation_class": f"wb_write:{method.upper()}:{path}", "target_system": "wildberries",
                 "target_ref": safe_ref((body or {}).get("id"))}
        audit_event("mutation_attempt", **audit)
        try:
            resp = retry_call(_do, retries=2, retry_on=_WRITE_RETRY_ON)
        except WBRateLimitError as exc:
            audit_event("mutation_failure", **audit, result="rate_limited", error_class=type(exc).__name__)
            raise  # 429 after retries: provably not processed -> ordinary failure
        except WBServerError as exc:
            audit_event("mutation_failure", **audit, result="outcome_unknown", error_class=type(exc).__name__)
            raise WBPublishOutcomeUnknown(
                "WB publish outcome unknown (server error after send)", status_code=exc.status_code
            ) from exc
        except httpx.TransportError as exc:
            audit_event("mutation_failure", **audit, result="outcome_unknown", error_class=type(exc).__name__)
            raise WBPublishOutcomeUnknown(
                f"WB publish outcome unknown ({type(exc).__name__})"
            ) from exc
        except Exception as exc:
            audit_event("mutation_failure", **audit, result="failed", error_class=type(exc).__name__)
            raise
        audit_event("mutation_success" if resp.status_code < 400 else "mutation_failure", **audit,
                    result="accepted" if resp.status_code < 400 else "rejected", http_status=resp.status_code)
        return resp

    def publish_answer(self, feedback_id: str, text: str) -> dict:
        body = {"id": feedback_id, "text": text}
        resp = self._write_once(self._s.wb_answer_method, self._s.wb_answer_path, body)
        if resp.status_code >= 400:
            raise WBApiError(
                "WB publish rejected", status_code=resp.status_code, body=(resp.text or "")[:300]
            )
        try:
            parsed = resp.json() if resp.content else None
        except ValueError:
            parsed = None
        if isinstance(parsed, dict) and parsed.get("error") is True:
            raise WBApiError("WB feedback rejected (error=true)", status_code=resp.status_code)
        return {"status_code": resp.status_code, "response": parsed,
                "request_sha256": _body_sha256(body)}

    def get_feedback(self, feedback_id: str, *, retries: int = 3, timeout_seconds: float = 5.0) -> dict:
        """Single authoritative GET; reject malformed/error/mismatched responses."""
        resp = retry_call(lambda: self._request("GET", "/api/v1/feedback", params={"id": feedback_id}, timeout=timeout_seconds),
                          retries=retries, retry_on=_RETRY_ON)
        if resp.status_code >= 400:
            raise WBApiError("WB feedback fetch failed", status_code=resp.status_code)
        try:
            body = resp.json()
            data = body.get("data")
            if (body.get("error") is True or not isinstance(data, dict)
                    or str(data.get("id")) != str(feedback_id) or "answer" not in data):
                raise ValueError("invalid feedback")
        except (ValueError, AttributeError) as exc:
            raise WBApiError("WB feedback read cannot be verified", status_code=resp.status_code) from exc
        return data

    # --- questions (separate WB entity/endpoint) ---
    def get_unanswered_questions(self, take: int | None = None, skip: int = 0) -> list[dict]:
        take = take or self._s.wb_poll_batch_size
        params = {"isAnswered": "false", "take": take, "skip": skip, "order": "dateDesc"}

        def _do() -> httpx.Response:
            return self._request("GET", self._s.wb_questions_path, params=params)

        resp = retry_call(_do, retries=3, retry_on=_RETRY_ON)
        if resp.status_code >= 400:
            raise WBApiError("WB questions fetch failed", status_code=resp.status_code)
        data = resp.json() or {}
        questions = ((data.get("data") or {}).get("questions")) or []
        return questions

    def iter_unanswered_questions(self) -> list[dict]:
        """Paginate unanswered questions (dateDesc) up to max_pages / max_items —
        same bounded pagination as feedbacks."""
        take = self._s.wb_poll_batch_size
        collected: list[dict] = []
        pages = 0
        skip = 0
        while pages < self._s.wb_max_pages and len(collected) < self._s.wb_max_items:
            batch = self.get_unanswered_questions(take=take, skip=skip)
            pages += 1
            if not batch:
                break
            collected.extend(batch)
            if len(batch) < take:
                break
            skip += take
        if len(collected) > self._s.wb_max_items:
            logger.warning("WB questions pagination capped to %d", self._s.wb_max_items)
            collected = collected[: self._s.wb_max_items]
        logger.info("fetched %d unanswered questions across %d page(s)", len(collected), pages)
        return collected

    @staticmethod
    def question_answer_body(question_id: str, text: str, state: str) -> dict:
        """Official contract (WB OpenAPI 09-communications, PATCH /api/v1/questions,
        example «AnswerQuestionOrEditAnswer»): the text is NESTED under ``answer``.
        A top-level ``text`` matches none of the ``oneOf`` schemas; WB still answers
        200 {"error": false} but creates no answer — the root cause of the
        2026-09 incident."""
        return {"id": question_id, "answer": {"text": text}, "state": state}

    def publish_question_answer(self, question_id: str, text: str, state: str | None = None) -> dict:
        """PATCH the answer. Returns ``{"status_code", "response", "request_sha256"}``.

        Raises ``WBApiError`` for 4xx or for a 2xx whose body carries ``error: true``
        (WB reports some rejections in-band), and ``WBPublishOutcomeUnknown`` when
        the write may or may not have landed. A 2xx here means ACCEPTED, not
        visible: WB pre-moderates answers, so the caller must verify via
        ``get_question`` before calling it published.
        """
        body = self.question_answer_body(
            question_id, text, state or self._s.wb_question_answer_state
        )
        try:
            resp = self._write_once(
                self._s.wb_question_answer_method, self._s.wb_questions_path, body
            )
        except WBPublishOutcomeUnknown as exc:
            exc.request_sha256 = _body_sha256(body)  # traceable without the text itself
            raise
        excerpt = (resp.text or "")[:300]
        if resp.status_code >= 400:
            raise WBApiError(
                "WB question publish rejected", status_code=resp.status_code, body=excerpt
            )
        try:
            parsed = resp.json() if resp.content else None
        except ValueError:
            parsed = None
        if isinstance(parsed, dict) and parsed.get("error") is True:
            raise WBApiError(
                "WB question publish rejected (error=true)", status_code=resp.status_code,
                body=str(parsed.get("errorText") or "")[:300],
            )
        return {"status_code": resp.status_code, "response": parsed,
                "request_sha256": _body_sha256(body)}

    def get_question(self, question_id: str) -> dict:
        """GET /api/v1/question?id= — the authoritative current state of ONE
        question (``answer`` is null until an answer exists). Read-only, so the
        normal transient retry policy applies."""
        params = {"id": question_id}

        def _do() -> httpx.Response:
            return self._request("GET", self._s.wb_question_path, params=params)

        resp = retry_call(_do, retries=3, retry_on=_RETRY_ON)
        if resp.status_code >= 400:
            raise WBApiError("WB question fetch failed", status_code=resp.status_code)
        data = resp.json() or {}
        return data.get("data") or {}

    def close(self) -> None:
        self._client.close()
