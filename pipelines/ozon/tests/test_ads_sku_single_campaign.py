"""Отчёт рекламы по SKU: одиночная кампания больше не теряется (исправление 2026-12-13).

До исправления партия, где статистика есть у одной кампании, приходила CSV вместо ZIP и молча
пропускалась при статусе OK: с 10.12.2026 так не грузилась кампания 32157919.
"""
from __future__ import annotations

import io
import json
import zipfile

REPORT_CSV = "; Кампания 111\nДень;sku;Расход, ₽, с НДС;Показы;Клики\n01.09.2026;500;1,00;1;1\n"


def _zip(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, text in files.items():
            z.writestr(name, text)
    return buf.getvalue().decode("utf-8", "surrogateescape")


def _csv_for(cid):
    return f"; Кампания {cid}\nДень;sku;Расход, ₽, с НДС;Показы;Клики\n01.09.2026;5{cid};1,00;1;1\n"


def _wire(monkeypatch, entities, campaigns, expense, report_for):
    bodies, events = [], []

    def perf_post(path, body):
        assert path == "/api/client/statistics"
        bodies.append(list(body["campaigns"]))
        return 200, {"UUID": f"u-{len(bodies)}"}

    def perf_get(path, raw_text=True):
        if path == "/api/client/campaign":
            return 200, json.dumps({"list": campaigns, "total": str(len(campaigns))})
        if path.startswith("/api/client/statistics/expense"):
            return 200, expense
        if path.startswith("/api/client/statistics/report"):
            return 200, report_for(bodies[int(path.rsplit("u-", 1)[1]) - 1])
        if path.startswith("/api/client/statistics/"):
            return 200, {"state": "OK"}
        raise AssertionError(path)

    monkeypatch.setattr(entities, "perf_get", perf_get)
    monkeypatch.setattr(entities, "perf_post", perf_post)
    monkeypatch.setattr(entities, "log", lambda **kw: events.append(kw))
    return bodies, events


def test_zip_path_is_unchanged(entities, captured_merges, monkeypatch):
    bodies, events = _wire(
        monkeypatch, entities, [{"id": "111"}, {"id": "222"}],
        "ID;Название;Расход\n111;К;10,00\n222;К2;5,00\n",
        lambda batch: _zip({f"{c}_x.csv": _csv_for(c) for c in batch}))
    entities.ads_sku_daily("rt-x", "ts", "2026-09-01", "2026-09-02")
    assert bodies == [["111", "222"]] and events == []
    rows = captured_merges[-1][1]
    assert [(r["campaign_id"], r["sku"]) for r in rows] == [("111", "5111"), ("222", "5222")]


def test_single_campaign_csv_is_loaded(entities, captured_merges, monkeypatch):
    bodies, events = _wire(monkeypatch, entities, [{"id": "111", "advObjectType": "SKU"}],
                           "ID;Название;Расход\n111;К;10,00\n", lambda batch: REPORT_CSV)
    entities.ads_sku_daily("rt-x", "ts", "2026-09-01", "2026-09-02")
    assert bodies == [["111"]] and events == []
    rows = captured_merges[-1][1]
    assert [(r["date"], r["campaign_id"], r["sku"], r["attributed_spend_rub"]) for r in rows] == [
        ("2026-09-01", "111", "500", 1.0)]


def test_pay_per_order_campaign_is_not_requested(entities, captured_merges, monkeypatch):
    """11 CPC + 1 оплата за заказ: партии 10 и 1, как в production 13.12.2026."""
    cpc = [str(100 + i) for i in range(11)]
    campaigns = ([{"id": c, "advObjectType": "SKU"} for c in cpc[:10]]
                 + [{"id": "900", "advObjectType": "ALL_SKU_PROMO"},
                    {"id": cpc[10], "advObjectType": "SKU"}])
    expense = "ID;Название;Расход\n" + "".join(f"{c};К;10,00\n" for c in cpc + ["900"])
    bodies, events = _wire(
        monkeypatch, entities, campaigns, expense,
        lambda batch: _csv_for(batch[0]) if len(batch) == 1
        else _zip({f"{c}_x.csv": _csv_for(c) for c in batch}))
    entities.ads_sku_daily("rt-x", "ts", "2026-09-01", "2026-09-02")
    assert bodies == [cpc[:10], [cpc[10]]] and events == []
    assert sorted({r["campaign_id"] for r in captured_merges[-1][1]}) == sorted(cpc)


def test_mixed_batch_csv_is_re_requested_per_campaign(entities, captured_merges, monkeypatch):
    bodies, events = _wire(
        monkeypatch, entities, [{"id": "111"}, {"id": "222"}],
        "ID;Название;Расход\n111;К;10,00\n222;К2;5,00\n",
        lambda batch: "; пусто\n" if batch == ["222"] else REPORT_CSV)
    entities.ads_sku_daily("rt-x", "ts", "2026-09-01", "2026-09-02")
    assert bodies == [["111", "222"], ["111"], ["222"]]
    assert [(r["campaign_id"], r["sku"]) for r in captured_merges[-1][1]] == [("111", "500")]
    assert [e["event"] for e in events] == ["ads_sku_batch_split", "ads_sku_report_lost",
                                            "ads_sku_campaign_without_rows"]
    assert events[2]["campaigns"] == ["222"]


def test_error_text_is_not_parsed_as_rows(entities, captured_merges, monkeypatch):
    bodies, events = _wire(monkeypatch, entities, [{"id": "111"}],
                           "ID;Название;Расход\n111;К;10,00\n",
                           lambda batch: '{"error":"report expired"}')
    entities.ads_sku_daily("rt-x", "ts", "2026-09-01", "2026-09-02")
    assert captured_merges[-1][1] == []
    assert [e["event"] for e in events] == ["ads_sku_report_lost", "ads_sku_campaign_without_rows"]
