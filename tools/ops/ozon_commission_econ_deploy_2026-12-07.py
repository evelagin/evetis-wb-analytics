"""Ozon: экономически верная комиссия с 01.12.2026 (07.12.2026).
python3 deploy.py            — создать ozon_mart.V_OZON_FINANCE_ACCRUAL_ECON и переключить на неё 7 вью
python3 deploy.py --rollback — вернуть 7 вью к прежним определениям (live_before/) и удалить новую вью
Меняется только текст запроса вью (tables.patch): описания, схемы и права сохраняются."""
import json, os, subprocess, sys, urllib.request
P = "project-fa311fc0-4d87-4781-986"
D = os.path.dirname(os.path.abspath(__file__))
RAW = f"`{P}.ozon_raw.RAW_OZON_FINANCE_ACCRUAL`"
ECON = f"`{P}.ozon_mart.V_OZON_FINANCE_ACCRUAL_ECON`"
VIEWS = [("ozon_mart", v) for v in ["FCT_OZON_SKU_PNL_DAILY", "V_OZON_STORE_ACCOUNT_LEDGER", "FCT_OZON_PNL_MONTHLY",
          "FCT_OZON_SKU_PNL_MONTHLY", "V_OZON_STORE_FINANCE_COVERAGE", "V_OZON_SKU_PNL_DAILY_OPERATIONAL"]] + [("wb_mart", "V_CT_ACTUAL_DAILY_LIVE")]
TOK = subprocess.check_output(["gcloud", "auth", "print-access-token"]).decode().strip()

def call(method, path, body=None):
    req = urllib.request.Request("https://www.googleapis.com/bigquery/v2/projects/" + P + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + TOK, "Content-Type": "application/json"})
    try:
        r = urllib.request.urlopen(req); t = r.read(); return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Ошибка {e.code} на {path}: {e.read().decode()[:400]}")

def live(ds, v):
    return call("GET", f"/datasets/{ds}/tables/{v}")["view"]["query"]

if "--rollback" in sys.argv:
    for ds, v in VIEWS:
        call("PATCH", f"/datasets/{ds}/tables/{v}", {"view": {"query": open(f"{D}/live_before/{v}.sql").read(), "useLegacySql": False}})
        print("возвращено:", ds + "." + v)
    call("DELETE", "/datasets/ozon_mart/tables/V_OZON_FINANCE_ACCRUAL_ECON"); print("удалено: ozon_mart.V_OZON_FINANCE_ACCRUAL_ECON")
    sys.exit()

# защита: живые определения не менялись с момента подготовки
for ds, v in VIEWS:
    if live(ds, v) != open(f"{D}/live_before/{v}.sql").read():
        raise SystemExit(f"СТОП: {ds}.{v} изменилась после подготовки — ничего не выложено")
econ_sql = open(f"{D}/V_OZON_FINANCE_ACCRUAL_ECON.sql").read()
call("POST", "/datasets/ozon_mart/tables", {"tableReference": {"projectId": P, "datasetId": "ozon_mart", "tableId": "V_OZON_FINANCE_ACCRUAL_ECON"},
     "description": "Начисления Ozon с экономически верной комиссией: с 01.12.2026 commission_rub включает скидку Ozon (цена продавца − покупатель − баллы − соинвест). До 01.12 = RAW.",
     "view": {"query": econ_sql, "useLegacySql": False}})
print("создано: ozon_mart.V_OZON_FINANCE_ACCRUAL_ECON")
for ds, v in VIEWS:
    q = open(f"{D}/live_before/{v}.sql").read()
    n = q.count(RAW)
    call("PATCH", f"/datasets/{ds}/tables/{v}", {"view": {"query": q.replace(RAW, ECON), "useLegacySql": False}})
    print(f"переключено: {ds}.{v} (ссылок {n})")
print("Готово.")
