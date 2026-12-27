# CHANGELOG.md

## 2026-12-27 — Реклама WB: методы v3/adverts и v4/fullstats вместо отключаемых (вью применена 27.12, образ — после слияния)

WB отключает `/api/advert/v2/adverts` 10.01.2027 и `/adv/v3/fullstats` 08.02.2027. Загрузчик `ads` читает новые методы,
колонки RAW прежние; в `appType` вместо кода приложения — площадка. `V_ADV_CAMPAIGN_STATS` берёт на
(дата, кампания, товар) строки одного рана — применяется ДО образа. Порядок и откат — `docs/ops/MIG_ADS_RUNBOOK.md`.

## 2026-12-24 — M3/M5-CUTOVER: реклама, поставки и справочник WB загружает Cloud Run

Удалены 6 триггеров Apps Script (runWbAdsDaily, runWbAdsDailyCatchUp x2, wbAdsKeywordsDaily, runWbSuppliesDaily, runRefSync).
Включены `wb-ads-prod`, `wb-ads-query-prod`, `wb-supplies-prod`, `ref-sync-prod`; их shadow-расписания на паузе.
`wb-ads-costs-audit-prod` остаётся на паузе. Откат — runbook M3/M5: пауза prod, вернуть триггеры.

## 2026-12-24 — M3/M5: боевые расписания рекламы и справочника до витрины 08:05 (до переключения)

`wb-ads-prod` 05/06/08:00 → 05/06/07:00, `wb-ads-query-prod` → 05/06/07:30, `ref-sync-prod` 08:22 → 07:50.

## 2026-12-24 — M2-CUTOVER: заказы, продажи и ночная сверка WB переведены с Apps Script на Cloud Run

- 20:18–20:21 МСК удалены триггеры `runWbSalesIncremental`, `runWbOrdersIncremental`, `runWbSalesNightReconcile` (код функций оставлен).
- Первые боевые прогоны COMPLETE: `wb-sales-prod`, `wb-orders-prod`; сверка с shadow — EXACT.
- Включены `wb-sales-prod` (:22), `wb-orders-prod` (:31) раз в 6 ч и `wb-sales-reconcile-prod` 04:20; shadow-расписания на паузе.
- Откат: пауза трёх prod-расписаний → вернуть три триггера (раз в 6 ч, раз в 6 ч, ежедневно 4:00–5:00 МСК).

## 2026-12-24 — M2: боевое расписание заказов WB 18:41 → 18:31 (до переключения)

`wb-orders-prod` сдвинут на :31, чтобы не совпадать с `evetis-rnp-today` (:40, тот же метод WB, лимит 1 запрос/мин).

## 2026-12-22 — Пороги проверок свежести: файл приведён к рабочей версии (production не меняется)

`sql/health/dro1_01_contract.sql` отставал от `evetis_health.V_PIPELINE_CONTRACT`: в production с 10.11.2026 действует
`dro1-2026-11-10` с порогами под фактическую частоту запусков, в Git лежала `dro1-2026-10-04`. Повторное применение файла
вернуло бы старые пороги и ложные тревоги. Изменены версия и 7 строк расписаний/порогов; состав колонок и конвейеров прежний.

## 2026-12-22 — Этап 2 переноса WB: теневые загрузчики рекламы, финансов, поставок и справочника (НЕ применено)

Объединены M4 (финансы) и M5 (поставки, справочник) поверх M3 (реклама). Структура существующих таблиц и экономика не меняются.

- Реклама читает секрет `WB_TOKEN_MARKETING`, финансы — `WB_TOKEN_FINANCE2` (созданы владельцем 22.12.2026). Прежние
  `WB_TOKEN_ADS` и `WB_TOKEN_FINANCE` просрочены; Terraform новые секреты не создаёт, только выдаёт к ним доступ.
- Финансы shadow: `FINANCE_CUTOVER = 2026-12-14` (понедельник недели перед стартом).
- Shadow пишет только в таблицы `__CR`; все расписания создаются на паузе. Боевую загрузку по-прежнему ведёт Apps Script.
- Apply — только с `-target`: полный план снял бы два догоняющих расписания `wb-paid-storage-prod`, которых нет в `main`.

## 2026-12-17 — FBS WB: загрузчик сборочных заданий, статусов и остатков (НЕ развёрнут)

Новое задание Cloud Run `wb-fbs-prod` (раз в час, расписание создаётся на паузе). WB — только чтение: токен
`WB_TOKEN_REPORTS` с признаком «Только чтение» (с другим загрузчик не запускается) и белый список методов.

Новые таблицы `wb_raw`; существующие объекты и экономика не меняются:
- `RAW_WB_FBS_ORDERS` — одна строка на сборочное задание, последнее состояние; `srid` = `srid` заказов, продаж и финансов;
  `RAW_WB_FBS_ORDERS__STAGE` — служебная.
- `RAW_WB_FBS_ORDER_STATUS_LOG` — смены статусов. WB не отдаёт время приёмки (`scanDt` пуст у всех 20 поставок на 17.12).
- `RAW_WB_FBS_STOCKS` — снимки остатков, выставленных на складах продавца; это не физический остаток ФФ.

Адрес, комментарий и идентификатор корзины покупателя не сохраняются.

## 2026-12-16 — Ozon P&L магазина: пять новых типов начислений, QA Q02 и Q15 (карта применена 16.12, образ задания — НЕТ)

`ozon-store-pnl-prod` не публикует P&L с 04.12.2026: гейт модели падает на Q03/Q05 (новые типы Ozon), а с 08.12 ещё
на Q02 («query is too complex») и Q15 (эталон хэша до правки комиссии 07.12).

- `ozon_mart.V_OZON_FINANCE_OPERATION_MAP` — добавлены пять строк (OWNER ACK 2026-12-16), все `ACCOUNT_LEVEL`,
  `BOOKING_MONTH`, `NEG`, без распределения по заказам: 134 и 146 (доставка грузомест поставки) → колонка `O`;
  135 (обработка грузомест) → `P`; 142 и 143 (доставка отправлений и возвратов до СЦ партнёрами) → `S`.
  Структура колонок вью не меняется. Канон: sha256 тела `88b3cf2f…`; production до развёртывания — `1f991464…`.
  Развёрнуто владельцем 16.12.2026 (readback = `88b3cf2f…`, новых операций 0, `unconsumed_rub` за декабрь 0) скриптом `evetis-manifests/fixes-2026-12-16/ozon-pnl/deploy_operation_map.py` (tables.patch
  только `view.query`, защита «живое определение не менялось», `--rollback`).
- `sql/ozon/qa_ozon_store_pnl_v1.sql` и встроенная копия `cloud/src/loaders/unitka/ozonstorepnl/qa.ts`:
  Q02 читает леджер один раз и считает деньги RAW тем же тождеством, что вью покрытия; Q15 — новый эталон
  `f497841e…` (= манифест). Вступает в силу только с новым образом `wb-loader` на `ozon-store-pnl-prod`.
- В эту же ветку перенесён неотправленный коммит типа 137 (26.11.2026): канон карты в Git отставал от production.
- Контроль (пробный расчёт без записи, 16.12): Q02 PASS, остаток сохранения 0; с новой картой Q03 «без колонки» 0,
  Q05 0 строк; за 2026-12 `crossdock_rub` +3 202,60, `processing_rub` +120,00, `other_store_costs_rub` +127,12,
  `unconsumed_rub` −3 449,72 → 0; история до декабря без изменений.

## 2026-12-13 — WB: остаток по окружным строкам «Склад WB РФ <округ>» (данные исправлены, загрузчик НЕ развёрнут)

С 02.12.2026 WB отдаёт агрегат «Склад WB РФ» в T5 строками по федеральным округам («… ЦФО»,
«… ПФО», «… УФО», «… ДФО», «… СФО»). Загрузчик ставил им `row_type = 'WAREHOUSE'`, и остаток WB
обнулился в центре управления, плане поставок и разделе «Цены»; контроль T5↔T6 показывал
MISMATCH / DATA_ERROR каждый день.

- `cloud/src/loaders/stocks/constants.ts`, `t5.ts` — `isWbStocksT5Aggregate`: точное имя или
  префикс «Склад WB РФ ». Тесты в `cloud/test/stocks_t5.test.ts`.
- `sql/raw/wb_stocks_t5_district_aggregate_fix_2026-12-11.sql` — исправление `row_type` в
  `wb_raw.RAW_WB_STOCKS_T5`, с проверкой и откатом. **Применено 13.12.2026 19:20 МСК**: 295 строк
  за 02–13.12, количества не менялись. После: агрегат T5 = остатку «Склад WB РФ» в T6 с допуском
  3 шт. (09.12 — 23 шт., расхождение на стороне WB).

Структура таблицы не меняется, меняется только значение производного столбца. Пока загрузчик
не развёрнут, каждый утренний снимок снова приходит с `WAREHOUSE`: шаг 2 скрипта повторять.

## 2026-12-07 — Ozon: комиссия с учётом скидки Ozon после отмены баллов (01.12.2026)

- С 01.12.2026 Ozon начисляет продажу иначе: в строке type_id = 32 цена продавца больше суммы «покупатель + баллы +
  соинвест», скидка Ozon вычтена из выручки, а `commission_rub` ≈ 0,5–5 % вместо 52 %. Модель брала выручку по цене
  продавца и новую комиссию → прибыль Ozon завышена (аудит 05.12; на 07.12 — 97 681,63 ₽ по начислениям с 01.12).
- Новая вью `ozon_mart.V_OZON_FINANCE_ACCRUAL_ECON` = RAW начислений, где с 01.12 `commission_rub` = исходная комиссия −
  (цена продавца − покупатель − баллы − соинвест). До 01.12 значения не меняются (тождество выполнялось в 2 698 строках из 2 700).
- На неё переключены (только текст запроса, tables.patch) `FCT_OZON_SKU_PNL_DAILY`, `FCT_OZON_SKU_PNL_MONTHLY`,
  `FCT_OZON_PNL_MONTHLY`, `V_OZON_STORE_ACCOUNT_LEDGER`, `V_OZON_STORE_FINANCE_COVERAGE`, `V_OZON_SKU_PNL_DAILY_OPERATIONAL`
  и `wb_mart.V_CT_ACTUAL_DAILY_LIVE`. Развёрнуто владельцем 07.12 (`tools/ops/ozon_commission_econ_deploy_2026-12-07.py`, откат `--rollback`).
- Контроль: сентябрь–октябрь и журнал магазина за сентябрь–ноябрь — без изменений до копейки; декабрь журнала 141 043,28 → 43 361,65;
  01–04.12 журнал 21 709,75 против баланса Ozon 21 053,59 (остаток — граница суток и незагруженный возврат +150,58).
  Юнитка Ozon переписана (45 дней, QA PASS), РНП обновлён.

## 2026-11-26 — OZON D3: тип 137 «Доставка вывоза» в карте операций (Git-first)

OWNER ACK 2026-11-26. 23.11.2026 Ozon впервые начислил «Доставку вывоза» (type_id 137): 50 строк по 30–35 ₽ за
единицу, всего −1 530 ₽; в строках есть `sku`, отправления нет. Типа не было в
`ozon_mart.V_OZON_FINANCE_OPERATION_MAP`, поэтому:
- QA D3 Q03 и Q05 — FAIL;
- ноябрь — `PENDING_CLASSIFICATION`;
- гейт публикации вкладки «Ozon Магазин P&L» заблокирован с 24.11 (`ozon-store-pnl-prod`).

Изменение — одна строка карты: `ACCOUNT_LEVEL` / `S` (прочие расходы кабинета) / `BOOKING_MONTH` / `NEG`.
- По заказам и товарам расход не распределяется (решение владельца).
- Структура колонок и остальные типы не меняются; тип 71 «Вывоз товара со склада силами Ozon» остаётся прямым расходом SKU.
- Сумма берётся из RAW.
- Манифест: обновлён хэш тела, `pending_deploy` до развёртывания.
## 2026-11-10 — M4: финансовые отчёты WB в Cloud Run (shadow-готовность, НЕ применено)

Перенос `runWbFinanceDaily` (`apps-script/ingestion/Wbfinancedaily.gs`, PR-Fin1 v1.3.1 + PR-A #91) в Cloud Run.
Схема и семантика RAW/манифеста не меняются: те же `RAW_WB_FINANCE`, `FINANCE_LOADER_RUNS`, `FINANCE_REPORT_LOADS`,
`FINANCE_WEEK_STATUS`, `FINANCE_WEEK_RECON`, те же 54 поля маппера, jobId, статусы и fail-closed проверки.
- `cloud/src/loaders/finance/` — loader `finance` (тик DAILY/WEEKLY: очередь, discovery, orphan guard, post-load,
  финализация недель + RECON) и `finance-backfill` (регистрация WEEKLY периода). Контур проверяется до любого I/O
  (`FINANCE_TARGET_MISMATCH`): shadow → только свои `__CR`, prod → только боевые таблицы и cutover 2026-07-13.
- Отличия от Apps Script (lease вместо ScriptLock, повтор 429/5xx через пейсер 61 с, бюджет 20 мин, финализация недели
  сразу после WEEKLY, маркер `_C` в run_id) — `docs/ops/MIG_FINANCE_RUNBOOK.md` §3.
- `infra/terraform/wb_finance_loader.tf`: 5 таблиц `__CR` (зеркало схем), `wb-finance-shadow`/`wb-finance-prod`, IAM
  ровно на эти таблицы, Scheduler (оба PAUSED), алерт prod. `deploy-shadow.yml` — guarded-шаг; `scheduler-control.yml` —
  loader `wb-finance`. `deploy-prod.yml` в PR потока не меняется (шаг `wb-finance-prod` — в общей ветке #423).
- `sql/mig_finance_parity.sql` — сверка Apps Script ↔ `__CR` по отчётам (EXACT / DATA_DRIFT / FAIL), недели, журналы.
- Колонки таблиц не меняются; новые таблицы — только теневые `__CR`.
- Ревью PR #418: взаимоисключение `finance` ↔ `finance-backfill` (`mutex.ts`); снимок финальных недель до очереди,
  финализация после очереди и в шаге 6 с пересчётом RECON (итог как у Apps Script); резерв таймаута HTTP и хвоста
  BigQuery в бюджете и проверка «budget + timeout + 5 мин < 30 мин» (`FINANCE_CONFIG_INVALID`); свои SA
  `sa-wb-finance-shadow/prod`; весь prod-контур — под флагом (по умолчанию false).
- После #423 (общие защиты выката): F4 — флаги потока по единой схеме `m4_shadow_enabled` / `m4_prod_enabled`
  (bool, default false; `finance_prod_enabled` переименован в `m4_prod_enabled`), весь shadow-контур
  (5 `__CR`, SA и его права, Job, invoker, Scheduler) — под `m4_shadow_enabled`; ресурсы из main не меняются.
  F5 — срок `WB_TOKEN_FINANCE` проверяется до первого запроса (`WB_FINANCE_TOKEN_EXPIRED`), 401/403 Finance API —
  детерминированный `WB_FINANCE_AUTH` без повторов; значение токена в ошибку и лог не попадает.

## 2026-11-10 — M3: реклама WB в Cloud Run — загрузчики `ads` и `ads-costs-audit` (НЕ применено)

Перенос `runWbAdsDaily` + `runWbAdsDailyCatchUp` и недельного аудита расходов из Apps Script.
Design & code only: Terraform не применялся, Job не запускался, Apps Script не менялся, WB API не вызывался.
- `cloud/src/loaders/ads/*` — `ads`: campaigns → costs (D−14…D−1) → fullstats (D−7…D−1); хвост Ads-3 + Ads-2 —
  отдельный загрузчик `ads-query` (свой Job и `loader_name`), чтобы журнал `ads` закрывался до хвоста, как в эталоне.
  Дедлайн обработчика: после него вызовы WB и их повторы не начинаются, исход пишется до таймаута Job'а.
  Семантика, колонки и строки — как в Apps Script (replay-тест исполняет сам `runWbAdsDaily()` из `.gs`).
  Журнал — `LOADER_RUNS`, `loader_name='ads'`, `logical_period` = D−1 МСК: гейт витрины видит его через
  `V_INGEST_HEARTBEAT`. Итог OK/STALE → COMPLETE, PARTIAL/ERROR → ERROR `ADS_PARTIAL`/`ADS_ERROR`.
- Схема RAW **не меняется**; новые таблицы — только теневые `RAW_WB_ADV_*__CR` (9 шт., зеркало живых схем).
  Вью не создаются и не меняются; `wbAdsBqCreateViews()` не воспроизведена.
- `ads-costs-audit` (ADSAUDIT_, D−46…D−8) — отдельный Job и Scheduler; в prod отказывает без
  `ADS_COSTS_AUDIT_ENABLED=1` (включать только после snapshot v2, PR #370).
- `infra/terraform/wb_ads_loader.tf` — свои SA `sa-wb-ads-{shadow,prod}`; Job'ы и Scheduler'ы `wb-ads`, `wb-ads-query`,
  `wb-ads-costs-audit` (все PAUSED), табличный IAM, алерт. Флаги по общей схеме M2–M5 (#423): весь shadow-контур —
  под `var.m3_shadow_enabled`, весь prod-контур — под `var.m3_prod_enabled` (оба bool, default false; infra.yml ←
  переменные репозитория `M3_SHADOW_ENABLED` / `M3_PROD_ENABLED`). Файл новый — в `origin/main` ни одного его ресурса нет.
  Workflows: выкат prod — общий режим `deploy-prod.yml` `only_job=wb-ads` (#423), образ shadow — `deploy-shadow.yml`
  (guarded), loader в scheduler-control.
- Токен (общий `cloud/src/http/wbToken.ts`, #423) во всех трёх режимах до первого вызова WB: истёкший → `WB_ADS_TOKEN_EXPIRED`,
  пустой → `WB_ADS_AUTH`, < 14 суток → warn `WB_TOKEN_EXPIRING_SOON`; HTTP 401/403 → `WB_ADS_AUTH` без повторов, источники
  его не глотают. `DRY_RUN` — ровно `=== '1'`, как `cli.ts`. Тесты — `cloud/test/ads_token.test.ts`.
- `sql/mig_ads_parity.sql` — сверка Apps Script ↔ `__CR` по дням (EXACT / DATA_DRIFT / SOURCE_GAP / FAIL).
- Runbook: `docs/ops/MIG_ADS_RUNBOOK.md`.

## 2026-11-10 — M2: заказы, продажи и ночная сверка продаж WB в Cloud Run (код, НЕ применено)

Перенос `runWbOrdersIncremental`, `runWbSalesIncremental`, `runWbSalesNightReconcile` (Apps Script) в загрузчики
`orders`, `sales`, `sales-reconcile` (`cloud/src/loaders/statistics/*`) с той же семантикой: watermark по
`last_change_date`, граничный дедуп (`srid|row_hash` у заказов, `sale_id|md5(raw_json)` у продаж), fail-closed,
at-least-once, привязка SKU при загрузке. Runbook: `docs/ops/MIG_M2_STATISTICS_RUNBOOK.md`.
- **Схема боевых таблиц не меняется.** `RAW_WB_ORDERS` и `RAW_WB_SALES_RETURNS` пишутся теми же колонками и в той же
  форме, что Apps Script (доказано replay-паритетом с исполняемым `.gs`, `cloud/test/statistics_apps_script_parity.test.ts`).
- Новые теневые таблицы `RAW_WB_ORDERS__CR`, `RAW_WB_SALES_RETURNS__CR` — зеркало живых схем (порядок колонок,
  партиция, кластер); Job/Scheduler `wb-orders|wb-sales|wb-sales-reconcile-{shadow,prod}`, все расписания на паузе
  (`infra/terraform/wb_statistics_loaders.tf`). Права — поресурсно.
- `LOADER_RUNS`: `loader_name` = `orders`/`sales` (гейт витрины), `sales-reconcile`; `logical_period` = D-1 МСК;
  в `source_watermark` — часовой слот МСК (повтор в том же часу пропускается, следующий слот — новый прогон D-1).
  `cli.ts`/`runManifest.ts` не менялись; тесты «source-aware guard только у mart» дополнены исключением для M2.
- Отличия от Apps Script (watermark из таблицы, один load job, пауза 61 с между страницами, справочник SKU из
  `REF_SKU_MASTER`, нет общего cooldown продаж и сверки) — runbook §3.
- Сверка паритета: `sql/mig_m2_statistics_parity.sql` (только SELECT; самопроверка prod↔prod — EXACT).
- `scheduler-control.yml`: загрузчики `wb-orders`, `wb-sales`, `wb-sales-reconcile`; `deploy-shadow.yml` обновляет образ
  трёх shadow-Job, если они созданы.
- Ревью #420: watermark = MAX строк инкремента (`ORD_INC_*`/`SALE_INC_*`) — ночная сверка и ручной импорт периода
  его не двигают, как у Apps Script; свои SA `sa-wb-statistics-{shadow,prod}`; весь prod-контур — только при
  `m2_prod_enabled=true` (по умолчанию false); таймауты `wb-sales*` 900 с, `wb-orders` 3600 с; `DRY_RUN` разбирается
  как в `cli.ts`.
- После общего PR #423 (влит merge-коммитом): **F4** — второй флаг `m2_shadow_enabled` (bool, default false); под ним
  весь shadow-контур этого PR (SA, его права и доступ к секрету, `RAW_WB_ORDERS__CR`/`RAW_WB_SALES_RETURNS__CR` и запись
  в них, 3 Job, 3 invoker, 3 Scheduler); data секрета — только при включённом контуре; wiring — только общий `infra.yml`
  (`vars.M2_{SHADOW,PROD}_ENABLED == 'true'`). Ресурсы из `main` не менялись. **F5** — срок токена проверяется до
  BigQuery и WB API (`WB_STATS_TOKEN_EXPIRED`, warn `WB_TOKEN_EXPIRING_SOON`); 401/403 → `WB_STATS_AUTH` (детерминированный,
  без повтора) вместо `ORDERS_PARTIAL`/`SALES_ERROR`. Схема колонок не менялась. Тесты: `cloud/test/statistics_token.test.ts`,
  `cloud/test/statistics_tf.test.ts`. Выкат prod — режим `only_job=wb-statistics` общего `deploy-prod.yml`.

## 2026-11-10 — Миграция Apps Script → Cloud Run: потребители журнала загрузок читают V_INGEST_HEARTBEAT (Draft, не применено)

После переключения заказов, продаж и рекламы на Cloud Run их прогоны пишутся в `wb_raw.LOADER_RUNS`, а не в
`wb_raw.INGEST_RUNS`. Детекторы и витрина свежести читали `INGEST_RUNS` напрямую и подняли бы ложную тревогу
«нет прогонов». Источник заменён на `V_INGEST_HEARTBEAT` (= INGEST_RUNS ∪ LOADER_RUNS prod):
- `sql/health/dro1_02_probe.sql` (`evetis_health.TVF_PIPELINE_PROBE`);
- `sql/mart/dashboard_layer_v1.sql` (`wb_mart.V_DATA_FRESHNESS`: слои ads, orders, sales);
- `sql/ops/phase2_health/d2_health_ext_procedure.sql` (`wb_ops.sp_evaluate_health_ext`);
- `sql/health/dro1_01_contract.sql` — только текст источника в контракте.
До переключения результат не меняется: в `LOADER_RUNS` prod строк `orders`/`sales`/`ads` нет (проверено 10.11).
Живые тела трёх объектов сверены с Git до правки — совпадают. Журнал отказов `V_RUN_FAILURE_LEDGER` уже читает
`LOADER_RUNS` отдельно и не меняется. Тест-предохранитель `tools/tests/test_ingest_heartbeat_consumers.py`.

## 2026-11-10 — M5: поставки WB и REF Sync в Cloud Run (Draft, НЕ применено)

Перенос `runWbSuppliesDaily` и `runRefSync` из Apps Script, этап M5 плана PR #415.
Колонки боевых таблиц не меняются: загрузчики пишут ту же схему, а shadow пишет в её копии `__CR`.

**Диагноз 100 % отказов поставок.** С 31.10 в `JOBS_BY_PROJECT` нет ни одного задания загрузчика,
даже первого SELECT watermark. Значит, прогон падает на токене или на списке WB. В те же минуты
статистика и реклама получили `401 token is expired`, 02.11 их токены заменили, а
`WB_TOKEN_SUPPLIES` в Script Properties — нет. Доказательства — `docs/ops/MIG_SUPPLIES_REF_RUNBOOK.md` §1.

- `cloud/src/loaders/supplies/*` — loader `supplies`.
  - Та же нормализация, `row_hash` и выбор объектов §7.3.
  - Watermark берётся из целевой шапки; дополнительная причина перечитки «в RAW не завершён»
    закрывает простой 31.10 → cutover дольше окна 14 суток. На cutover — обязательная сверка prod ↔ `__CR` (QUERY 4).
  - Запись порциями: goods → header (commit-marker), load job с детерминированным jobId, без DML.
  - Срок токена проверяется по `exp` общим `assertWbTokenUsable` (`cloud/src/http/wbToken.ts`, #423);
    при 401/403 — `WB_SUPPLIES_AUTH` из общего `wbAuthError`.
  - Бюджет 20 мин → `SUPPLIES_PARTIAL`.
  - Контур проверяется до WB и записи.
- `cloud/src/loaders/refsync/*` — loader `ref-sync`.
  - Лист `SKU_MASTER` книги «Evetis аналитика 2.0» читается со scope readonly.
  - Тот же all-or-nothing: DATA → валидация → MERGE указателя → журналы `REF_SYNC_*` → retention 10.
  - DDL в runtime нет.
- `registry.ts` — два новых имени; общий `config.ts` не тронут: параметры читаются в модулях загрузчиков.
- Terraform (не применён; всё под флагами `m5_shadow_enabled` / `m5_prod_enabled`, по умолчанию false, `m5_variables.tf`):
  - `infra/terraform/wb_supplies_loader.tf` — SA `sa-wb-supplies-{shadow,prod}`, таблицы `__CR`, Job и Scheduler
    shadow/prod (PAUSED), табличный IAM (включая `LOADER_RUNS`), доступ к секрету `WB_TOKEN_SUPPLIES`
    (секрет создаёт владелец; data-источник читается только при включённом флаге);
  - `infra/terraform/ref_sync_loader.tf` — SA `sa-ref-sync-{shadow,prod}`, таблицы `REF_*__CR`,
    Job и Scheduler (PAUSED), табличный IAM (включая `LOADER_RUNS`).
- `deploy-shadow.yml` — шаги для новых Job'ов с проверкой существования; `deploy-prod.yml` — режим
  `only_job=wb-supplies-ref` общей ветки #423 (собственный шаг потока удалён при merge).
- `scheduler-control.yml` — опции `wb-supplies` и `ref-sync`.
- `sql/mig_supplies_parity.sql`, `sql/mig_ref_parity.sql` — только SELECT, вердикт EXACT / DATA_DRIFT / FAIL / NO_RUN.
- Тесты: `cloud/test/supplies_normalize.test.ts`, `supplies_loader.test.ts`, `refsync.test.ts`; фикстуры синтетические.
- После общих защит #423 (merge-коммитом, без rebase):
  - F4: флаги `m5_{shadow,prod}_enabled` включаются GitHub Variables `M5_SHADOW_ENABLED` / `M5_PROD_ENABLED`
    (`infra.yml`), default в `m5_variables.tf` остаётся false; ранбук S1/S4 переписан под переменные.
  - F5: удалены дубли `tokenExpiryMs` (`supplies/wbApi.ts`) и `WB_TOKEN_EXPIRY_WARN_DAYS` (`supplies/constants.ts`).
    Коды прежние: `WB_SUPPLIES_TOKEN_EXPIRED`, `WB_SUPPLIES_AUTH`, `WB_TOKEN_EXPIRING_SOON`. Имя секрета в тексте
    ошибки — из env контура; тело ответа WB в `WB_SUPPLIES_HTTP` чистится `redactTokenLike`.
  - `ref-sync` токен WB не использует (читает Sheets под ADC runtime-SA) — проверка срока к нему не применима.
  - F3: поток не разбирает `DRY_RUN` сам — только `cli.ts` (`=== '1'`).

## 2026-10-26 — Mig1b-0: подготовка боевого контура остатков WB (Draft, НЕ применено)

`docs/ops/MIG1B0_STOCKS_PROD_PREP.md`. Исходники без эффекта на production: Terraform, DRO-1 SQL и деплой — ручные, по OWNER ACK MIG1B.
- `cloud/src/loaders/stocks/targets.ts`: контур ↔ таблицы проверяется до любой записи (shadow → только `__CR`; prod → ровно таблицы
  Apps Script + `STOCKS_T5_MODE=on`), иначе `STOCKS_TARGET_MISMATCH`.
- Terraform: `wb_stocks_prod.args` → `["stocks"]`, боевой env для пути CREATE, `ignore_changes` + `client/client_version`;
  `sa-loaders-prod` — `dataEditor` на `RAW_WB_STOCKS`, `RAW_WB_STOCKS_T5`, `WB_STOCKS_SNAPSHOTS`.
- `deploy-prod.yml`: вход `only_job` (`all` по умолчанию — прежнее поведение; `wb-stocks-prod` — только этот Job, боевой env,
  `tools/stocks_prod_deploy_check.py` pre/post: digest = образ shadow, остальные Job'ы не изменились).
- DRO-1: полнота `stocks_snapshot` требует `t5_rows_written > 0`, причина `T5_DETAIL_MISSING`.
- Ревью 27.10: pre/post проверяют точный проект (`namespace`, `GCP_PROJECT_ID`), `BQ_RAW_DATASET=wb_raw`, полный email
  `sa-loaders-prod`; pre — происхождение образа (sha256 манифест → конфиг → метка `git-sha` = `source_git_sha`).
  Ранбук: продвигается только образ, квалифицированный одним чистым штатным запуском shadow после merge.

## 2026-11-09 — Heldi: реестр арендатора = установленный релиз контроллера + запрет отката контроллера планом (НЕ применено)

Скрытая угроза (поток D, разобрано потоком E): `tenants/client_001/tenant.json` закреплял релиз `ba9d3d04`
(образ `7749f7d5…`, 14.10), а живой контроллер — gen 64, релиз восстановления STOP eca0335a `1a2b61a0` (образ `450ecc9e…`,
установлен пакетом 09.11 13:45Z, #400 = 4d280838), который уже опубликовал сертификат CONTROL_CLOSURE. Read-only plan
арендатора был `0 to add, 1 to change, 0 to destroy`: откат образа и env (CONTROLLER_IMAGE, CONTROLLER_SOURCE_SHA)
контроллера. Сканер плана нарушений не находил, то есть apply (только ручной `workflow_dispatch` владельца) прошёл бы.
- `tenant.json`: `historical_orchestration.release` → `1a2b61a0793d41f08924a515663d0da2318e15cf`.
- `infra/tenant/releases/backfill/1a2b61a0….json` — запись релиза; совпадает с квалификацией пакета
  (`CANDIDATE_RELEASE.json`) и с `release` в живом дескрипторе `tenant_locks.BF_SPEC_1a2b61a0…_bb3ceca5…_ENABLED`.
  Отрендеренный контракт = живому заданию (образ и все 13 env). Read-only plan: «No changes».
- `tools/tenancy/plan_scan.py`: `controller_release_findings` — план, меняющий образ или env существующего задания
  контроллера, отклоняется (релиз ставит только пакет под ACK через UpdateJob; реестр следует за установленным).
  Тесты: `tools/tests/test_controller_release_guard.py` (5).

## 2026-11-06 — Store P&L WB: возврат неопознанного товара продавцу — расход магазина (НЕ развёрнуто)

OWNER ACK «FINANCE DESIGN» (06.11.2026), design & test only. WB вернул продавцу товар, обезличенный при приёмке:
в финотчёте это плечо «Логистика»/«Доставка» с `bonusTypeName = 'Возврат неопознанного товара (К продавцу)'` на
служебном nm «неопознанный товар» с датой «заказа». В когорте заказа плечо висело сиротой (`UNKNOWN_COST_PRESENT`,
вне прибыли), хотя это расход магазина.

Изменения (`sql/unitka/store_pnl_v1.sql`, колонки не меняются):
- `V_WB_STORE_FINANCE_COHORT_DAILY` — такие плечи (точное значение типа) исключены из когорты заказа.
- `V_WB_STORE_ACCOUNT_LEDGER` — новая категория `UNIDENTIFIED_RETURN` (treatment `ACCOUNT_LEVEL`, месяц проводки,
  сумма со знаком: сторно уменьшает расход месяца своей проводки). На вкладке — строка «Прочие расходы WB»
  (`other_marketplace_cost_rub`).
- `V_WB_STORE_FINANCE_COVERAGE` — новый потребитель `ACCOUNT_LEDGER_LOGISTICS`: плечо прочитано журналом.
- `V_WB_STORE_PNL_MONTHLY`, Юнитка Engine, ставки клиентской логистики — без изменений.
- Тесты: `tools/tests/test_unitka_store_pnl_unidentified_return.py` (тексты вью исполняются на SQLite).
- Откат: `sql/unitka/store_pnl_unidentified_return_rollback/` (тела трёх вью до изменения).

## 2026-11-02 — Юнитка WB: классы отмен по присутствию в воронке и логистике (НЕ развёрнуто)

OWNER ACK «CANCEL RECONCILIATION» (02.11.2026), design & test only. Сверка октября с официальной воронкой WB:
- 18.10 / 535580776 — отмена дня заказа без логистики осталась в Q и считалась продажей;
- 24.10 / 252442517 — отмена заказа, которого в воронке нет (Q = 0), вычиталась из W.

Изменения:
- **SQL.** Новые вью `wb_mart.V_UNITKA_CANCEL_EVIDENCE` и `V_UNITKA_CANCEL_CLASS_DAILY` (`sql/unitka/cancel_class_v1.sql`). Присутствие отмены в Q определяется арифметикой суток, логистика — зрелым финотчётом (46 суток). Изменение S и поправка V считаются только на зрелых сутках.
- **Вью фактов.** `V_UNITKA_DAILY_FACT` и `V_UNITKA_RECON_FACT` берут S одним выражением (FINAL → итоговый S класса, иначе прежний) и получают новые колонки `cancel_void_qty`, `cancel_class_status` в конце. В окнах писателя и сверки S прежний: проверено на production, 25/25 и 875/875 строк.
- **Формула W.** Строка с отменой без логистики в Q получает поправку `+V*(AF+REVERSE_LEG_RATE)` в конце формулы. Колонки листа не меняются. Шаблон месяца, QA и Store P&L распознают поправку строго.
- **Снимок Store P&L.** В конец схемы `wb_ops.UNITKA_SKU_COMPONENTS_DAILY` (и `__STAGE`) добавлена колонка `void_cancels INT64` (Terraform). `V_WB_STORE_PNL_MONTHLY` считает логистику модели без плеч таких отмен.
- **Загрузчик** `unitka-cancel-restore`: план и манифест, запись только по отпечатку и OWNER ACK, перечитывание, откат.
- **Аудит PR #394:**
  - зрелость — непрерывное покрытие окончательным финотчётом по реестру `FINANCE_REPORT_LOADS` × `FINANCE_WEEK_STATUS` (вью `V_UNITKA_FINANCE_FINAL_INTERVALS`, `V_UNITKA_CANCEL_MATURITY`);
  - непринятая аномалия останавливает запись;
  - запись — один атомарный `batchUpdate`;
  - Store P&L читает формулы только колонок W;
  - повторный аудит: в отпечатке манифеста ставка обратного плеча и ожидаемые ΔW (`CANCEL_RESTORE_FINANCIAL_DRIFT`); детектор `V_UNITKA_CANCEL_SHEET_DRIFT` (лист против класса, событие `unitka_cancel_class_drift`).
- **Откат:** `sql/unitka/cancel_class_v1_rollback.sql`. Док: `docs/UNITKA_CANCEL_CLASS_V1_2026-11-02.md`.

## 2026-11-02 — Ozon: отдельный digest `ozon-runtime-promo` в Terraform (учёт C5, production не меняется)

После C5 (OWNER ACK 02.11) `ozon-runtime-promo` работает на `sha256:cae0af75…`, а daily / fast / weekly — на
`sha256:24e3c6d6…`. Terraform описывал один общий `local.ozon_runtime_image` для всех четырёх job'ов и врал бы о promo.
- `infra/terraform/ozon_ingestion.tf`: `local.ozon_runtime_promo_image` (cae0af75, провенанс: релизная ветка
  `release/evetis-ozon-runtime-08dfb88-promo` @605a34b7, Cloud Build `3a2899ed-291a-4842-872e-2ac51c19d7a7`, G1–G6 PASS)
  и явная таблица `local.ozon_job_images` (job → digest); ресурс берёт образ из неё. `ignore_changes` на image сохранён —
  plan по четырём job'ам: 0 изменений. Scheduler, IAM, env, SA, ресурсы — не менялись.
- `pipelines/ozon/DEPLOYMENT.md`: §4 — правило «один digest на четыре job'а» заменено на «общий для трёх + свой у promo»,
  новый §4b с провенансом и откатом.
- `DEPLOYMENT.md` §4a: окно `finance_accrual` 30 суток отмечено как развёрнутое 22.09 (Gate 9B, замер прогонов 01–02.11 — 30 суток);
  устаревшее «записать digest, `terraform apply`» заменено разграничением: деплой — `gcloud run jobs update`, фиксация digest —
  коммит в Terraform (image под `ignore_changes`, apply образ не меняет).
- `pipelines/ozon/tests/test_deployment_contract.py`: 4 теста соответствия job → digest (6 мутаций Terraform ловятся).
- `promo.py` из релизной ветки в `main` не переносится; PR #388 остаётся заблокированным. Квалификационные хеши Heldi
  (`pipelines/ozon/runtime/*`, `tools/tenancy/*`) не затронуты.

## 2026-10-28 — Наблюдаемость акций: устаревший снимок — STALE, а не OBSERVED (НЕ развёрнуто)

`evetis_mart.V_PROMO_OBSERVABILITY_CURRENT`: возраст последнего годного снимка > 780 мин (FAIL контракта DRO-1 для
ozon_promo / wb_promo) → `capability_status = 'STALE'`. С 14.10 Ozon показывался OBSERVED/COMPLETE при снимке
двухнедельной давности. Колонки не меняются; манифест — новый хеш тела, `pending_deploy`. Тест сверяет порог с DRO-1.
План — `docs/ops/PROMO_OBSERVABILITY_STALE_DEPLOY_2026-10-28.md`.

## 2026-10-28 — SKU Performance V2: S6 хранения по парам SKU-дня, без потери денег (НЕ развёрнуто)

Инцидент: `sp_build_sku_performance_v2_daily` падает каждый час с 19.10.2026 04:20 UTC (154 сборки) на
«SKU_V2 S6: хранение по SKU разошлось с отчётом платного хранения»; слой заморожен на 15.10. Причина — nm 909951444:
платное хранение с 17.10 (2,2542 ₽, приёмка на склад), а календарь SKU в `MART_SKU_DAILY` — с первого события 18.10.
Прежняя S6 сравнивала Σ слоя с Σ отчёта по всем дням окна без привязки к парам.

- `sql/dash/sku_performance_v2_daily_v1.sql`, процедура: S6 хранения — две точные проверки без допуска:
  (а) Σ слоя = Σ отчёта на парах (day, nm_id) слоя; (б) вне слоя допустимо только хранение SKU-дня до календаря SKU
  и без единого другого события (заказ, продажа, строка финотчёта с nm, реклама). Дыра внутри или в начале календаря
  по-прежнему роняет сборку. Остальные проверки S1–S6 не менялись.
- Новый view `wb_mart.V_SKU_PERFORMANCE_V2_STORAGE_UNATTRIBUTED`: хранение вне строк слоя с причиной
  (`BEFORE_SKU_CALENDAR` / `NM_OUTSIDE_SKU_UNIVERSE` / `AFTER_LAYER_WINDOW` / `MISSING_SKU_DAY`). Деньги не теряются:
  они в хранении уровня счёта Executive (мост l2/l3). Колонки `SKU_PERFORMANCE_V2_DAILY` не меняются.
- Live-реплей (SELECT): отчёт 6 740,055267 ₽ = пары слоя 6 737,801067 + до календаря 2,2542; дыр 0; прежняя S6 — FAIL,
  новая (а) и (б) — PASS; искусственная дыра 20.10 — (б) FAIL.
- Тест `tools/tests/test_sku_performance_v2_s6_storage.py`: настоящие ASSERT из файла на SQLite-фикстурах (11 случаев).

## 2026-10-28 — Юнитка: минимальное включение оповещений к переходу месяца (НЕ применено)

`infra/terraform/unitka_monitoring.tf`: `enabled` у heartbeat — по писателю (ON только LCD WB и LCD Ozon, P&L — OFF);
`unitka_writers_failed` — ON (создаётся этим apply: 21.10 метрика создавалась в ту же секунду). Остальные политики
не меняются. Порядок, targeted plan с точным составом и проверка доставки — `docs/ops/UNITKA_ALERTS_ENABLE_2026-11.md`.

## 2026-10-27 — WB UNITKA: возврат брака продавцу — отдельный класс инварианта логистики (НЕ развёрнуто)

Инцидент `unitka-engine-prod-qr5xr` (27.10.2026 07:00Z): `INVARIANT_FAIL 554 ≠ 503 + 52 − 2 + 0`, сутки 26.10 не закрыты.
Причина — отдельный srid доставки возвращённого брака со склада WB в ПВЗ продавца: одно плечо «Доставка»
(bonusTypeName «Возврат брака (К продавцу)»), без «Продажи» и «Возврата» — это не отправка покупателю.

- `wb_mart.V_UNITKA_LOGISTICS_RATES`: колонки `seller_return` (число таких srid) и `seller_return_sum` (их плечи) в конце
  списка, у магазина и SKU. Класс — строго по bonusTypeName, одно плечо, без «Продажи» и «Возврата» в окне. srid с таким
  плечом исключён из sales, refusals, пересечения и хвоста: любая другая форма (позднее пришедшие «Продажа», «Возврат»,
  второе плечо) не попадает ни в один класс и отклоняется инвариантом, а не учитывается дважды.
- Плечо не входит ни в прямую, ни в обратную ставку (не отправка покупателю и не отказ); сумма всех плеч окна
  сохраняется: forward_sum + reverse_sum + seller_return_sum. Расход учитывается в Store P&L по факту финотчёта
  (логистика когорты дата заказа × nm) — как любая разница модели и факта логистики.
- Engine: инвариант `shipments = sales + refusals − overlap + return_tail + seller_return`, без допуска; нет поля или
  оно вне [0, shipments − refusals − return_tail] — `INVARIANT_FAIL`. Порог своей ставки SKU — без seller_return.
- Живые срезы (read-only): LCD 25.10 — побайтно как прежде; LCD 26.10 — 554 = 503 + 52 − 2 + 0 + 1, прямая магазина
  57,3994 → 57,1245, SKU 252442517 58,9316 → 57,6000, обратная без изменений; LCD 23.08 (аналог 25.07) — проходит;
  LCD 25.07 по-прежнему отклоняется (плечо 29.06 из слоя LEGACY без bonusTypeName — не доказано).

## 2026-10-26 — T6: клиентский отчёт поверх analytics_share арендатора (НЕ развёрнуто, доступ не выдан)

Подробно — `docs/tenancy/CLIENT_BI_T6.md`.
- `sql/tenant/ozon/analytics_share`: колонки `offer_id`, `ozon_name` (из `DIM_OZON_PRODUCT`) после `product_name` в
  `orders`, `sku_daily`, `inventory_current`, `profitability_daily`; существующие колонки не меняются.
- Новые вью `inventory_cover` (запас в днях со статусами остатков и скорости) и `data_freshness` (свежесть всех
  сущностей; неоценённая сущность и незагруженный сегодняшний день — UNKNOWN). Пакет: 34 объекта.
- `tools/client_bi/report.py` — спецификация отчёта Looker Studio (5 разделов), ссылка Linking API, проверка
  изоляции от имени клиента; `tools/client_bi/preview.py` — локальный предпросмотр вне репозитория.
## 2026-10-21 — UNITKA мониторинг: имена политики конфигурации ≤ 100 байт (достройка #368, НЕ применено)

Targeted apply #368 (run 39508087569) создал 7 лог-метрик и 4 heartbeat-политики (выключены), но не создал 4 политики:
- `unitka_writer_config` — `display_name must not be more than 100 characters`: предел считается в байтах UTF-8, имя
  политики было 107 байт, условия — 101;
- `unitka_writers_failed`, `unitka_publication_blocked`, `unitka_owner_attention` — `PromQL metric(s) are invalid`:
  политика создавалась в ту же секунду, что и её метрика; запросы корректны (PromQL API — success), не меняются.

Изменение — только имена политики и условия `unitka_writer_config`. Новый тест: display_name всех политик и условий
во всём `infra/terraform` (с подставленными переменными) ≤ 100 байт. Метрики, heartbeat-политики, три PromQL-запроса
и пять прежних политик не меняются. Ожидаемый targeted plan — `4 to add, 0 to change, 0 to destroy`, все выключены.

## 2026-10-21 — PR-Mig1c: остатки WB в Cloud Run — T5, контроль T5/T6, детектор доступности (shadow, НЕ развёрнуто)

Дальше Mig1 (T6) к полному повтору боевого `wbStocksSnapshotCore_`. Подробно — `docs/MIG1_STOCKS_PARITY.md`, раздел Mig1c.
- `cloud/src/loaders/stocks`: T5 warehouse_remains (create → status → download), детализация в `RAW_WB_STOCKS_T5__CR`,
  контроль T5↔T6 и детектор доступности; семантика 1:1 с Apps Script. Включается `STOCKS_T5_MODE=on`
  (по умолчанию `off` = поведение до Mig1c), чтобы образ можно было выкатить раньше схемы.
- Колонки: `WB_STOCKS_SNAPSHOTS__CR` + 11 NULLABLE-колонок в конец (`anonymized_warehouse_rows`, `t5_*`, `t6_comparable`,
  `availability_*`) — зеркало прод-manifest. Новая таблица `RAW_WB_STOCKS_T5__CR` (зеркало `RAW_WB_STOCKS_T5`).
  Прод-таблицы и Apps Script не меняются.
- `source_api` T6 в Cloud Run = `WB_API_STOCKS` (как в прод-RAW). `warehouses_count` — по ключу склада, как в Apps Script.
- Повтор COMPLETE-снимка больше не затирает `control_status` на `REUSED`.
- `sql/mig1c_stocks_t5_parity.sql` — построчная сверка T5/T6 и поколоночная сверка manifest shadow↔prod.
- Terraform: `wb-stocks-shadow` зависит от таблицы T5, расширенного manifest и IAM (`depends_on` + ссылка
  `STOCKS_T5_TABLE` на ресурс); порядок колонок `WB_STOCKS_SNAPSHOTS__CR` приведён к живой таблице, новые колонки
  строго в конце. `-target=google_cloud_run_v2_job.wb_stocks_shadow` втягивает ровно 4 изменения (2 add, 2 change).
- `infra.yml`: необязательный вход `expected_changes` — plan сохраняется в файл, `tools/tf_plan_guard.py` сверяет
  точный состав «адрес=действие», apply применяет ТОТ ЖЕ планфайл. Пустой вход — прежнее поведение.
  Обёртка `setup-terraform` в infra-джобах выключена (ломала `terraform show -json`).
- Сверка паритета: односторонние ключи T5 раскрываются (QUERY 3) и засчитываются как дрейф только при
  независимом движении того же товара; необъяснённый ключ — FAIL.

## 2026-10-21 — UNITKA / STORE P&L: мониторинг полезного результата (НЕ применено, политики выключены)

По приёмке 20.10.2026 (F). `infra/terraform/unitka_monitoring.tf`: 7 лог-метрик и 8 политик, все с `enabled = false`:
1. heartbeat (PromQL, отсутствие ряда = 0 = сигнал): окно 24 ч + выдержка 1 ч = 25 ч (предел лог-метрик) — LCD WB/Ozon, публикация WB/Ozon P&L;
   WB срабатывает ~08:02Z, до резерва 09:30Z (принято: позже 25 ч по лог-метрике сигналить нельзя);
2. `unitka_writers_failed` — сбой: отказ прогона (код приложения; execution failed — только у писателей Юнитки), в т. ч.
   отказ создания месяца, и ERROR-сбой источника/подсистемы при COMPLETE (LCD_HELD_BY_COVERAGE_GAP, unitka_integrity_failed); одно письмо на писателя, повтор в течение 24,5 ч без письма;
3. `unitka_publication_blocked` — гейт публикации P&L (`STORE_PNL_PUBLISH_GATE`, `OZON_STORE_PNL_*`) или новая операция;
   из класса 2 исключён;
4. `unitka_owner_attention` — по имени события: отклонённые правки (все 6 кодов `unitka_controlled_refused`), остаток
   сверки, расхождение источников, нераспознанный CPO Ozon; одно письмо на (писатель, событие);
5. `unitka_writer_config` — пауза/изменение/удаление расписания, изменение/удаление задания писателя (кроме штатного
   выката от sa-deployer).
Классы 1–4 — метрические PromQL: лог-политика шлёт письмо на каждое повторное совпадение при открытом алерте.
PromQL по пользовательской лог-метрике видит не больше 25 ч данных, duration + окно ≤ 25 ч — окна 24h (+1 ч duration) и 24h30m.
`NEXT_MONTH_SECTION_MISSING` сигналом не является (месяц создаётся 2-го числа). Старые пять политик не меняются;
их выключение — после подтверждённого срабатывания новых, отдельным ACK.
Ранбук перехода месяца: `docs/ops/UNITKA_MONTH_TRANSITION_2026-11.md`; §5c ранбука Engine приведён к Gate 10.

## 2026-10-20 — WB UNITKA: инвариант логистики учитывает хвост доказанного возврата (follow-up #365, НЕ развёрнуто)

Follow-up инцидента `unitka-engine-prod-qs2p4`. Когда «Продажа» srid уходит за начало 30-дневного окна, а «Возврат» и его
плечо остаются в окне, srid попадает в shipments (одно плечо), но ни в sales, ни в refusals — Engine снова остановился бы
ложным `INVARIANT_FAIL`. Для srid из инцидента это LCD 03.11–17.11.2026; тот же паттерн был при LCD 05.08–19.08.2026.

- `wb_mart.V_UNITKA_LOGISTICS_RATES` (`sql/unitka/engine_v1_views.sql`): новая колонка `return_tail` в конце списка.
  У строки магазина — уникальные srid с ровно одним плечом в окне, без «Продажи» и с «Возвратом» на том же срезе;
  у строк SKU — NULL. Без хвостов (обычное состояние) прежние 14 колонок не меняются: старое и новое определения на живом
  срезе LCD 19.10 совпали во всех 22 строках.
- Классификация плеча хвоста: его единственное плечо в окне — ОБРАТНОЕ. Оно не входит в популяцию прямых (числитель и
  знаменатель `direct_rate`), а идёт в пул обратных (`reverse_sum`, знаменатель `reverse_rate` = refusals + хвосты) — так
  же, как это плечо учитывалось, пока продажа была в окне. Иначе граница окна делала обратное плечо «прямым»: прямая ставка
  занижалась, обратная теряла плечо. `shipments` и `refusals` смысла не меняют.
- Engine (`bq.ts` → `plan.ts` → QA): проверка `shipments = sales + refusals − sale_refusal_overlap + return_tail`. Поле
  отсутствует, дробное, отрицательное или больше `shipments − refusals` — `INVARIANT_FAIL`, ноль не подставляется.
- Не меняется: ставки в окнах без хвоста, комиссии, факты, экономическая модель листа. В окнах с хвостом ставки
  отличаются от прежнего (искажённого) определения на доли рубля: бэктест LCD 05.08–19.08.2026 — прямая +0,06,
  обратная −0,09…−0,17; прогноз LCD 03.11.2026 — прямая 56,6963 → 56,7871, обратная 28,4973 → 28,6496 (= значению
  02.11, пока продажа была в окне). Своя ставка SKU с хвостом тоже: 252442517 при LCD 03.11 — прямая 55,9333 → 56,4426.
  Порог своей ставки SKU считается по прямым отправкам (`shipments − return_tail`; у SKU `return_tail` = число хвостов).
  `n_logistics`/`n_delivery` по-прежнему считают srid по операции первого плеча, включая хвосты; `forward_sum` и
  `delivery_component_sum` хвост не содержат (Engine эти поля не использует).
- Остаётся отклоняться: одиночное плечо без «Продажи» и без «Возврата» (только «Возмещение…» или ничего).
- Порядок выката: вью до образа (новый образ читает `return_tail`; старый образ новую колонку не читает).

## 2026-10-20 — OZON D3: тип 125 «Аналитика Lite» в карте операций (Git-first)

OWNER ACK 2026-10-20. 19.10.2026 Ozon впервые начислил подписку «Аналитика Lite» (type_id 125). Типа не было в
`ozon_mart.V_OZON_FINANCE_OPERATION_MAP`, поэтому:
- QA D3 Q03 и Q05 — FAIL;
- октябрь — `PENDING_CLASSIFICATION`;
- гейт публикации вкладки «Ozon Магазин P&L» заблокирован.

Изменение — одна строка карты: `ACCOUNT_LEVEL` / `S` (прочие расходы кабинета без Premium) / `BOOKING_MONTH` / `NEG`.
- Структура колонок, Premium и остальные типы не меняются.
- Сумма берётся из RAW.
- Манифест: обновлён хэш тела, `pending_deploy` до развёртывания.

## 2026-10-20 — WB UNITKA: инвариант логистики учитывает продажу с последующим возвратом (hotfix)

OWNER ACK 2026-10-20 по инциденту `unitka-engine-prod-qs2p4`. 19.10 покупатель вернул крем, проданный 04.10: у srid
есть «Продажа» и два плеча логистики, поэтому он вошёл и в sales, и в refusals, и Engine остановился ложным
`INVARIANT_FAIL` (535 ≠ 492 + 44).

- `wb_mart.V_UNITKA_LOGISTICS_RATES` (`sql/unitka/engine_v1_views.sql`): новая колонка `sale_refusal_overlap` в конце
  списка. У строки магазина — число уникальных srid, входящих в обе группы, на том же срезе и в том же 30-дневном окне;
  у строк SKU — NULL. Прежние 13 колонок (ставки, суммы, счётчики, окно) не меняются: старое и новое определения на
  одном срезе совпали во всех 22 строках.
- Engine (`bq.ts` → `plan.ts` → QA): проверка `shipments = sales + refusals − sale_refusal_overlap`. Поле отсутствует,
  дробное, отрицательное или больше любой из групп — `INVARIANT_FAIL`, ноль не подставляется. Допуска нет.
- Не меняется: ставки прямой и обратной логистики, комиссии, факты продаж и возвратов, экономическая модель листа.
- Остаётся отклоняться: srid только с плечом в окне без «Продажи» (возврат, чья продажа раньше начала окна).

## 2026-10-16 — WB STORE P&L 2.0: раскладка вкладки «WB Магазин P&L» (НЕ развёрнуто, feature branch)

OWNER 2026-10-16 «WB STORE P&L 2.0». Док: `docs/finance/WB_STORE_PNL_UX_2026-10-16.md`. Модель и источник не меняются.

- **Структура листа (миграция контракта A:U → A:Z, 21 → 26 колонок):** строки 1–5 — заголовок и ключевые показатели
  года; 6 — полоса групп; 7 — заголовки с заметками; 8+ — месяцы по годам и «Итого». Новые колонки — суммы показанных
  ячеек: «Поправки к факту — всего», «Расходы кабинета WB — всего»; справочные «Результат без чрезвычайных статей» и
  «Сопоставимый результат без наследия» (решение владельца 16.10: август-наследие в общем результате, C — без него);
  текстовая «Пояснение» (из полей вью). Подробные колонки свёрнуты. Месяц — «Май 2026».
- Блок «Чрезвычайные статьи» (списание, компенсация WB, чистый эффект справочно) — без двойного учёта; налог 2 % —
  расшифровка внутри «Вклада SKU», повторно не вычитается.
- Публикация вынесена в `publishStorePnlTab`; `assertOwnTab` для запросов раскладки; `assertOnlyTab`, `contentSha`,
  `normalizeGrid` не изменены.
- Перевод боевой вкладки — один прогон с `UNITKA_STORE_PNL_MIGRATE_CONTRACT` (OWNER ACK).

## 2026-10-16 — OZON D3: тип 29 «Доставка до места выдачи» — допустимый знак ANY (Git-first, НЕ развёрнуто)

OWNER ACK 2026-10-16 «D3 TYPE-29 SIGN FIX». `ozon_mart.V_OZON_FINANCE_OPERATION_MAP`: у типа 29 `expected_sign` NEG → ANY
(как у типа 32), `evidence_ref` дополнен доказательством. Структура колонок, `pnl_class`, `pnl_column`, `date_basis`,
формулы и остальные типы не меняются. Основание: 15.10.2026 по одному отправлению пришли продажа и её полное сторно в
тот же день; положительная строка типа 29 — сторно услуги внутри начисления-сторно (зеркальная отрицательная строка
есть, нетто отправления 0). Это единственная положительная строка типа 29 из 2 018 в RAW; у типов 28, 30, 98
положительных строк нет. Строка уже учтена в леджере D3 (колонка «Последняя миля»), правка снимает только ложный
SIGN_UNEXPECTED (Q05 FAIL, месяц 2026-10 в PENDING_CLASSIFICATION, блок публикации D4). Манифест: `captured_live` →
`pending_deploy`, снимок 15.10 сохранён.

## 2026-10-16 — OZON D4 UX: новая раскладка вкладки «Ozon Магазин P&L» (НЕ развёрнуто, боевая вкладка не тронута)

OWNER 2026-10-16 «P&L UX REDESIGN» (branch/PR only). Модель D3 не меняется; док: `docs/finance/OZON_STORE_PNL_PHASE_D4.md` §10.

- **Структура листа (миграция контракта A:Z → A:AE, 26 → 31 колонка):** строки 1–5 — заголовок, подзаголовок и
  ключевые показатели текущего и прошлого года (выручка, расходы Ozon, себестоимость, управленческий результат, маржа,
  оценка X, состояние периода); строка 6 — полоса групп (продажи, себестоимость, комиссия, логистика, реклама, кабинет,
  финансовый результат, достоверность); строка 7 — заголовки с заметками-контрактом; с 8-й — месяцы по годам и
  строка «Итого» каждого года. Новые колонки — только суммы показанных колонок вью: «Комиссия и эквайринг»,
  «Логистика и хранение», «Реклама и продвижение», «Кабинет и прочие расходы», «Расходы Ozon — всего».
  Подробные колонки свёрнуты в группы. Месяц — «Апрель 2025» вместо «2025-04».
- Подписи состояний: PARTIAL_SOURCE_MISSING с дефектом D1 — «Требуется корректировка сторно D1», с M2 — «Ошибка
  представления начисления M2», без дефекта — «Неполные данные источника — нужна проверка»; пояснения D1/M2 прямо
  говорят, что выручка месяца есть.
- Раскладка: закрепление 7 строк и колонки «Месяц», ширины, перенос заголовков, условное форматирование результата,
  маржи и состояния, группы колонок и строк; при каждой записи прежние УФ, объединения и группы снимаются в том же
  batchUpdate (идемпотентно). Запросы раскладки проверяет `assertOwnTab` (только эта вкладка; название, индекс и
  видимость вкладки не меняются); общий `assertOnlyTab` не изменён.
- Перевод боевой вкладки — одним прогоном с `OZON_STORE_PNL_MIGRATE_CONTRACT` (OWNER ACK).

## 2026-10-15 — OZON D4: загрузчик вкладки «Ozon Магазин P&L» (НЕ развёрнуто, вкладка не создана)

OWNER ACK 2026-10-15 (branch/PR only). Док: `docs/finance/OZON_STORE_PNL_PHASE_D4.md`.

- **Структура листа (будущая, вкладка не создана):** «Ozon Магазин P&L», 26 колонок A:Z — представление
  `ozon_mart.V_OZON_STORE_PNL_MONTHLY` (D3) без собственных формул; заголовки и заметки — системный контракт
  (`contractSha`), смена — только управляемой миграцией.
- Загрузчик `ozon-store-pnl` (`cloud/src/loaders/unitka/ozonstorepnl/`): чтение ozon_mart, план и отпечаток, гейты модели
  (канонический QA D3 Q01–Q23 — любой FAIL блокирует; неразобранные операции, тождества, «сверено» при открытых
  условиях, деньги RAW → леджер) и источников (свежесть) —
  публикация блокируется; NOOP по отпечатку, отказ при ручной правке, манифест отката, атомарная запись, перечитывание и
  отпечаток остальных вкладок. Без `OZON_STORE_PNL_PUBLISH=1` Sheets readonly.
- `SheetsRest.readSheetsList()` — новое чтение (свойства вкладок книги), существующие методы не меняются.
- Инфраструктура (`infra/terraform/ozon_store_pnl.tf`): Job `ozon-store-pnl-prod`, invoker, Scheduler `20 10 * * *` UTC
  **PAUSED**, алерт по коду; `deploy-prod.yml` и `scheduler-control.yml` знают новый Job. Таблиц и прав BigQuery не добавляется.
- Follow-up D3.1: доказанность себестоимости (доля `LEGAL_IMPORT_COST_ONLY`) в состоянии месяца.
## 2026-10-15 — OZON D3: 7 вью P&L магазина развёрнуты, состояние снято (captured_live)

`tools/ozon_store_pnl_deploy.py --apply` из main a7108ab (OWNER ACK «OZON D3 APPLY 7 VIEWS»): readback MATCH 7/7, QA
21 PASS / 2 WARN, существующие объекты не изменены. Манифест `sql/current/ozon_mart`: 7 объектов D3
`pending_deploy` → `captured_live` по read-only снятию `verify_current_sql_live` (PENDING_DEPLOYED_MATCH); структура
колонок не меняется.

## 2026-10-14 — OZON D3: управленческий P&L магазина Ozon — 7 новых вью ozon_mart (НЕ развёрнуто)

OWNER ACK 2026-10-14 (branch/PR only). Док: `docs/finance/OZON_STORE_PNL_PHASE_D3.md`.

- **Новые объекты (структура колонок — новые вью, существующие не меняются):** `sql/current/ozon_mart/`
  `V_OZON_FINANCE_OPERATION_MAP` (33 типа + −1/−2), `V_OZON_STORE_ACCOUNT_LEDGER`, `V_OZON_FINANCE_NEW_OPERATIONS`,
  `V_OZON_STORE_ADS_RECON_MONTHLY`, `V_OZON_STORE_FINANCE_COVERAGE`, `V_OZON_STORE_MONTH_STATE`, `V_OZON_STORE_PNL_MONTHLY`
  (колонки A–AI, схемы — `MANIFEST.json`, `pending_deploy`, dry-run до развёртывания).
- Management Net Store Profit = B − C − D − … − T + U + X − 0,02 × B; вклад SKU (атрибуция) и поправка рекламы
  (атрибуция − биллинг) раздельно; тождество Y = AA + AB + AC + X. Расходы кабинета по SKU не распределяются.
- L1–L4 и `FCT_OZON_*` не меняются (Q15: тело FCT_OZON_PNL_MONTHLY в production = канон); L4 — справочная колонка с мостом.
- Состояния месяца по данным (водяной знак `finance_accrual`, без CURRENT_DATE): PENDING_CLASSIFICATION →
  PARTIAL_SOURCE_MISSING → UNPROVEN → PARTIAL_AWAITING_ACCRUALS → FINANCIAL_COMPLETE_WITH_TIMING_BRIDGE → FINANCIAL_COMPLETE.
  Доказанно недогруженные месяцы (9 месяцев сторно D1, M2) держит реестр известных дефектов (месяц + код, без сумм),
  детектор сторно — сторож на будущее; загрузки с кодами контроля D1 не двигают водяной знак и открывают месяц;
  провизорная оценка X берёт комиссию из выплаты отправления, неизвестный вход — не ноль, а PARTIAL_SOURCE_MISSING.
- QA `sql/ozon/qa_ozon_store_pnl_v1.sql` (Q01–Q23), инструмент `tools/ozon_store_pnl_deploy.py` (DROP не исполняет),
  тесты `tools/tests/test_ozon_store_pnl.py`. Развёртывание — отдельный OWNER ACK.

## 2026-10-12 — WB finance source-aware mart refresh: guard витрины учитывает версию финансов (НЕ развёрнуто)

Аудит: `evetis-manifests/wb-mart-finance-lag-2026-10-12/REPORT.txt` (вне Git). Витрина собиралась в 04:00 UTC, финансы WB
приходят позже (DAILY ~04:28, WEEKLY пн ~09:26 UTC), а COMPLETE за D-1 блокировал все слоты суток → FACT_FINANCE отставал
на ~24 ч (DAILY) и ~19 ч (WEEKLY).

- **Структура колонок: `wb_raw.LOADER_RUNS` + `source_watermark STRING` (NULLABLE, аддитивно, in-place)** —
  `infra/terraform/bigquery.tf`. Версия источника, на которой собран прогон `mart`; пишется в строку STARTED в той же
  транзакции, что и захват lease. Прежние строки и прочие загрузчики — NULL. `ozon_raw.LOADER_RUNS` не меняется.
  Порядок выкатки: колонка (terraform apply) ДО образа.
- Версия = `fin:v2:<строк>:<sha256>` — отпечаток СОДЕРЖИМОГО `wb_raw.V_WB_FINANCE_SEMANTIC` (вход FACT_FINANCE): SHA256 каждой
  строки целиком (TO_JSON_STRING), отсортированный список по report_id, затем по отчётам. Без XOR; ловит сумму, поле,
  дату, категорию, SKU, удаление+добавление при равном числе строк, дубли, обмен значениями, поздние корректировки
  (`cloud/src/loaders/mart/watermark.ts`). Живой замер: 208 423 строки, 0,36 ГБ, ~3 с.
- Guard (`cloud/src/bq/runManifest.ts`, `cloud/src/cli.ts`, `LoaderSpec.sourceWatermark` только у `mart`): слот пропускается,
  только если ПОСЛЕДНЯЯ строка периода — COMPLETE той же версии; иначе пересборка того же D-1 с новым run_id. Свежий STARTED
  блокирует как раньше. Отказ зонда = «версия неизвестна»: сборка не пропускается, пишется NULL, ERROR
  `MART_SOURCE_WATERMARK_PROBE_FAILED`. Legacy COMPLETE с NULL не блокирует (одна догоняющая сборка после выкатки).
  После успешной сборки версия перепроверяется: W1 ≠ W0 или зонд упал → COMPLETE пишется с `source_watermark = NULL`
  (WARNING `MART_SOURCE_CHANGED_DURING_BUILD` / ERROR зонда), следующий слот пересобирает; статус и версия — один UPDATE.
  Пересборка поверх COMPLETE журналируется как `rebuildReason` (SOURCE_CHANGED / PREVIOUS_VERSION_UNKNOWN /
  SOURCE_VERSION_UNKNOWN), а не как `recovered`. Для всех прочих загрузчиков SQL acquire и finalize байт-в-байт прежние (тест).
- Read-only проверка алгоритма в BigQuery на синтетике: `tools/mart_watermark_bq_check.py` (ручной запуск, шаблон
  сверяется с прод-SQL тестом).
- Экономика витрины, FIN CONTRACT V2, SQL P&L магазина и классификация удержаний не меняются: меняется только КОГДА
  пересобирается витрина (полный REPLACE, как и раньше).

## 2026-10-11 — Ozon D1: сторно реализации без services больше не теряется при загрузке начислений (НЕ развёрнуто)

- `pipelines/ozon/runtime/entities.py::_finance_rows` (единственный сборщик `RAW_OZON_FINANCE_ACCRUAL`): блок
  `commission` продукта без `services` (null или `[]`) пишется своей строкой с синтетическим `type_id` −1 (сторно
  реализации) или −2 (реализация без услуг). Структура колонок RAW не меняется; новое — значения `type_id < 0` и
  заполненный `quantity` у этих строк. Строки с услугами — байт в байт как раньше. Описание —
  `docs/ozon/OZON_FINANCE_TAXONOMY_V1.md` §3b.
- Контроль денег суток в `finance_accrual`: Σ `total_amount` = Σ разобранного. Обычный режим EVETIS: расхождение —
  ERROR `OZON_FINANCE_CONTROL_MISMATCH`, начисление с несогласованными знаками — карантин только его строк и ERROR
  `OZON_FINANCE_ACCRUAL_QUARANTINED`; прогон остаётся OK с кодом в `OZON_INGESTION_RUNS.error_message` (Юнитка не
  замерзает). Строгий режим арендатора — отказ, как раньше. Тестовый эмулятор compat отдаёт `total_amount`.
- `infra/terraform/ozon_ingestion.tf`: лог-политика `ozon_runtime_finance_control` — ERROR с кодом `OZON_FINANCE_*`
  в заданиях `ozon-runtime-*` → письмо в канал Юнитки (DRO-1 читает только статус прогона). Не применена.
- `tools/ozon_d1_finance_repair.py`: PLAN (только чтение; область — сутки ≤ сегодня МСК − 31, вне окна загрузки) /
  APPLY (по отпечатку, только добавление, перечитывание содержимого) / ROLLBACK (ASSERT числа строк до удаления);
  поштучный план — только вне Git. Ремонт не применён.
- Влияние на `FCT_OZON_PNL_MONTHLY` после ремонта: выручка и комиссия возвращённых отправлений обнуляются в месяце
  заказа; `realized_qty` и себестоимость не меняются (отдельное решение, см. PR).

## 2026-10-11 — WB FIRE / LOST INVENTORY: списание утраченного товара и компенсация WB в P&L магазина (НЕ развёрнуто)

Док: `docs/finance/WB_FIRE_LOSS_2026-10-11.md`.

- Закрытый датасет `wb_secure` (`infra/terraform/wb_secure.tf`, ACL только владелец) с таблицами `WB_INVENTORY_LOSS_EVIDENCE` /
  `_COMPENSATION_EVIDENCE` / `_CLAIM`; `sa-loaders-prod` — чтение двух таблиц. Импорт `tools/wb_inventory_loss_import.py` из
  манифеста ВНЕ Git load-заданиями (данные не в тексте SQL): поштучные доказательства (131 позиция, 3 460 ед., 9 событий
  18.07–16.08.2026), документы WB и претензия в публичном репозитории не хранятся (OWNER DECISION 11.10).
- Вью (`sql/unitka/store_inventory_loss_v1.sql`): в `wb_secure` — поштучный аудит `V_WB_INVENTORY_LOSS_ITEMS` и претензия
  `V_WB_INVENTORY_LOSS_CLAIM_TRACKING` (только владелец); в `wb_mart` — только агрегаты `V_WB_INVENTORY_LOSS_MONTHLY` (месяц
  события, каноническая COGS, двойной счёт по остаткам WB), `_COMPENSATION_MATCH` (сверка выплаты по строке финотчёта, без
  номеров документов) и `_STATUS` (полнота доказательств).
- Журнал: `FORCE_MAJEURE_PAYMENT` → категория `LOSS_COMPENSATION`, обработка `LOSS_COMPENSATION_INCOME` (из «Доходов WB»
  в отдельную строку). Новые поля `V_WB_STORE_PNL_MONTHLY` / `_HISTORICAL` / `_PRESENTATION`: `inventory_loss_writeoff_rub`,
  `wb_loss_compensation_rub`, `force_majeure_net_effect_rub` (+ раскрытие). Чистая прибыль: − списание + компенсация.
- **Вкладка «WB Магазин P&L»: 21 колонка A:U** — O «Списание утраченного товара», P «Компенсация WB за утрату товара»,
  Q «Чистый эффект форс-мажора (справочно)»; S маржа, T состояние, U мост. Изменение экономики: июль −281 074,51 ₽, август
  −375 990,66 ₽ (сумма компенсации июля без изменений, переносится между колонками).
- QA: `LOSS_EVIDENCE`, `LOSS_NO_DOUBLE_COUNT`, `LOSS_COMPENSATION_RECONCILED`; тождества строк учитывают обе строки.
  Списание — по канонической себестоимости (решение 11.10); документальная база претензии — только справочно.

## 2026-10-11 — WB HISTORICAL H0: канонический исторический P&L магазина (2026-05..07), налог 2 % в P&L, схема A:R (НЕ развёрнуто)

Док: `docs/finance/WB_HISTORICAL_H0_2026-10-11.md`.

- Новые вью `wb_mart` (`sql/unitka/store_pnl_historical_v1.sql`): `V_WB_FINANCE_HISTORICAL_OVERRIDES` (8 строк «Баллы за отзывы»),
  `V_WB_STORE_PNL_HISTORICAL` (2026-05..07 сверху вниз, власть HISTORICAL_CANONICAL), `V_WB_STORE_PNL_PRESENTATION`
  (история + Phase C, одна власть на месяц). Загрузчик читает представление.
- Изменения Phase C (`sql/unitka/store_pnl_v1.sql`; месяцы 2026-08+ не меняются — проверено на живых данных):
  карта операций с доказанными периодами (`valid_from`/`valid_to`), исторические семейства в когорте и журнале,
  guard возмещений по схеме ключей (LEGACY snake_case + НДС 1,20/1,22; ПВЗ LEGACY — только нулевой денежный эффект),
  «Баллы за отзывы» — расход со знаком (не доход), `management_tax_rub` в `V_WB_STORE_PNL_MONTHLY`.
- **Колонки вкладки «WB Магазин P&L»: A:Q → A:R** — новая колонка D «Налог 2% (в составе вклада SKU)» (расшифровка, в прибыль
  повторно не входит), переименованы E, L, M, N; заметки 18 заголовков — системный контракт в коде. Миграция схемы — только
  управляемо (`UNITKA_STORE_PNL_MIGRATE_CONTRACT`), плановый прогон отказывает.
- Снимок листа (`wb_ops.UNITKA_SKU_COMPONENTS_DAILY`) — с 2026-05 (раньше с 2026-08): история берёт из листа только внешнюю рекламу.
- Независимое ревью (P1 нет; P2/P3 исправлены): история не читает `evetis_ref` (COGS — копия `wb_mart.UNITKA_COGS_EFFECTIVE`,
  связка — `wb_raw.REF_SKU_MASTER`, ровно одно значение или «неизвестно»); защита от размножения строк и непокрытого снимка
  (`UNKNOWN_COST_PRESENT`, QA `HIST_INPUTS_COMPLETE`); override только до 2026-08 (QA); сид наборов BC-28..31 с новыми датами;
  публикатор: сброс форматов строк данных при записи, `appendDimension COLUMNS`, миграция не застревает на NOOP, заметки
  заголовка восстанавливаются, пустая власть месяца — стоп; документы F-18 — источник `V_WB_STORE_PNL_PRESENTATION`.
- Инструменты: `tools/unitka_store_pnl_h0_deploy.py` (вью, откат телами до H0), `tools/cogs_bundle_start_fix.py`
  (сдвиг начала двух наборов в `evetis_ref.REF_BUNDLE_COMPONENTS`, суммы без изменений). QA — `sql/unitka/qa_store_pnl_historical_v1.sql`.

## 2026-10-09 — P&L магазина WB: автопубликация вкладки «WB Магазин P&L» (ВЫКЛЮЧЕНА по умолчанию)

Док: `docs/finance/WB_STORE_PNL_PHASE_C_2026-10-09.md` §11.

- Загрузчик `unitka-store-pnl`: при `UNITKA_STORE_PNL_PUBLISH=1` публикует план P&L только во вкладку
  `UNITKA_STORE_PNL_SHEET_ID` (989153123): идемпотентно, ручные правки → отказ `STORE_PNL_TAB_EDITED`, отпечаток
  публикации — developer metadata вкладки, перечитывание после записи. Без флага — как раньше (лист только чтение).
- `SheetsRest.readSheetMetadata` — чтение developer metadata листа (новый метод, существующие не меняются).
- Журнал: предупреждение о PENDING-операциях только для активного горизонта (с 2026-08); новые операции — всегда.
- Terraform: значения env при пересоздании Job'а (`UNITKA_STORE_PNL_PUBLISH=0`, sheetId); живой env — под ignore_changes.

## 2026-10-09 — P&L магазина WB (Phase C, C1–C4): снимок листа, мост категорий, состояния (вкладка НЕ создаётся)

Док: `docs/finance/WB_STORE_PNL_PHASE_C_2026-10-09.md` (доказательства — `WB_STORE_PNL_PHASE_C_EVIDENCE_2026-10-09.md`).

- Новый загрузчик `unitka-store-pnl` (`cloud/src/loaders/unitka/storepnl/`): лист `WB_Юнит_2025` только чтением
  (scope readonly), снимок компонент SKU в `wb_ops.UNITKA_SKU_COMPONENTS_DAILY` (+`__STAGE`, только добавление,
  атомарно), план вкладки «WB Магазин P&L» — в журнал. Записи в Sheets нет. Engine Юнитки не меняется.
- Terraform `infra/terraform/unitka_store_pnl.tf`: 2 таблицы, `dataEditor` `sa-loaders-prod` на эти 2 таблицы,
  Job `unitka-store-pnl-prod`, invoker, Scheduler 10:00 UTC (на паузе), алерт. `deploy-prod.yml` — тот же digest;
  `scheduler-control.yml` — `unitka-store-pnl` (только prod).
- Новые вью `wb_mart` (существующие не меняются): `V_WB_FINANCE_OPERATION_MAP`, `V_WB_STORE_FINANCE_COHORT_DAILY`,
  `V_WB_STORE_ACCOUNT_LEDGER`, `V_WB_FINANCE_NEW_OPERATIONS`, `V_WB_STORE_FINANCE_COVERAGE`, `V_WB_STORE_PNL_MONTHLY`
  (`sql/unitka/store_pnl_v1.sql`, развёртывание `tools/unitka_store_pnl_deploy.py`). QA — `sql/unitka/qa_store_pnl_v1.sql`
  (19 проверок). Окно — с 2026-08 (август — `LEGACY_PARTIAL_KNOWN_DEFECTS`, справочно); состояния месяца по данным
  (покрытие FINAL-отчётов), не по календарю; поздний счёт пересчитывает свой месяц услуги.
- Контракт: счета кабинета по месяцу услуги (Р1); возмещения WB — MEMO_NON_PNL (Р2, доказано на 2 794 строках);
  мост сроков до созревания когорты в прибыль не входит. Экономика `MART_SKU_DAILY`, `V_DASH_*` и листа не меняется.

## 2026-10-08 — Ozon «Оплата за заказ» (CPO): загрузчик, канон, Юнитка (Phase B; лист — по флагу, ВЫКЛЮЧЕН)

Док: `docs/finance/OZON_CPO_PHASE_B_2026-10-08.md` (+ обновлённая фаза A `docs/finance/UNITKA_FIN_COMPLETENESS_PHASE_A_2026-10-08.md`).

- Новый загрузчик `ozon-cpo-orders` (`cloud/src/loaders/ozon_cpo/`), Job `ozon-cpo-orders-prod`, SA `sa-ozon-cpo-loader`,
  Scheduler 05:40 UTC (на паузе), алерт (`infra/terraform/ozon_cpo_orders.tf`; `iam.tf` — actAs для apply;
  `deploy-prod.yml` — тот же digest). Performance API только на чтение (белый список 5 маршрутов).
- Новые таблицы `ozon_raw`: `RAW_OZON_ADS_CPO_ORDERS` (+`__STAGE`), журнал `OZON_CPO_ORDER_RUNS`, аренда `LOADER_RUNS`.
- Новые вью `ozon_mart`: `V_OZON_ADS_CPO_ORDERS`, `V_OZON_ADS_CPO_RESIDUAL_DAILY`, `V_OZON_ADS_CPO_PROMOTED_DAILY`.
- **Колонки:** `ozon_mart.FCT_OZON_SKU_PNL_DAILY` и `V_OZON_SKU_PNL_DAILY_OPERATIONAL` — новая колонка
  `cpo_expense_rub` в хвосте (CPO на заказанном SKU по суткам МСК заказа). Прежние колонки и все `contribution_*` не
  меняются; `FCT_OZON_PNL_MONTHLY` (магазин уже вычитает весь биллинг кампаний) не меняется.
- Лист `OZON_Юнит_2025`: «Реклама внутренняя» = CPC + CPO с управляемой строкой заметки — только при
  `OZON_UNITKA_CPO=1` (по умолчанию `0`: запись побайтно прежняя). Колонки листа не меняются.
- QA `sql/ozon/qa_cpo_orders_v1.sql` (инварианты 1–11); вью — `tools/ozon_cpo_views_deploy.py` (откат `--rollback`,
  тела до изменения — `sql/ozon/cpo_orders_2026-10-08/`).
## 2026-10-08 — Autonomous Engineering AE-R1: канонические сигналы, классификатор, область задачи, retest, политика вывода (НЕ ВКЛЮЧЕНО)

Только код и документация: `AE_ENABLED`/`AE_PREFLIGHT_ENABLED` не заданы, расписаний нет, DDL, IAM,
федерация Anthropic и GitHub App не тронуты. Листы не затрагиваются, экономика витрин не меняется.
Подробно — `docs/architecture/AE_V1_R1_REMEDIATION.md`.

- Наблюдатель читает канонические сигналы (`evetis_health.V_DATA_HEALTH_CURRENT`, инциденты DRO,
  новый журнал отказов) вместо собственного вычисления здоровья; задачу создаёт только
  детерминированный классификатор (`tools/autonomy/classifier.py`). Бизнесовые условия (ФФ, план,
  ручные операции, отсутствие данных у маркетплейса) инженерной задачей не становятся.
- `sql/health/dro1_07_run_failure_ledger.sql` — `evetis_health.V_RUN_FAILURE_LEDGER` (не развёрнут):
  отказы прогонов с кодом, сигнатурой, отпечатком текста (без самого текста), повторяемостью и
  восстановлением. Откат — `DROP VIEW` в `dro1_99_rollback.sql`.
- Классы задач с allowlist путей и лимитом диффа (`policy.json → task_classes`, `diff_limits`);
  кандидат вне области или больше лимита не становится READY_FOR_PR. TCB расширена конфигами cloud.
- Тесты кандидата по профилям python/ozon/cloud (npm ci без скриптов, typecheck, lint, vitest),
  статус = код выхода + JUnit харнесса main; job `retest` без учётных данных, сверка в доверенном verify.
- Ревьюер без отчёта инженера; вердикты APPROVE / APPROVE_WITH_NITS / CHANGES_REQUIRED / BLOCK /
  UNPROVEN (PASS/BLOCKED нормализуются); обязательное `test_verification`.
- Политика вывода данных (B3) для autonomy-state, артефактов, issues, логов и тел PR.
- Публикатор: интерфейс идентичности, по умолчанию GitHub App (B2) — пока не создан, отказ до записи.
- Фикстура `quality/autonomy/examples/signals.sheets_503_2026-10-07.json` → ровно одна задача
  RETRY_CLASSIFIER_DEFECT. Исправление Sheets 503 в production-коде в этот PR не входит.
- После независимого ревью: классификатор по явным спискам реальных кодов (fail closed), скан данных в
  диффе кандидата и запрет бинарных изменений, усиленная сетевая изоляция, allowlist ключей недоверенных
  доказательств, дедупликация сигналов журнала, устаревший детектор — одно событие без задачи.

## 2026-10-07 — Безопасность публичного репозитория: закрепление actions, входы через env, проверки

Только CI/CD и политика; листы, витрины и экономика не затрагиваются, колонки не меняются.

- `.github/workflows/{ci,sql-current,deploy-prod,deploy-shadow,infra,scheduler-control}.yml`: внешние actions
  закреплены полным SHA (те же коммиты, на которые сейчас указывают теги `v2/v3/v4/v5` — исполняемый код не
  меняется); `persist-credentials: false` у checkout, которые ничего не пушат.
- `deploy-prod.yml`, `scheduler-control.yml`, `infra.yml`: входы dispatch передаются через `env`, а не
  подстановкой `${{ }}` в shell. `deploy-prod` дополнительно отвергает digest не вида `@sha256:<64 hex>` и
  `source_git_sha` не из 40 hex (summary `deploy-shadow` всегда даёт ровно такие значения).
- Новое: `tools/tests/test_public_repo_security.py`, `.github/CODEOWNERS`, `SECURITY.md`,
  `docs/security/PUBLIC_REPOSITORY_POLICY.md`; `.gitignore` — ключи, credentials JSON, tfstate.
- Откат: revert коммита. Привязки WIF, IAM, настройки GitHub этим изменением не трогаются.

## 2026-10-07 — WB Юнитка: охват controlled «restricted» — рост S и первые заполнения (Phase 1B, НЕ включено)

`cloud/src/config.ts` (`UNITKA_CONTROLLED_SCOPE`), `cloud/src/loaders/unitka/reconcile.ts` (`controlledWritePolicy`,
`restrictedCorrectionRefusal`), `index.ts`. Лист не меняется до включения режима controlled владельцем.

- По умолчанию controlled пишет без владельца только первые заполнения и рост S (целое, ≤ Q источника дня); цены,
  уменьшение S, отзывы и прочие поправки — отказ с кодом (`RECON_RESTRICTED_REQUIRES_ACK`,
  `RECON_CANCELS_DECREASE_REQUIRES_ACK`, `RECON_CANCELS_EXCEED_ORDERS`). Прежняя политика — `UNITKA_CONTROLLED_SCOPE=full`.
- Исторический прогон 49 прогонов сверки: 29 допустимых ячеек, 0 ложных срабатываний. См.
  `docs/ops/WB_UNITKA_RESTRICTED_CONTROLLED_2026-10-07.md`.
## 2026-10-07 — DRO-1 Gate C: регулярная оценка здоровья данных каждые 30 минут (НЕ ПРИМЕНЕНО)

`infra/terraform/evetis_health.tf`: `google_cloud_scheduler_job.dro_health_eval` `paused = true` → `false`.
Расписание `*/30 * * * *` (Europe/Moscow), личность `sa-ops-health`, тело и политики не меняются. Листы не
затрагиваются, экономика витрин не меняется. Применение — targeted apply по отдельному ACK. Ожидаемый план:
0 to add, 1 to change, 0 to destroy.

- Основание — доверенный прогон 2026-10-07 07:00 UTC (resume → одно исполнение → pause, `DRO_TRUSTED_RUN_PROVEN`).
  Задания под `sa-ops-health`, снимок 40 строк. Инциденты 05.10 закрыты событиями RECOVERY.
- Письма пакета, дайджеста и сторожа «Нет пульса dro_detector_heartbeat 90 минут» получены владельцем.
  Подробности — `docs/ops/DRO1_DETECTION_ALERTING_2026-10-04.md` §9.1.
- Тест `test_scheduler_is_created_paused_until_gate_c` заменён на `test_scheduler_is_enabled_after_gate_c`.
- Откат: `paused = true` и тот же targeted apply.

## 2026-10-07 — WB Юнитка: доказанные отказы вне Orders API входят в S (Phase 1A, НЕ развёрнуто)

`sql/unitka/refusals_v1.sql` (2 новые вью), `engine_v1_views.sql` (`V_UNITKA_DAILY_FACT`), `integrity_v1.sql`
(`V_UNITKA_INTEGRITY`), `reconcile_v1.sql` (`V_UNITKA_RECON_FACT`, `V_UNITKA_RECON_INTEGRITY`), `cloud/src/loaders/unitka/*`
(bq, integrity, index, sheets, reconcile, новый refusal_notes). Лист `WB_Юнит_2025`: только колонка S дней с доказанным
отказом и заметка на этой ячейке. Новых колонок в листе нет. Развёртывание — `tools/unitka_refusals_deploy.py`, см.
`docs/ops/WB_UNITKA_PROVEN_REFUSALS_2026-10-07.md`.

- Воронка (Q) содержит заказы, которых Orders API не отдаёт; отмены S брались только из Orders API, и такой заказ,
  ставший отказом, Юнитка считала продажей. Доказательство отказа — финотчёт: srid вне Orders API, ≥ 2 ненулевых плеча
  «Логистика»/«Доставка» в окончательном недельном слое, без «Продажа» и «Возврат» (на заказах Orders API это правило
  даёт 256 отмен из 256). В S входит `LEAST(доказанные, избыток воронки над Orders API)` и только на днях воронки API.
- Дата отказа — `DATE(order_dt, 'Europe/Moscow')`: `order_dt` финотчёта в UTC (200 заказов с мая — на день раньше).
- Новые колонки вью фактов (в хвосте, движок старого образа их не читает): `refusal_counted_qty`,
  `refusal_evidence_status` (NO_EXCESS / EXPLAINED / STILL_OPEN / MATURE_BUT_UNPROVEN), `funnel_excess_qty`,
  `sold_not_in_api_qty`, `unexplained_qty`, `refusal_finance_age_days`, `refusal_proven_srids`,
  `refusal_proven_logistics_rub`; `cancels_source` = `PROXY_FACT_ORDERS+FINANCE_REFUSAL`, если отказ учтён.
  Вью целостности отдают те же поля Guard-у.
- Guard, правило 9A: избыток воронки классифицируется финотчётом (INFO — доказанный отказ/продажа; EXPECTED_DELAY —
  моложе 46 дней; WARNING — старше без следа, строка недостоверна). Прежний вердикт «сумма воронки подтверждает деньги —
  на результат не влияет» для таких строк больше не выносится.
- Движок пишет заметку на ячейку S с отказом (srid, логистика финотчёта) и снимает только свои заметки; перечитывание —
  проверка `REFUSAL_NOTES_READBACK` до коммита LCD.
- Сентябрь 2026 (закрыт, пишется только сверкой): 5 доказанных отказов, ΔW −1 284,94 ₽; 29.09/438775617 ждёт
  окончательного слоя (−259,37 ₽). Октябрь: 0 доказанных, 14 единиц STILL_OPEN.

## 2026-10-06 — Ozon: бизнес-дата заказа = сутки МСК (развёрнуто 06.10.2026, main 6428919, образ a5b79c39)

`sql/current/ozon_mart/*` (7 представлений), `sql/control_tower/*` (2), `cloud/src/loaders/unitka/ozon/bq.ts`. Лист `OZON_Юнит_2025`
меняется только после развёртывания (см. `docs/ops/OZON_ORDER_DATE_MSK_2026-10-06.md`).

- RAW `order_date` — UTC-дата `created_at`; Ozon Seller Analytics считает сутки по Москве. Дата заказа во всех
  объектах, читающих RAW-отправления, теперь `DATE(created_at, 'Europe/Moscow')`; RAW и загрузчик Ozon не меняются.
- Отправление переезжает целиком: заказ, отмена, цена/выручка, выкуп, комиссия, логистика и прочие прямые по
  posting_number, COGS, пара buyer/seller (СПП). Реклама и начисления только со sku — без изменений.
- Итоги за всю историю сохранены (Δ = 0); месяцы: июнь→июль 2 ед. (2 979 ₽ выручки), сентябрь→октябрь 1 ед.
  (3 088 ₽). 30.09–05.10 совпадают с Ozon Analytics (7, 26, 18, 10, 23, 10).
- Control Tower (`wb_mart.V_CT_ACTUAL_DAILY_LIVE`, `V_CT_PLAN_VS_ACTUAL_DAILY`) — та же бизнес-дата: иначе выручка
  граничных отправлений выпадала бы из CT (−2 258 ₽, U03 FAIL). `V_CT_FRESHNESS` (свежесть загрузки) — UTC, без изменений.

## 2026-10-06 — Алерты Юнитки: политика отказа платформы включена

`infra/terraform/unitka_engine.tf`: `unitka_platform_failed.enabled` false → true (ACK владельца). Фильтр, метки,
канал и частота не меняются; существующие политики не затрагиваются.

## 2026-10-06 — Алерты Юнитки: отдельная политика отказа платформы (выключена), условия прежних — как в живых

`infra/terraform/unitka_engine.tf`, `infra/terraform/ozon_unitka.tf`. Листы не затрагиваются.

- Изменение условия `unitka_engine_failed` / `ozon_unitka_failed` (OR с системным событием, PR #255) в облако не
  легло: UpdateAlertPolicy (updateMask=conditions) вернул успех, оставил старый фильтр и выключил обе политики;
  `enabled` восстановлен вручную, состояние Terraform сверено refresh-only. Конфиг возвращён к живым условиям —
  план по ним «без изменений».
- Новая политика `unitka_platform_failed`: системное событие аудита Cloud Run `/Jobs.RunJob` с severity ERROR
  («execution failed to complete») для `unitka-engine-*` и `ozon-unitka-prod`, метки job и execution, тот же
  email-канал, не чаще раза в час. Создаётся `enabled = false`; включение — отдельное решение владельца.
  Фильтр на журнале за 90 суток: 2 из 2 известных отказов, 0 из 106 успешных исполнений.

## 2026-10-06 — Ozon Юнитка: короткие названия в «голых» подписях блоков (развёрнуто 06.10.2026, образ e49fedc0, main 248c3ed)

- Подпись блока `"<артикул> <короткое название>"` из `evetis_ref.REF_PRODUCT_MASTER.product_name_short` через
  `REF_SKU_CHANNEL_MAP`; только для подписей, где стоит один артикул, и для новых блоков. Текст владельца не трогается.
  Неоднозначное название (дубль internal_sku) не выбирается — подпись остаётся голой, предупреждение в журнале.
- Непустая подпись, не дающая offer_id, — отказ `OZON_UNITKA_LABEL_UNRESOLVED` до записи (раньше блоки тихо
  сдвигались на 25 колонок).

## 2026-10-06 — Ozon Юнитка: ДРР с провенансом и ДРР магазина в колонке K (развёрнуто 06.10.2026, образ e49fedc0, main 248c3ed)

Лист `OZON_Юнит_2025`, писатель `cloud/src/loaders/unitka/ozon/*`. Прибыль и комиссия не меняются; СПП месяца —
см. отдельную запись ниже (покрытие).

- **Новая колонка сводки K «ДРР»** (сводка A..J → A..K, заголовок месяца объединяется A:K): ДРР магазина =
  Σ реклама блоков (J) / Σ по блокам (заказы − блогеры) × цена с СПП [+ оценённая база]; суточная и MTD.
  Форма — живая WB K740/K767 (FILTER по шагу блока, IFERROR(…;0) внутри SUMPRODUCT). Не сумма: в
  `OZON_SUMMARY_TO_OFFSET` и сверку `SUMMARY_RECONCILIATION` не входит. K пишется и в сутки секции до окна.
- **ДРР SKU без фактической СПП** (до доставки) больше не пустая: знаменатель — цена покупателя по ОЦЕНКЕ
  СПП (`ozonSppEstimateSql`, оценщик E1m5: доставленные отправления с парой buyer/seller, заказ в [d−30, d−1],
  пара известна к d−1; свой SKU при ≥ 5 ед., иначе магазин). Цена продавца знаменателем не бывает. Пришёл
  факт — формула и итоги возвращаются к фактической «цене с СПП» сами (замена при прогоне).
- MTD ДРР SKU и K: + литерал оценённой базы закрытых суток (r2). Без оценки формулы побайтно прежние.
- Заметки `ESTIMATED: …` на дневной ДРР SKU (уровень оценки), на MTD ДРР SKU и на K (доля оценки в базе);
  ставятся заменой и снимаются, когда оценка больше не участвует.
- Правило УФ «ДРР > 20 %» накрывает и K (одно правило, счёт правил движка не меняется); условие — ISNUMBER, иначе
  текст дня недели в K легаси-секций (351 ячейка) окрасился бы.
- Легаси-сутки 01–16.04.2026 не трогаются: ни оценка, ни K до окна туда не пишутся.
- Сбой запроса оценки не останавливает публикацию: предупреждение, ДРР остаётся фактической.
- Известные ограничения: у документированного выкупа Z — выручка выкупа (~56 % цены), оценка его базы занижена
  (3 SKU-дня с июля); блогеры «зашиты» в литерал базы до следующего прогона; оценка свежих суток может
  сдвигаться, пока Ozon допубликовывает начисления (~14 сут).

## 2026-10-06 — Ozon Юнитка: СПП месяца только по единицам с доказанной ценой покупателя (НЕ РАЗВЁРНУТО)

- Формула MTD «СПП %» блока: знаменатель — выручка ТОЛЬКО единиц с непустой «ценой с СПП». Прежняя форма делила
  на выручку всех единиц и завышала СПП вплоть до ложных 100 % (аудит 2026-10-06: 26 ячеек; потребителей нет,
  прибыль не затронута). Нет покрытия — пусто.
- Заметка на ячейке: «ЧАСТИЧНО: … по X из Y ед. (Z %)» при частичном покрытии, объяснение при нулевом; снимается
  при полном. Покрытие дней до окна — из значений, уже записанных движком (`parseLiveLayout.sppEvidence`).

## 2026-10-06 — Ozon Unitka: финансы старше застрявшего статуса отправления (НЕ РАЗВЁРНУТО)

- `ozon_mart.V_OZON_SKU_PNL_DAILY_OPERATIONAL`: добавлены колонки 51–53 (в конец схемы, без сдвига прежних):
  - `lifecycle_conflict_qty` (INT64) — недоставленные неотменённые продажи с seller-base начислением;
  - `lifecycle_conflict_commission_rub` (NUMERIC) — их фактическая комиссия из начисления;
  - `commission_unaccounted_qty` (INT64) — единицы без комиссии ни в одной части (конфликт с NULL-комиссией,
    статус NULL); > 0 делает `commission_state = UNKNOWN`, а строку — не ACTUAL / не PROVISIONAL_COMPLETE.
- Смысл изменён: `commission_effective_rub` и `operational_contribution_*` включают комиссию конфликта цикла.
  Живая симуляция (3953 строки): меняется ровно одна — 2026-08-20 / EVT-SET-HAND-AMBER, комиссия 0 → 655,81,
  вклад +615,35 → −40,46 (лист DF −63,08). `FCT_OZON_SKU_PNL_DAILY` не менялся («реализация = delivered»).
- Загрузчик Юнитки и `model_qa`: seller-base у недоставленной единицы (не выкуп по документу) = ACTUAL_FINANCE;
  независимая проверка конфликта по первичным единицам.
- Порядок развёртывания: СНАЧАЛА вью (`CREATE OR REPLACE` этого файла), ПОТОМ образ. Новый загрузчик читает
  новые колонки — образ раньше вью падает «Unrecognized name»; старый загрузчик на новой вью работает.
- `sync_state = pending_deploy`.

## 2026-10-06 — Unitka Engine 2.3.0: защиты конца месяца (НЕ РАЗВЁРНУТО)

Аудит 06.10.2026 (прогон kf6rr 02.10: LCD 29.09 → 01.10, строка 30.09 сентября осталась пустой). Структура листа,
колонки и экономика витрин не меняются; env Job'ов не меняется (UNITKA_RECONCILE_MODE в prod остаётся observe).

- Закрытие конца месяца: дни прошлого месяца, которые кандидат LCD перешагивает (bookLcd < d < 1-е число месяца
  кандидата), пишутся из плана сверки в любом режиме, кроме off, и перечитываются до коммита LCD
  (`MONTH_END_CLOSE_READBACK`), сводка — после коммита (`MONTH_END_CLOSE_SUMMARY`). Неполное покрытие или off —
  `MONTH_END_UNCLOSED` до записи. qa_json: `month_end_close`.
- Guard: `FACT_NOT_ON_SHEET` — пустые факт-ячейки прошлых секций (деньги — ERROR, счётчики/остаток — WARNING).
- Guard: `SKU_WITHOUT_BLOCK` без денежной активности за дни секции — WARNING (`no_money_activity`), иначе ERROR.
- Режим `UNITKA_RECONCILE_MODE=controlled` (реализован, не включён): прошлые месяцы — только первые заполнения и
  поправки под потолком (≤ 50 и ≤ 2 % контракта), отзыв источника — никогда; журнал ремонта с `LATE_FIRST_FILL`.
- Алерты (действующая политика по коду): `INTEGRITY_DATA_ERROR` (prod), `RECON_RESIDUAL_PERSISTENT` (остаток сверки
  второй prod-прогон подряд; qa_json `reconcile.repairs_residual`), `RECON_WITHDRAWAL_REQUIRES_ACK` /
  `RECON_CORRECTION_CAP_EXCEEDED` (controlled).

## 2026-10-04 — `sa-terraform-apply`: роли для мониторинга из Terraform (НЕ ПРИМЕНЕНО)

- `infra/terraform/iam.tf` → `local.terraform_apply_roles` получает 3 роли:
  - `roles/monitoring.alertPolicyEditor`;
  - `roles/monitoring.notificationChannelViewer`;
  - `roles/logging.configWriter`.
- Причина: DRO-1 Gate B. Targeted apply политик через `infra.yml` упал с 403 на чтении существующего
  канала (run 37222797246); ничего не создано.
- Тест `tools/tests/test_terraform_apply_roles.py` фиксирует точный состав ролей и запрещает
  Owner / Editor / Monitoring Admin / Logging Admin / notificationChannelEditor.
- `docs/architecture/TECH_DEBT.md` P2-11 фиксирует `INFRA_ENVIRONMENT_APPROVAL_GAP`; не исправляется.

## 2026-10-04 — Tenant Ozon bounded backfill candidate (not deployed)

- WINDOW_V1: resumable Moscow-day FBO splitting, finance day windows, retained supply/bundle batches,
  ALL + ARCHIVED catalog and bounded Performance reports, with proof-gated T5 completion.
- Additive nullable fields on tenant OZON_INGESTION_RUNS: evidence_json, backfill_plan_id,
  backfill_sequence, backfill_detail_json; clustering entity/plan/sequence/status. Legacy deployment untouched.
- Existing BACKFILL_CHECKPOINTS / DATA_COVERAGE retain canonical semantics; pilot cannot approve full
  history, publish a false earliest boundary, activate Scheduler or move tenant to READY.
- Image v6 recipe and offline image qualification driver prepared. Production capability requires
  exact-image build/qualification, release record, reviewed tenant plan and bounded pilot evidence.

## 2026-10-04 — DRO-1: обнаружение сбоев данных и email-оповещения (НЕ РАЗВЁРНУТО)

Документ: `docs/ops/DRO1_DETECTION_ALERTING_2026-10-04.md`. Экономика витрин не меняется; `wb_ops`,
загрузчики, Юнитка и образ Ozon не затронуты.

- **Новый датасет `evetis_health`** (Terraform) — общий read model здоровья конвейеров WB, Ozon и
  производных слоёв. Читает журналы и метаданные свежести, бизнес-фактов не производит.
- **Новые объекты** (`sql/health/dro1_*.sql`):
  - `V_PIPELINE_CONTRACT`: 40 конвейеров, все 27 из `wb_ops.OPS_PIPELINE_REGISTRY`; пороги WARN/FAIL,
    слоты, сроки невосстановимой потери;
  - `TVF_PIPELINE_PROBE`, `TVF_DATA_PERIOD_STATE`, `TVF_DATA_HEALTH`;
  - таблицы `DATA_HEALTH_SNAPSHOT` и `ALERT_DISPATCH_LOG`;
  - процедуры `sp_evaluate_data_health` и `sp_dispatch_alerts`;
  - вью `V_DATA_HEALTH_CURRENT`, `V_HEALTH_CHECK_CURRENT`, `V_DATA_PERIOD_STATE`.
- **Новые значения в существующих таблицах `wb_ops`** (колонки не меняются):
  - `scope = 'DRO_PIPELINE'` в `OPS_HEALTH_STATE` / `OPS_INCIDENT` / `OPS_ALERT_EVENT`;
  - в `OPS_ALERT_EVENT.alert_type` добавляется `REMINDER`;
  - в `state` — `HANDED_OFF`;
  - в `channel` — `EMAIL_CLOUD_MONITORING` и `EMAIL_DIGEST`.
- **Terraform:**
  - Scheduler `dro-health-eval` каждые 30 мин;
  - лог-метрика `dro_detector_heartbeat`;
  - 4 политики в существующий email-канал;
  - права `sa-ops-health` на уровне датасетов (`evetis_health`, `ozon_raw`, `evetis_ref`).
- **Backtest на production-данных (read-only): 23 / 23 PASS.**
  - Каждая известная потеря ставок и остатков обнаруживается за 16–17 ч до срока.
  - 30.09: RECOVERED и HEALTHY.
  - Расширенная проверка 12-дневной давности → UNKNOWN.

## 2026-09-29 — Tenancy T5: выпуск образа runtime арендатора v2 (control plane)

- `infra/tenant/runtime_release.json` → `…/mpa-runtime/ozon-runtime@sha256:38196a86…`.
  - Источник — `e52432e` (слияние PR #226).
  - Сборка Cloud Build `de08a64f` по `ozon-runtime.v2.cloudbuild.yaml` от `sa-runtime-builder`.
  - Запись провенанса — `infra/tenant/releases/ozon/e52432e.json`.
- `tools/tenancy/runtime_image_check.py` приведён к контракту T5:
  - job арендатора без привязки отказывает первым шагом (выход 3, без секретов и HTTP);
  - слой T3.2 (пустые секреты) проверяется без флага;
  - добавлена точка входа control.

  Прежний образ `884ee5dd` проверку не проходит (7 отказов) — это отрицательный контроль.
- Тесты T3.2b: факты выпусков по коммиту-источнику, конфиг сборки и ворота каждого выпуска.
- Ничего не развёрнуто: client_001 на `884ee5dd`, EVETIS Ozon на `24e3c6d6`.

## 2026-09-28 — Tenancy T5: control plane арендатора (`sa-tenant-control`, привязка, автомат, бэкфилл)

EVETIS не меняется: его Terraform, образ `24e3c6d6` и данные не затронуты. Выделенный арендатор
получает control plane; ничего не применено (STOP BEFORE APPLY).

- **Идентичность `sa-tenant-control`** и job `tenant-control` (тот же образ, `python lifecycle.py`,
  по умолчанию `status`, расписания нет).
  - Права — только ACL датасетов (роли организации `mpaSqlSourceRead`, `mpaTenantControlAppend`,
    `mpaTenantControlLease`) и чтение 4 секретов.
  - Ни `jobs.create`, ни DML: журналы `tenant_ops` только дописываются.
- **Runtime** арендатора получает `TENANT_BINDING_REQUIRED=1`: без подтверждённой владельцем
  привязки он отказывает (выход 3) до секретов и Ozon. При несовпадении отпечатка кабинета — тоже
  отказ.
- **Новый датасет `tenant_locks`** — аренда отрезков бэкфилла; таблиц контракта в нём нет.
- **Изменение колонок** (только NULLABLE в конце, обновление на месте):
  - `tenant_ops.BACKFILL_CHECKPOINTS` + `plan_hash`, `lease_owner`, `lease_until`,
    `lease_generation`, `started_at`, `completed_at`, `evidence_json`;
  - `tenant_ops.DQ_RESULTS` + `severity`.
  - `tenant_ops.TENANT_STATE_EVENTS` + `seq`, `decision_id` (порядок переходов — номер маркера
    `tenant_locks.S_<seq>`, не часы).
- **Новая таблица `ref.OPERATOR_DECISIONS`:** зеркало знаков `ref.OPD_<seq>` (`expect_seq`), а также
  решения REOPEN_CHUNK и ACCEPT_LIMITATION (`domain`, `boundary_id`).
  Пишет только владелец; control и runtime только читают.
- **Пакет SQL 30 → 32:** `tenant_ops.V_CAPABILITY_CURRENT`, `tenant_ops.V_TENANT_STATE_AUDIT`
  (CHAIN / EDGE / ACTOR / SEQ / PROOF).
- **`tenant_ops.V_TENANT_STATE_CURRENT` (изменение колонок):** текущее — событие с наибольшим `seq`, а не
  последнее по `occurred_at` (часы владельца и control различаются). Колонки `seq` и `journal_status`
  (OK / GAP / DUPLICATE / NO_SEQ) добавлены в конец; прежние колонки и их порядок не менялись.
- **Политика методов Seller** `seller_method_policy.json` — 481 метод: READ 276, MUTATION 197,
  REPORT 8; одобренных изменяющих методов нет. Ключ с изменяющим или неизвестным методом, истёкший
  или без обязательного метода — FAIL.
- **Инструменты владельца:** `tenant_binding.py` (show / confirm / revoke), `tenant_lifecycle.py`
  (bootstrap, credentials-inserted, approve-plan, suspend, resume, reopen-chunk). Команды
  «установить состояние» нет.
- **Сканер плана, правило C:**
  - job `tenant-control` исполняется только от control SA, точка входа `lifecycle.py`;
  - job'ы runtime — только от runtime SA, без переопределения точки входа, с
    `TENANT_BINDING_REQUIRED=1`;
  - окружение равно контракту;
  - блок `control` контракта равен выводу `control_identity.py`.
- **Сборка образа v2** `infra/tenant/releases/ozon-runtime.v2.cloudbuild.yaml`: новый состав
  `/app` и отказ control без проекта. v1 не меняется.
- **По ревью PR #226, 2-й проход:**
  - полномочия владельца — таблицы-знаки в `ref` (`OPD_<seq>` — решение на номер перехода, `OPH_<n>` —
    стоп-кран, `OPB_<api>_<n>` — привязка). Их видят control и runtime, а у control нет права
    создавать таблицы в `ref`;
  - одобренный план — только в текущем цикле;
  - решение ACCEPT_LIMITATION;
  - поиск предела хранения — двоичный.
- **По ревью PR #226:**
  - переходы и привязки линеаризуются маркерами `tenant_locks`, так как `tabledata.list` не видит
    потоковую вставку;
  - полномочия оператора — только через `ref.OPERATOR_DECISIONS`;
  - история: REJECTED даёт PARTIAL, начисления ищутся до сегодняшнего дня;
  - аренды без переиспользования поколений; слот выгрузок Performance;
  - DQ и Performance проверяются в том же прогоне при переходе в READY.
- **Предпосылка apply:** роли `mpaTenantControlAppend` и `mpaTenantControlLease` создаёт владелец
  (`platform_roles.py create-commands control`).
- **Тесты:**
  - `pipelines/ozon/tests/test_t5_control_plane.py`, мутации валидаторов 12/12;
  - `tools/tests/test_tenancy_t5_control.py`;
  - Terraform: 56 прогонов, мутации 32/32.

## 2026-09-28 — Tenancy T5-G: блокеры Ozon runtime до ворот учётных данных (строгий режим арендатора)

EVETIS не меняется: его образ 24e3c6d6 заморожен, а новые отказы включаются только флагом
арендатора `STRICT_PAGE_CAPS=1` (дифференциальный тест T2 зелёный). Схемы RAW не менялись.

- **Каталог:** страницы `/v3/product/list` до `total_items|total` (`total` отключат 23.11.2026),
  `info/list` партиями по 1000; застревание — `PaginationError`.
- **Остатки:** `/v1/analytics/stocks` партиями по 100 SKU (лимит Swagger).
- **Намеренное изменение без флага:** когда Ozon уберёт `total` (23.11.2026), без флага используется
  `total_items`, и каталог страницы догружает до него (раньше — «полнота не проверена» и частичный
  список). Первая страница EVETIS считается как раньше; дубли со следующих страниц не считаются.
- **Цены:** потолок страниц и повтор курсора — отказ; строгий режим сверяет число товаров с
  `total_items`.
- **FBO** (строгий режим): граница `T23:59:59.999Z`, окно ≤ 365 суток.
- **Справочник типов начислений и `/statistics/daily`:** не-200 — отказ (строгий режим) вместо
  `UNKNOWN`/`NULL`.
- **Реклама по SKU** (строгий режим, P2-5/P2-6):
  - окна по датам МСК ≤ 60 суток, CSV одной кампании;
  - периметр — кампании «Оплата за клик»;
  - посуточная сверка «CPC-кампания × сутки с расходом → строки SKU».
  - Замер EVETIS: 2191 из 2191 суток CPC со строками SKU; у оплаты за заказ строк SKU нет никогда.
- **Окно прогона** (строгий режим): проверяется фактическое окно каждой сущности — SINCE/UNTIL
  только `YYYY-MM-DD`, начало ≤ конец, LOOKBACK_OVERRIDE ≥ 0, не в будущем; иначе
  выход 2 до API.
- Тесты: `pipelines/ozon/tests/test_t5_runtime_blockers.py`; мутации 21/21 пойманы. Проект T5 —
  `docs/architecture/TENANCY_T5_DESIGN.md`.
## 2026-09-28 — SPP-3: production WRITE — `AB` Юнитки WB автоматическая с 01.09.2026

Код и структура листа не менялись; изменены данные колонки `AB` и режим Job'а.

- `unitka-engine-prod`: `UNITKA_SPP_MODE=write` (штатный режим). Первая запись (execution `5jxmf`): 328 ячеек
  AB сентября — 168 записано (REPLACE 84, FILL 83, NEG→0 1), 160 очищено (Q=0 158, воронка без заказа 2);
  `SPP_READBACK` PASS, повтор — 0 изменений.
- Независимая сверка книги: 0 расхождений значений/форматов/формул, вне манифеста изменений нет, Ozon и
  ZZ_CONFIG не тронуты. ДРР сентября MTD 16,83 % → 21,29 % (пустая СПП считалась 0 %), прибыль без изменений.
- Ручной ввод `AB` с 01.09.2026 больше не источник истины. Выкатка, эффект, откат и архив доказательств —
  `docs/UNITKA_SPP_3_PRODUCTION_WRITE_2026-09-28.md`.

## 2026-09-28 — Tenancy T4.1: отдельный деплоер SQL арендатора (sa-sql-deployer)

Экономика, витрины, EVETIS не менялись. Права `sa-tenant-provisioner` не расширялись.

- **Роли организации** `mpaSqlSourceRead` (tables.get, getData), `mpaSqlViewCreate` (create,
  get, list), `mpaSqlViewUpdate` (update, get) созданы владельцем 28.09 (временная
  organizationRoleAdmin ≤ 2 ч снята; постоянно — organizationRoleViewer). Доверенная база —
  `tools/tenancy/sql_identity.py`; сверка — `tools/tenancy/platform_roles.py verify`.
- **Контракт арендатора: новый блок `sql_deployer`** (account_id, email, 10 грантов с
  условием) — выводится из project_id и датасетов; Terraform-guard'ы в `infra/tenant/variables.tf`.
- **Terraform `infra/tenant`:** `google_service_account.sql_deployer` и записи ACL в пяти
  датасетах (tenant_ops — изменение только `V_*`); вывод `sql_deployer_email`, в
  `dataset_access` — условие.
- **Сканер плана:** правило D сравнивает четвёрки (роль, вид, принципал, условие), принимает
  ровно одно условие; правило Q — только SA контракта; блок `sql_deployer` = выводу доверенной базы.
- **Workflow `tenant-infra.yml`, job `sql`:** авторизация как деплоер из реестра, scope
  userinfo.email. Job'ы plan/apply — как прежде (провижионер).
- **`sql_deploy.py`:** без `x-goog-user-project`; проверка принципала токена; проба
  `tables.testIamPermissions`; `sql-verify` учитывает таблицы контракта (раньше падал на 7
  таблицах tenant_ops) и `expirationTime`; представления tenant_ops обязаны быть `V_*`.
- **`tenant_bootstrap.py` expected|bind|verify** — привязка WIF на деплоер владельцем и её сверка;
  **`wif_domains.py --live`** — привязки пула во всех проектах, деплоеры из реестра.
- Тесты: `tools/tests/test_tenancy_sql_deployer.py` (18 состязательных A01–A18, модель прав
  BigQuery), 11 негативных фикстур и прогонов `terraform test`. Документация — TENANCY_DESIGN §4e.
- По итогам состязательного ревью: guard Terraform сверяет гранты с точной матрицей
  (`local.platform.sql_grant_matrix`) и текст условия целиком; проба прав спрашивает и об IAM
  таблиц, экспорте и чтении строк представлений; `wif_domains --live` не пропускает молча проект,
  где нельзя перечислить SA (только выключенный IAM API); `tenant_bootstrap verify` проверяет IAM
  уровня таблиц, пул в ACL, IAM и ACL других арендаторов, все страницы датасетов EVETIS.
## 2026-09-28 — SPP-3: колонка `AB` Юнитки WB из `V_WB_SPP_DAILY` (Engine 2.2.0, режим по умолчанию off)

Структура листа, формулы (`AC`, `Z`, `K`, `AH`), `AA`, `Q`, LCD, Ozon не менялись.

- **`UNITKA_SPP_MODE = off | observe | write`** в суточном цикле Gate 10. Окно — 35 дней сверки, не
  раньше 01.09.2026, не позже кандидата LCD. Есть строка вью → `AB = ROUND(MAX(effective_spp_pct, 0), 1)`
  (п.п.), нет → пусто; до 01.09 и будущие дни не трогаются. Каждая изменяемая ячейка классифицирована
  (`ACTUAL_FILL / ACTUAL_REPLACE / NEGATIVE_MARKUP_TO_ZERO / MANUAL_CLEAR_NO_ORDER /
  MANUAL_CLEAR_FUNNEL_ONLY / PRICE_DATA_MISSING_CLEAR`).
- `write`: числа AB — в той же единственной записи, что факты; очистка — `values.batchClear` (запись `''`
  стирает формат числа); проверка `SPP_READBACK` до коммита LCD, провал → `SPP_READBACK_FAILED`,
  LCD не двигается. `observe`: план + снимок отката в журнал, AB не пишется, сбой плана не меняет исход
  прогона фактов.
- Снимок отката `unitka_spp_undo_manifest` (SHA-256) до любой записи; загрузчик **`unitka-spp-rollback`**
  (план по умолчанию; исполнение — prod + флаг + подтверждённый отпечаток) возвращает значения, формулы
  и форматы только ячеек манифеста.
- `SheetsGateway.batchClear` (новый метод). Ни workflow, ни Terraform режим не задают.
- Дизайн, репетиция на тестовой книге (откат 260/260, идемпотентность) и runbook —
  `docs/UNITKA_SPP_3_AB_AUTO_2026-09-28.md`; `docs/UNITKA_2_0_COLUMN_MAP.md` — строка `AB`.

## 2026-09-28 — SPP-2: wb_mart.V_WB_SPP_DAILY — СПП WB по заказам, SKU × день

Новый объект (Git-first, не развёрнут); Юнитка, колонка `AB`, writer и формулы не менялись.

- **`wb_mart.V_WB_SPP_DAILY`** (VIEW), грейн `date_msk × nm_id`, только дни со строками Orders API.
  Сырая СПП WB (`raw_spp_*`) и эффективная СПП дня (`effective_spp_pct = 100 × (1 − Σ finished_price /
  Σ price_with_disc)`) разделены; эффективная соответствует `AB` Юнитки. Популяция = популяция `AA`
  Юнитки (все заказы дня, включая отменённые) — совпадение в 183 из 183 пар SKU × день.
  `spp_source = ORDER_SPP_ACTUAL` (без fallback), `spp_status`: OK / ZERO_SPP / NEGATIVE_MARKUP /
  PRICE_DATA_MISSING; отрицательное значение (рассрочка с наценкой) не обрезается.
- Файл `sql/unitka/spp2/wb_mart/V_WB_SPP_DAILY.sql`, развёртывание `tools/spp_daily_view_deploy.py`
  (закрытый список, dry-run по умолчанию, `--apply` только из слитого `main`), DQ после развёртывания
  `sql/unitka/spp2/v_wb_spp_daily_dq.sql`, тесты `tools/tests/test_spp_daily_view.py`.
  Вне `sql/current`: `wb_mart` не канонизирован (`docs/architecture/CANONICAL_COVERAGE.md` §3).
- Контракт, DQ, shadow против ручного `AB`, разбор 160 ручных значений и 6 дней «воронка без Orders
  API» — `docs/UNITKA_SPP_2_DAILY_VIEW_2026-09-28.md`.

## 2026-09-28 — SPP-1: ценовые поля заказов WB в RAW_WB_ORDERS

Задача — СПП WB в Юнитку (`AB`), этап 1. Экономика, витрины и Юнитка не менялись.

- **`RAW_WB_ORDERS`: 29 → 33 колонки**, добавлены в конец (аддитивно, `STRING NULLABLE` в BQ):
  `total_price`, `discount_percent`, `spp`, `finished_price` — сырые значения Statistics API
  `supplier/orders` (`totalPrice`, `discountPercent`, `spp`, `finishedPrice`). Нет поля → NULL,
  `0` → `0`. Порядок первых 29 колонок, `row_hash`, `V_WB_ORDERS`, `FACT_ORDERS` не тронуты.
  Легаси-лист `RAW_WB_ORDERS` колонок не получает (sheet-режим — no-op, как у `last_change_date`).
- Живой пробой API 28.09 (1 897 строк): поля заполнены везде, `finishedPrice ≈ priceWithDisc ×
  (1 − spp/100)` в пределах ±6 ₽, глубина ≈ 90 дней. Отчёт и контрольные цифры выкладки —
  `docs/UNITKA_SPP_1_ORDERS_PROBE_2026-09-28.md`.
- Схема BQ расширяется при первом прогоне нового кода; бэкфилл с 25.06 — после одобрения.

## 2026-09-28 — Tenancy: WIF арендатора привязан к владельцу (actor_id) и первой попытке прогона

**Синхронизация репозитория с изменением условия провайдера `github-tenant-infra` (mpa-platform).**
Прежнее условие проверяло репозиторий, ref, workflow и событие, но не того, кто запустил: прогон
`tenant-infra.yml`, запущенный через `GITHUB_TOKEN` (`github-actions[bot]`) или повторным запуском,
получал токен `sa-tenant-provisioner`.

- `platform.WIF_ATTRIBUTE_CONDITION` = прежнее условие `&& assertion.actor_id == '286048501' &&
  assertion.run_attempt == '1'`; снимок `quality/autonomy/wif_tenant_pool_snapshot_2026-09-28.json`
  (прежний снимок 2026-09-25 сохранён как история); реестр доменов указывает на новый.
- `wif_check.claims` моделирует `actor_id`/`run_attempt` строками (как в живом токене, проба 28.09);
  случаи арендатора T11 (бот), T12 (повторный запуск), T13 (другой пользователь) — отказ; тест, что
  прежнее условие их пропускало; тест, что новое условие — строгое надмножество прежнего.
- Пул, маппинг атрибутов, привязка `workloadIdentityUser`, роли провижионера, EVETIS — без изменений.

## 2026-09-27 — Tenancy: путь развёртывания арендатора — замороженный план и SQL через Tables API

**Ничего не применено.** `tenant-infra.yml` получает операции `plan` (с артефактом замороженного
плана), `apply` (только проверенный артефакт, без `terraform plan`), `sql-preview`, `sql-deploy`,
`sql-verify` — в том же файле, потому что условие WIF выдаёт доверие только ему. Граница
доверия прежняя: WIF → `sa-tenant-provisioner`; ключей, Token Creator и учётных данных владельца
нет. Раннеры закреплены на `ubuntu-24.04`.

- `tools/tenancy/tenant_deploy.py`: `package-plan` (сканер повторно, хеши, метаданные),
  `fetch` (провенанс прогона по API GitHub, дайджест zip, состав, метаданные, контракт, lock
  провайдеров, секреты), `apply` (init, `show -json` = проверенный `plan.json`, сканер, дельта,
  `terraform apply <файл>`).
- `tools/tenancy/sql_deploy.py`: представления пакета через `tables.insert/update`, без query
  jobs, ACL и IAM; хеши манифеста и пакета — входы; чтение назад и сверка.
- Ревью пути: проверка артефакта — в job'е `verify` без `id-token`; apply — только владелец
  и первая попытка прогона, коммит = живой HEAD main; запрещены `action_invocations`,
  `deferred_changes`, неполный план и чувствительные значения; Terraform без `TF_*` из
  окружения; SQL-ссылки проверяются по дереву разбора.
- `platform.GITHUB_REPOSITORY_ID`, `GITHUB_OWNER_ID`. Тесты T3.2 «в workflow нет apply» заменены более строгими:
  по job'ам, ровно 5 закреплённых action'ов, права по job'ам, токен GitHub — только шагу fetch.
- `TENANCY_DESIGN.md` §4d: архитектура, проверки, честное описание одобрения, ранбук.

## 2026-09-27 — AIE V1: финализация дизайна по решениям владельца и final replay

Git-first, ничего не развёрнуто. Существующие FACT/MART/DASH не изменены; write-путей нет.

- **Новый объект** `evetis_ref.V_AIE_POLICY` (`sql/ads_intel/evetis_ref/`) — единственный источник политики:
  `policy_id = V1_SHADOW_2026-09-27`, P3 = 0.90, P7 = 3 %, K = 14; P1, P2, P5 (нижняя и верхняя границы),
  P13 — `NULL`. CTE `aie_policy` из `V_AIE_DECISION_CURRENT` удалён; P6 больше не параметр.
- **Структура колонок.** Во всех представлениях AIE добавлен `policy_id` (грань теперь включает политику).
  `V_AIE_WB_PAIR_EVIDENCE`, `V_AIE_OZON_PAIR_EVIDENCE`: `last_spend_date`, `days_since_last_spend`; граница
  режима цены — изменение не меньше P7. `V_AIE_WB_ECON_GUARD`: `financial_data_mature`,
  `econ_window_end_lag_days`, разложение прогнозной цены `fwd_breakeven_price_rub`,
  `fwd_{commission,acquiring,logistics,product_cogs}_{rub,pct}`. `V_AIE_OZON_ECON_GUARD`: `fwd_price_rub`,
  `fwd_breakeven_price_rub` (NULL — контракт Ozon его не отдаёт) и то же разложение. `V_AIE_DECISION_CURRENT`:
  `universe`, `campaign_status`, `last_spend_date`, `days_since_last_spend`, `financial_data_mature`,
  `econ_window_end_lag_days`, `conservative_guard`, `increase_candidate`, `increase_candidate_realized`,
  `current_effective_price_rub`, `breakeven_price_rub`, `contribution_before_ads_rub`,
  `commission/acquiring/logistics/product_cogs_{rub,pct}`, `routing`, `is_bundle`, `inventory_cover_state`,
  `p5_low_cover_days`, `p5_overstock_cover_days`, `p7_price_change_pct`, `p13_cooldown_days`,
  `k_inactive_days`; удалены `p5_min_cover_days`, `p6_limit_basis`.
- **Коды причин (контракт 1.1.0).** `SCOPE_CAMPAIGN_INACTIVE` (103) заменил `CTRL_CAMPAIGN_FINISHED`;
  `PRICE_BELOW_BREAKEVEN` (501) заменил `ECON_NEGATIVE_ALL_AVAILABLE_BASES`; `INV_LOW_COVER` (903) заменил
  `INV_COVER_BELOW_POLICY`; новые `ECON_CONSERVATIVE_GUARD_BLOCKS_INCREASE` (899), контексты
  `PRICING_REVIEW`, `INCREASE_CANDIDATE`, `ECON_STRESS_RISK_FLAG`, `INV_OVERSTOCK_CONTEXT`,
  `FIN_WINDOW_ENDS_AT_FINANCE`; удалены `POLICY_P6_NOT_SET`, `POLICY_P4_EXCEPTIONS_NOT_SET`.
- UBR-015 (P3), UBR-016 (P4), UBR-018 (P6), UBR-021 (P15) — `answered`; UBR-013/014/017/019/020/022 — `open`.
- Commit/PR Gate: текущий набор Ozon — только `RUNNING`. Доказательства, что `INACTIVE` — рабочее рекламное
  состояние, в проекте нет (аудит 2026-08-30 относит такие кампании к «не работают»), поэтому `INACTIVE` исключён
  (fail closed) с причиной `SCOPE_CAMPAIGN_INACTIVE` и пометкой в объяснении. Добавлены тесты fail-closed политики.
- `docs/architecture/TECH_DEBT.md` P2-10 — утренняя сборка `V_ADS_SKU_ECONOMIC_LIMITS` до прихода финансов
  (ADS_REVIEW); вне AIE, отдельный scope.
- Проверки `ads_intel`: 36 → 43 (W08 порог P7, W09 последний расход, D12 набор, D13 ценовой ограничитель,
  D14 зрелость финансов, D15 диагностика INCREASE_CANDIDATE, D16 состояния запаса; D08 — утверждённая политика).
- `tools/aie_backtest.py`: `run --no-grid` и `final` — final replay на политике из Git; сетка нерешённых
  параметров сохранена как анализ чувствительности. `tools/aie_render.py`: `git_policy()`, новая схема сетки.

## 2026-09-27 — AIE V1 (PR-5): read-only replay и Owner Decision Pack

- `tools/aie_backtest.py` — replay решений на истории EVETIS теми же телами из Git (`tools/aie_render.render_replay`):
  часы D, `knowledge_ts = D+1 09:00 МСК`; реклама WB — сборка `FACT_ADS_SKU_DAILY` из RAW по `load_ts`
  (паритет с production доказан командой `parity`: 6 112 ключей, 0 расхождений); прогнозная экономика,
  `V_DATA_FRESHNESS` и вход агента Ozon — `SKIPPED_NOT_REPLAYABLE`. Политики — сетка кандидатов
  (анализ чувствительности, не решение владельца; лучший вариант автоматически не выбирается).
- `docs/ads_intel/AIE_OWNER_DECISION_PACK_V1_2026-09-27.md` — варианты P1/P2/P3/P5/P13/P15 и их последствия на истории.
- Новых объектов BigQuery нет; сырые результаты — вне Git.

## 2026-09-27 — AIE V1 (PR-4): решение по каждой паре

- `evetis_mart.V_AIE_DECISION_CURRENT` — `sql/current/evetis_mart`, `pending_deploy` (не развёрнут). Грань
  `as_of_date × policy_id × marketplace × campaign_id × marketplace_sku`: состояние
  `INCREASE / DECREASE / HOLD / PAUSE_CANDIDATE / INSUFFICIENT_DATA / BLOCKED_BY_GUARDRAIL`,
  `primary_reason_code`, все `reason_codes`, `explanation_ru`, `proposed_delta = NULL` (P11), `input_manifest`.
- Политики — CTE `aie_policy`, все `NULL` (решения владельца нет): `INCREASE` недостижим без P1; без P3 и P6
  доказательные строки — `BLOCKED_BY_GUARDRAIL` / `POLICY_P3_NOT_SET`, `POLICY_P6_NOT_SET`. Скрытых значений нет.
- Отклонение от Design Gate: вместо таблицы `evetis_ref.AIE_POLICY` — CTE в представлении (runtime-таблиц в
  PR-0…PR-5 нет; изменение политики — ревью SQL).
- Проверки AIE_D01…D11, в том числе `COUNT(INCREASE) = 0` и детерминизм.

## 2026-09-27 — AIE V1 (PR-3): Ozon в режиме «закрыто»

- `ozon_mart.V_AIE_OZON_PAIR_EVIDENCE` и `ozon_mart.V_AIE_OZON_ECON_GUARD` — `sql/current/ozon_mart`,
  `pending_deploy` (не развёрнуты). Все строки `production_grade = FALSE` до PR-8: P2-5 и P2-6 здесь **не
  исправлены**, текущая ставка не собирается, RAW Ozon не «на дату». Автопилот TARGET_BIDS/TARGET_CIR
  помечается как неуправляемый (P9). Сигнатура P2-6 (расход кампании за день без строк SKU) считается.
- Проверки AIE_O01…O06.

## 2026-09-27 — AIE V1 (PR-2): диагностика поисковых запросов WB

- `wb_mart.V_AIE_WB_QUERY_CLASS` (Git, не развёрнут) — грань `nm_id × norm_query` поверх Ads-4
  `V_ADS_FUNNEL_QUERY_28D` и экономики `V_AIE_WB_ECON_GUARD`: классы `Q_INSUFFICIENT`, `Q_ECON_CANNOT_RAISE`,
  `Q_TRAFFIC_NO_CONVERSION`, `Q_HIGH_CPC`, `Q_CONVERTING`, `Q_POSSIBLY_UNDEREXPOSED` (гипотеза) и
  экономические потолки CPO/CPC/CPM (`PROVISIONAL_C6`). Колонок рекомендации нет; источником направления
  ставки не является. Множители 0,7/1,3 — проектное решение Ads-4 (P15 не решено).
- Проверки AIE_Q01…Q05.

## 2026-09-27 — AIE V1 (PR-1): доказательная база WB и экономический ограничитель

Два новых представления `wb_mart` (Git, **не развёрнуты**; развёртывание — отдельный ACK). Существующие
FACT/MART не изменены. Биллинг не читается.

- `wb_mart.V_AIE_WB_PAIR_EVIDENCE` — грань `as_of_date × advert_id × nm_id`: эффективное окно 28 суток после
  последней смены режима (ставка/размещение/оплата, цена продавца — P7), без дней с нулевым остатком;
  атрибутированный расход, клики, корзины, заказы; доказательность — пороги Ads-4 без изменений.
- `wb_mart.V_AIE_WB_ECON_GUARD` — грань `as_of_date × nm_id`: формулы `V_ADS_SKU_ECONOMIC_LIMITS` на окне,
  которое заканчивается на последнем дне с известными финансами; блок `ref28_*` доказывает паритет с Ads-4;
  прогнозная экономика WB_FE_V1 (base / conservative / stress) — только в текущем режиме.
- `tools/aie_render.py` — подстановка тел до развёртывания и replay без заглядывания вперёд.
- `sql/ads_intel/aie_validation.sql` — набор `ads_intel` (13 проверок), `sql/ads_intel/aie_rollback.sql`,
  `tools/tests/test_aie.py`.

## 2026-09-27 — AIE V1 (PR-0): Design Gate движка рекламных рекомендаций

Только документы и реестры, runtime-объектов нет. Движок рекомендаций, не автопилот: рекламных
write-путей нет, F-18 остаётся блокером, атрибуция ≠ биллинг (FIN CONTRACT V2).

- `docs/ads_intel/AIE_DESIGN_GATE_V1_2026-09-27.md` — архитектура, иерархия L0–L8, модель доказательности,
  replay без заглядывания вперёд, решения владельца P7, P9, P10, P11, P12, P14.
- `sql/ads_intel/aie_reason_codes_v1.json` + `docs/ads_intel/AIE_REASON_CODES_V1.md` — контракт кодов причин.
- `quality/unresolved_business_rules.json`: UBR-013…UBR-022 — политики P1, P2, P3, P4, P5, P6, P8, P13, P15
  и семантика P14 до решения владельца. Пока P1 не задан — `INCREASE` не выдаётся.

## 2026-09-27 — Tenancy T4: исправления по итоговому ревью стека

**Не развёрнуто.** Состязательное ревью стека T4 целиком нашло, что `profitability_daily` мог
показать неверное непустое число. Исправлено по веткам стека, слияниями без force-push.

- **Знак комиссии** (T4-c): комиссия в RAW отрицательна, формула её прибавляла — результат
  завышался на 2×|комиссия|. Теперь все суммы со знаком Ozon, результат — их сумма.
- **Экономика fail-closed** (T4-c): результат только при рассчитанных отправлениях (ровно один
  полный экономический блок), без нераспознанных начислений (тип вне таксономии с ненулевой
  суммой — по количеству, а не по сумме, — или пустая сумма), без признака возврата;
  себестоимость — ровно один действующий интервал (пересечения больше не удваивают строки).
- **Все начисления сохраняются** (T4-c): классы по отправлению покрывают все начисления;
  начисления отменённых и незагруженных отправлений — в `FACT_OZON_STORE_COSTS_DAILY` с
  `cost_scope`. Тест сохранения: экономика + прочие начисления = все начисления.
- **Таксономия v2** (T4-c): официальное имя типа Ozon и основание классификации по каждому
  типу, провенанс в `TENANT_SQL_SEMANTICS.md` §5; `attribution_scope` (эмпирика EVETIS) убран.
- **Привязка** (T4-c): REVOKED побеждает при равном времени; `INVALID_BINDING`; наблюдение
  засчитывается только после подтверждения.
- **Полнота** (T4-d): `tenant_ops.V_FINANCE_WINDOW_STATUS`; результат `profitability_daily` —
  только при полных начислениях от суток заказа и прошедшем сроке созревания продавца
  (`FINANCE_SETTLEMENT_MATURITY_DAYS`, без умолчания); «ничья» в покрытии — по шкале
  тяжести; комиссия и расходы нерассчитанных строк — NULL; `store_costs_daily` с `cost_scope`.
- **Правила пакета** (T4-b): P8 по дереву разбора (кавычки, регистр, числа в строках);
  представление не может называться как таблица контракта.
- **Сканер плана** (T4-a): `google_bigquery_table` — только таблицы контракта, без блоков
  view/materialized_view/external/replication; `history_request.from_date` не в будущем.
- DQ: `V_DQ_UNRESOLVED_ACCRUALS` (вместо `V_DQ_UNCLASSIFIED_ACCRUALS`),
  `V_DQ_SETTLEMENT_ANOMALIES`, `V_DQ_COGS_OVERLAPS`. Тесты исполняют представления в sqlite.

## 2026-09-27 — Tenancy T4-d: analytics_share — семантический слой клиента

**Не развёрнуто, доступа нет.** 9 представлений `sql/tenant/ozon/analytics_share/` и машиночитаемый
контракт `CONTRACT.json` (смысл, строка, измерения, метрики, статусы полноты, lineage, свежесть,
ограничения); тесты сверяют контракт с SQL колонка в колонку.

- `sales_daily`, `orders`, `advertising_daily`, `sku_daily`, `inventory_current`, `price_history`,
  `profitability_daily`, `store_costs_daily`, `data_coverage`; `tenant_ops.V_COVERAGE_DAILY`.
- Нет данных ≠ ноль: статус полноты из `tenant_ops.DATA_COVERAGE`, без оценки — `UNKNOWN`; нули
  за сутки без строк — только при `COMPLETE`; `COALESCE(метрика, 0)` запрещён тестом.
- Слой читает только `ozon_mart`/`tenant_ops`. ACL — только владельцы проекта; принципалов нет,
  механизм доступа отложен до T6 (authorized views не вводятся — `TENANCY_DESIGN.md` §4c).
- Исправлено в `tenant_ops.V_SELLER_BINDING_STATUS` (T4-c): отзыв привязки новой строкой
  `REVOKED` не перекрывал прежнюю `CONFIRMED` — статус оставался `BOUND`. Теперь действует
  последняя запись по API; поведение проверено исполнением SQL на синтетических строках.
- `TENANCY_DESIGN.md` §4c: датасеты T4, поток привязки к кабинету, модель истории и полноты.

## 2026-09-27 — Tenancy T4-c: пакет SQL арендатора Ozon

**Не развёрнуто.** 17 представлений `sql/tenant/ozon/` (13 `ozon_mart`, 4 `tenant_ops`), собранных
заново из фактов Ozon, а не скопированных витрин EVETIS (`docs/architecture/TENANT_SQL_SEMANTICS.md`).

- Нормализация: строка отправления (сутки заказа по Москве), начисление с таксономией 33 типов
  (неизвестный тип — `UNCLASSIFIED`, блокирует результат суток), расчёты по отправлению, реклама
  (атрибуция отдельно от биллинга), снимки остатков и цен, товар с соответствием артикулу.
- Факты: заказы по суткам, экономика доставленных заказов (выручка продавца по расчётам Ozon,
  комиссия, расходы по классам, себестоимость продавца с `cogs_coverage`; результат после
  себестоимости — только при полном покрытии), начисления уровня магазина.
- `tenant_ops`: текущее состояние, статус привязки к кабинету (BOUND/UNBOUND/MISMATCH),
  покрытие по сущностям, DQ неклассифицированных начислений.
- Нет выкупа СНГ, себестоимости и калибровок EVETIS (правила P7/P8, тесты).
- `sql_package.py dryrun <tenant_id>`: dry-run BigQuery всех объектов в проекте арендатора
  (компиляция, 0 байт). Для `client_001` — 17/17.

## 2026-09-27 — Tenancy T4-b: рендер пакета SQL арендатора

- `tools/tenancy/sql_package.py`: шаблоны `sql/tenant/ozon/<датасет>/<объект>.sql` ссылаются только
  на `` `__tenant__.<ключ>.<объект>` ``; проект и датасеты подставляет рендер из контракта реестра.
  Правила P1–P8: один `CREATE OR REPLACE VIEW`, имя = путь, полная квалификация, политика чтения
  слоёв (`analytics_share` не читает RAW), существование таблиц и колонок по схемам контракта
  (sqlglot qualify), ацикличность, семантический класс (эмпирика EVETIS не допускается),
  запрещённые литералы (EVETIS, платформа, tenant_id, EVT-*, отправления, ИНН, бизнес-даты).
- Манифест рендера: проект, версия пакета, хеш шаблонов, порядок и sha256 каждого объекта.
- Пакет пока пуст; объекты добавляет T4-c. Ничего не развёрнуто.

## 2026-09-27 — Tenancy T4-a: контракт данных арендатора

**Не развёрнуто.** Новые датасеты и таблицы появятся в проекте арендатора только после
отдельного применения по ACK владельца. EVETIS не затрагивается.

- Датасеты выделенного арендатора: `ozon_raw`, `ref` + **`ozon_mart`** (нормализованный слой и
  внутренние витрины), **`tenant_ops`** (операционное состояние), **`analytics_share`**
  (клиентский семантический слой; механизм доступа клиента — T6). ACL новых датасетов — только
  `projectOwners`; runtime и клиентов в них нет (сканер плана, `terraform test`).
- Таблицы платформы у каждого арендатора (`tools/tenancy/schema/`): `tenant_ops` —
  TENANT_STATE_EVENTS, SELLER_IDENTITY_OBSERVATIONS, CAPABILITY_PROFILE, HISTORY_BOUNDARIES,
  DATA_COVERAGE, BACKFILL_CHECKPOINTS, DQ_RESULTS; `ref` — REF_SKU_CHANNEL_MAP (теперь всегда),
  SELLER_BINDING (подтверждённая привязка к кабинету: runtime только читает), REF_PRODUCT_MASTER,
  REF_COGS, REF_TENANT_ECONOMICS.
- `backfill_start_date` заменён на `history_request` (`EARLIEST_AVAILABLE` | `FROM_DATE`);
  фактические границы по сущностям — в `tenant_ops.HISTORY_BOUNDARIES`, не в Git.
- Identity кабинета продавца (Client-Id, ИНН, ОГРН, название) в дескрипторе не хранится и
  схемой не допускается; `client_001` обезличен.

## 2026-09-25 — Tenancy T3.3: сходимость после apply (Scheduler retry_config, сканер F)

Контрольный план после recovery apply `client_001` дал `0/3/0` и 12 находок сканера — ложный дрейф,
не изменение инфраструктуры. **Live-инфраструктура не менялась, apply не требуется.**

- `modules/ozon_runtime`: убран `retry_config { retry_count = 0 }` у Scheduler — это значение по
  умолчанию (повторов нет), API его не хранит; `terraform test` и мутация следят, чтобы блок не вернулся.
- `plan_scan.py`, правило F: вычисляемые `creator`/`last_modifier` job'а Cloud Run допускаются только
  как ровно email провижионера и только если поле не задано в конфигурации (иначе — отказ; нет
  конфигурации ресурса — отказ). `tf_mutation_check.py` проверяет computed-only этих полей по схеме
  провайдера. 17 отрицательных контролей F, проверка нагрузки правила.

## 2026-09-25 — Tenancy T3.3: сканер плана понимает refresh-форму secret_id

План восстановления `client_001` (после частичного apply) — 23 create и 18 no-op — сканер отверг
4 ложными находками: после refresh провайдер пишет `secret_id` у `google_secret_manager_secret_iam_member`
полным именем `projects/<проект>/secrets/<id>`. `plan_scan._iam_target` сводит эту форму к `<id>`
только для проекта арендатора; чужой проект, номер, лишние сегменты — по-прежнему отказ.
## 2026-09-25 — Tenancy T3.3: чтение реестра образов провижионером доказано вживую

Первый apply `client_001` упал на `Jobs.CreateJob`: Cloud Run требует
`artifactregistry.repositories.downloadArtifacts` у создающей идентичности (провижионера), а не
только у сервис-агента. `roles/artifactregistry.reader` выдан провижионеру только на репозиторий
`mpa-runtime` (действует: `downloadArtifacts`, `get`). `iam_proposals.py` и `TENANCY_DESIGN §4a`
обновлены. Архитектура runtime не менялась, образ в проект арендатора не копируется.

## 2026-09-25 — PR-PLAN-1: версии плана продаж и помесячная траектория запаса

Контракт: `docs/plan/PR_PLAN_1_SALES_PLAN_TRAJECTORY_2026-09-25.md`. Control Tower, C1, Юнитка и
экономика не переключены и не изменены. Утверждений нет: план утверждает только владелец.

- **Новые таблицы `evetis_ref` (только добавление строк):** `PLAN_VERSION`, `PLAN_LINE_MONTHLY`,
  `PLAN_ASSUMPTION`, `PLAN_BOM_BASIS`, `INBOUND_LOT_EVENT`.
- **Изменение структуры `REF_SALES_PLAN_APPROVAL`:** добавлены две nullable-колонки,
  `content_sha256` и `effective_from_month`. Статусы событий: PROPOSED | APPROVED | REVOKED |
  WITHDRAWN. Второго реестра утверждений нет.
- **Новые представления `evetis_mart`:** `V_PLAN_LINE_MONTHLY_ALL` (включая адаптер legacy CT без
  копирования строк), `V_PLAN_VERSION_STATUS`, `V_SALES_PLAN_APPROVED`, `V_PLAN_PHYSICAL_MONTHLY`,
  `V_INBOUND_LOT_CURRENT`, `V_PLAN_TRAJECTORY_MONTHLY`, `V_PLANNING_EXCEPTIONS`,
  `V_PLANNING_SKU_OVERVIEW`, `V_PLANNING_HEADER`.
- **Изменение структуры колонок `V_SALES_PLAN_MONTHLY_CURRENT`** (PR-PROMO-4). Источник плана —
  `V_SALES_PLAN_APPROVED`, строки есть только в окнах утверждённых версий.
  - Убраны `scenario_code`, `ct_plan_status`, `plan_source_artifact`, `approved_scope`.
  - Добавлены `plan_kind`, `method_id`, `version_lifecycle_status`, `approved_content_sha256`,
    `effective_from_month`, `effective_to_month_exclusive`.
  - `planning_metrics_status` принимает значения COMPUTED | SALES_FACTS_UNAVAILABLE | BOM_BASIS_MISSING.
  - Типы плановых колонок сохранены (FLOAT64).
- **`V_SKU_INVENTORY_TRAJECTORY_MONTHLY_CURRENT`:** основа `APPROVED_SALES_PLAN` убрана, осталась
  `TARGET_REQUIRED_RUN_RATE`. Траектория плана теперь только в `V_PLAN_TRAJECTORY_MONTHLY`.
  Состав колонок не менялся.
- **Процедуры `evetis_ref`, только ручной CALL:** `sp_plan_register_legacy_ct`,
  `sp_plan_propose_observed_run_rate`, `sp_plan_event_core`, `sp_plan_submit`, `sp_plan_approve`,
  `sp_plan_close`, `sp_inbound_record`.
- **Проверки:**
  - DQ-набор `sales_plan` (P01–P18);
  - регрессия §17 на фикстурах: `tools/plan1_render.py`, 81 утверждение;
  - FX42 и I37/I39 PR-PROMO-4 переведены на контракт версий;
  - развёртывание: `tools/plan1_deploy.py`; откат: `sql/plan/plan1_rollback.sql`.
- **Исправление `sp_plan_propose_observed_run_rate` (после первого вызова в production):** в `UNION ALL` допущений `scope_month` был нетипизированным `NULL` (INT64). Теперь `CAST(NULL AS DATE)`. Транзакция первого вызова откатилась, записей не было.
- **Исправление `tools/lib/bq_readonly.strip_sql_comments`:** экранированный символ в строковом
  литерале (`'\n'`) больше не теряется. Раньше ломалась проверка ключевых слов в SQL с `'\n'`.
## 2026-09-25 — Tenancy T3.3: авторитетный ACL датасетов арендатора (security remediation)

**Не развёрнуто.** Первый реальный план `client_001` (`a7ba1c71…`, отклонён, не применялся) создавал
датасеты без `access`: BigQuery сделал бы провижионера OWNER — доступ к данным арендатора.

- `infra/tenant/main.tf`: `google_bigquery_dataset.access` авторитетный — `projectOwners` OWNER,
  runtime SA WRITER (`ozon_raw`) / READER (`ref`). `google_bigquery_dataset_iam_member` удалены из
  модуля; модуль отдаёт `runtime_email` после создания SA и больше не зависит от датасетов.
- `tools/tenancy/plan_scan.py`: правило D — `access` критичен и ровно равен контракту; правило E —
  вычисляемый `google_service_account.member` допустим только как собственный email SA контракта
  (ложное срабатывание на живом плане провайдера 7.x). `dataset_iam_member` — запрещённый тип.
- Тесты: 26 отрицательных контролей D/E, 2 мутации сканера, 3 мутации Terraform, точные ACL в
  `terraform test` для `client_001`/`client_002`. Синтетический план — в форме провайдера 7.x.

## 2026-09-25 — Tenancy: исправлена модель прав на state арендаторов (T3.3)

Живой первый `terraform init` T3.3 опроверг вывод T3.2: backend GCS при холодном init перечисляет
workspaces и требует `storage.objects.list` на весь бакет state. `TENANCY_DESIGN.md` §4a «State»
исправлен: листинг — отдельной ролью `mpaTenantStateLister` на бакет (имена и метаданные всех
объектов), содержимое — по-прежнему только `tenants/*`. Архитектура backend не менялась;
исполняемых проверок на эту тему не было. Только документация.

## 2026-09-25 — Tenancy T3.2b: первый выпуск образа runtime арендатора

**Образ опубликован в `mpa-platform/mpa-runtime`, но нигде не развёрнут.** Проектов арендаторов
нет, `terraform apply` не выполнялся, EVETIS остаётся на `sha256:24e3c6d6…`.

- `infra/tenant/runtime_release.json` — Ozon: `…/mpa-runtime/ozon-runtime@sha256:884ee5dd…`
  (раньше `null`). Источник выпуска — коммит `08f9438` (слияние T3.2), а не текущий `main`.
- `infra/tenant/releases/ozon/08f9438.json` — запись провенанса: коммит, дерево и хеши файлов
  контекста, хеш архива исходников, сборка Cloud Build `dc72ca9f` от `sa-runtime-builder`,
  базовый образ по digest, пакеты, проверки, «EVETIS не развёрнут».
- `infra/tenant/releases/ozon-runtime.cloudbuild.yaml` — сборка из архива коммита; гейт
  идентичности сборки, проверка состава `/app` и отказа без `GCP_PROJECT_ID` до публикации.
- `tools/tenancy/runtime_image_check.py` — проверка опубликованного образа без сети с
  конфигурацией двух синтетических арендаторов (драйверы `pipelines/ozon/tests`).
- Тесты: `tools/tests/test_tenancy_t32b.py`; `terraform test` — два прогона на настоящем digest
  (`client_001` и эфемерный `client_002`: один образ, разные проект, state, SA, окружение).
- `mpa-platform`: включены Cloud Build и Logging (зависимые API — автоматически), SA
  `sa-runtime-builder`, бакет исходников сборки; с устаревшего SA Cloud Build снята
  `roles/cloudbuild.builds.builder`. Структура колонок и расписания EVETIS не менялись.

## 2026-09-25 — Tenancy T3.2: универсальный корень Terraform арендатора и контракт реестра

**Не развёрнуто. Ни одного ресурса арендатора не создано, `terraform apply` не выполнялся.**

- `registry.py terraform-inputs <tenant_id>` — детерминированный контракт реестр → Terraform.
  Производственный экспорт принимает только `tenant_id` (канонический `tenants/`, строгий загрузчик).
- `tools/tenancy/ozon_contract.py` — единственная каденция Ozon и карта «сущность → таблицы» для
  выделенных арендаторов (сверка с EVETIS тестом; расписание EVETIS не менялось).
- `infra/tenant/` — один корень для всех арендаторов: API, датасеты `ozon_raw`/`ref`, 15 таблиц
  runtime для `client_001`, SA `sa-ozon-runtime`/`sa-ozon-scheduler`, контейнеры секретов без
  версий, job'ы Cloud Run на неизменяемом образе платформы. **Расписания создаются, но вызвать
  job не могут:** у SA планировщика нет `run.invoker` (пауза ставится вторым вызовом провайдера и
  механизмом безопасности не считается, ADR-08 И2). Проект и биллинг — человек; guards сверяют
  проект двумя API, родителя, номер, привязку биллинга; `billingEnabled` проверяется до плана.
- `pipelines/ozon/schema/` — схемы 21 таблицы `ozon_raw` и `ref.REF_SKU_CHANNEL_MAP` из метаданных
  EVETIS (без строк), включая 7 таблиц без DDL в Git. Паритет: офлайн с DDL, live с EVETIS — 0 расхождений.
  Структура колонок таблиц EVETIS не менялась.
- `tools/tenancy/plan_scan.py` — сканер плана по белому списку: принципалы IAM строго из контракта,
  ссылки на проекты в любой форме (ID, номер, домены SA, сервис-агенты, pkg.dev, gcr.io,
  URL-кодирование), бакеты, маркеры EVETIS и платформы, провайдеры, provisioners, источники данных,
  неизвестные на плане критичные значения, действия, право вызова Cloud Run.
- `.github/workflows/tenant-infra.yml` — только `workflow_dispatch` из `main`, вход только
  `tenant_id`, actions закреплены SHA, `init -lockfile=readonly`; fmt/validate/plan/сканер, **без apply**.
- AE: класс `tenant_provisioning` доверенной базы (P2-7 закрыт).
- Эксперимент backend GCS (живой, префикс удалён): state и блокировка работают без
  `storage.objects.list` — один бакет платформы, провижионер с условием на `tenants/*`.
- Архитектура: ADR-08 И1 (секреты вне state), И2 (активация расписаний), И3 (цель — только
  `tenant_id`); `analytics_share` — единственный клиентский интерфейс данных. Долг P2-9 уточнён.

## 2026-09-24 — OZON_Юнит_2025: визуальный паритет с WB_Юнит_2025 (только оформление)

Колонки, строки, значения, формулы, объединения, УФ и экономика не меняются.

- **Строка дня Ozon 25 → 21 px** (писатель ставит её всем секциям каждый прогон). 25 px были
  выведены из PDF-экспорта; в браузере строка WB ≈ 20,5 px, и Ozon был выше на 22 %.
  Заголовок / шапка / итог остаются 40 / 108 / 33 — как у текущего поколения WB (Октябрь 2026).
- **Цвет рамок как у WB:** контракт оформления хранил только стиль рамки, поэтому Ozon рисовал
  всё чёрным. Повторный замер WB добавил `borderColors`: контур заголовка SKU и итога `#5f6368`,
  сетка шапки `#9aa0a6`; решётка дня по-прежнему чёрная.
- Отчёт, репетиция и план вывода: `docs/ops/OZON_UNITKA_VISUAL_PARITY_2026-09-24.md`.

## 2026-09-24 — Tenancy T2.2: безопасность Ozon runtime и различающий прогон

Только код и тесты `pipelines/ozon/**` плюс документы. **Не развёрнуто:** образ Ozon runtime
в production прежний. Terraform, workflow, SQL, пространство имён арендаторов и BigQuery не
менялись. Закрывает P2-8 (находки L3, L4, L7, L8 ревью PR #171). Колонки и таблицы не
менялись.

- **Единая граница безопасности учётных данных** (`pipelines/ozon/runtime/common.py`).
  - СЕКРЕТЫ (Api-Key, client_secret, токен Performance) вырезаются подстрокой из всего,
    что покидает процесс, и заменяются маркером `<redacted:роль>`.
  - ИДЕНТИФИКАТОРЫ (Client-Id, client_id Performance) не вырезаются: короткий
    числовой Client-Id больше не подавляет события (L4).
- **До сериализации и до обрезки (L7).** Значения лога очищаются как структуры по всем
  экранированным формам. Текст ошибки обрезается только после вырезания: `_request`,
  `promo`, `_drop_staging`, составы поставок, SQL манифеста акций.
- **Двойной сбой (L3).** Необработанные исключения выводятся через `safe_excepthook`.
  Сбой журнала внутри обработки ошибки сущности поднимается как `JournalWriteError` с
  очищенной сводкой обеих ошибок, без неявной цепочки. Поток управления и код выхода
  прежние.
- **Различающий прогон в CI (L8):** `pipelines/ozon/tests/test_differential_compat.py`
  против замороженного runtime до T2 (`compat/baseline_pre_t2`, `dc7fda4`). 14 сценариев,
  2 перечисленные разрешённые разницы.
- **Поведение EVETIS** без секретов в выводе побайтно прежнее — это доказано прогоном.

## 2026-09-24 — Tenancy T2.1: укрепление реестра и пространства имён арендаторов

Только репозиторий: реестр, валидатор, схема `tenant.v1`, тесты и документы. Production,
Terraform, BigQuery, расписания, канонический SQL и Ozon runtime не менялись. Ничего не
развёрнуто, ни одного проекта не создано. Закрывает находки L1, L2, L5, L6 и I1 ревью PR #171.

- **Грамматика ID проекта арендатора (L6) заменена и ЗАМОРОЖЕНА** (ADR-08, раздел T2.1):
  `mpa-t-<slug>`, при занятом базовом ID — `mpa-t<r>-<slug>` (r = 2–9). Прежний хвостовой
  суффикс удалён: `client` + `001` совпадал с `client_001`. Новое необязательное поле
  `data_boundary.project_id_revision`. Подстроки, запрещённые GCP (`google`, `ssl`, `null`,
  `undefined`), отвергаются. `client_001` остаётся `mpa-t-client-001`; проект EVETIS не
  затронут.
- **Строгий JSON (L2).** Документы арендаторов и схема читаются одним загрузчиком
  (`validation.parse_tenant_json`). Повторяющиеся ключи на любой вложенности и NaN/Infinity
  отвергаются.
- **Полное совпадение (L5).** Идентификаторы проверяются через `re.fullmatch`, шаблоны схемы —
  целиком; `BI principals` — только ASCII.
- **Реестр (L1).** Состав `tenants/` задан белым списком: в `_schema/` — только
  `tenant.schema.json`. Символические ссылки и каталоги с именем, не допустимым как
  `tenant_id`, запрещены.
- **Авторитет реестра.** Новая команда `registry.py list`. Потребители получают арендаторов
  только через API реестра и только из целиком валидного реестра.
- **`schema_version` (I1)** — ровно целое `1`. Общий валидатор AE не менялся.
- **Открыто:** слабые места журнала runtime (L3, L4, L7, L8) → `TECH_DEBT.md` P2-8.

## 2026-09-24 — PR-PROMO-4: запасы и распродажа (контекст для акций)

Новые объекты; ни один объект Control Tower, evetis_ops, Юнитки, PR-PROMO-1/2/3 не меняется
(тела 20 объектов CT/evetis_ops закреплены проверкой I33). Второй системы запасов нет.

- **VIEW `evetis_mart`:** `V_INVENTORY_POSITION_HISTORY` (понятия запаса поверх
  `evetis_ref.CT_INVENTORY_SNAPSHOT_DAILY`), `V_SKU_SELL_THROUGH_CURRENT` (скорость 7/14/30/60/90,
  качество окна, покрытие, срок годности, буфер C1), `V_SKU_INVENTORY_TARGET_CURRENT` (требуемая
  распродажа к цели с происхождением), `V_SALES_PLAN_MONTHLY_CURRENT` (план CT и исполнение),
  `V_SKU_INVENTORY_TRAJECTORY_MONTHLY_CURRENT`, `V_BUNDLE_ASSEMBLY_CAPACITY_CURRENT`,
  `V_PROMO_INVENTORY_CONTEXT_CURRENT` (сценарии PR-PROMO-3 + контекст запаса, экономика дословно).
- **Таблицы `evetis_ref` (новые, пустые, пишет только владелец):** `REF_SALES_PLAN_APPROVAL`
  (утверждение версии плана CT), `REF_SKU_INVENTORY_TARGET` (цель остатка на дату).
- **Политика изоляции:** `evetis_mart` может читать `evetis_ops` (shared → shared; нужен
  `OPS_CONFIG.c1_expiry_margin_days` — буфер срока, решение владельца 12.09). RAW закрыт по-прежнему.
- **PR-PROMO-2 V24:** область сужена — `V_PROMO_INVENTORY_*` проверяется своим набором (I30).
- Запас устаревший по контракту CT (срез ФФ 09.09, SLA 7 дней) → требуемые скорости не считаются
  (`INVENTORY_STALE`); план CT не утверждён записью владельца → метрики плана пусты.
- Проверки: набор `inventory_context` (36 блоков), регрессия на фикстурах 43 оператора
  (45 сценариев спецификации), офлайн-тесты 18. Контракт:
  `docs/promotions/PR_PROMO_4_INVENTORY_SELL_THROUGH_CONTEXT_2026-09-24.md`.

## 2026-09-24 — Tenancy T1 + T2: контракт арендатора и переносимый Ozon runtime (ADR-08)

Изменение кода и контракта конфигурации. **Не развёрнуто:** изменённый Ozon runtime в
production не выкатывался, образ job'ов `ozon-*` прежний. Production, Terraform, BigQuery,
расписания и канонический SQL не менялись. Колонки и таблицы не менялись. Поведение EVETIS при текущем окружении job'ов прежнее — кроме
намеренного fail-closed по `GCP_PROJECT_ID`, который все job'ы `ozon-*` уже задают (проверено
2026-09-24).

- **ADR-08:** выделенный GCP-проект на внешнего клиента, EVETIS — унаследованный арендатор;
  `TENANCY_DESIGN.md` приведён в соответствие.
- **Реестр арендаторов:** `tenants/_schema/tenant.schema.json` (`tenant.v1`, только ссылки на
  секреты), `tenants/evetis/tenant.json` (только описание), `tenants/client_001/tenant.json`
  (синтетика). `tools/tenancy/` — единственный вывод имён, валидация, поиск учётных данных.
  Ворота CI `ci / tenancy`.
- **Ozon runtime, новые переменные окружения:** `OZON_SECRET_SELLER_CLIENT_ID`,
  `OZON_SECRET_SELLER_API_KEY`, `OZON_SECRET_PERF_CLIENT_ID`, `OZON_SECRET_PERF_CLIENT_SECRET`
  (по умолчанию — прежние имена `EVETIS_OZON_*`), `BQ_REF_DATASET` (по умолчанию `evetis_ref`),
  `STRICT_PAGE_CAPS` (по умолчанию 0 — прежнее поведение).
- **Ozon runtime и bootstrap:** `GCP_PROJECT_ID` обязателен; неявный проект EVETIS по умолчанию
  удалён.
- **Журнал:** значение загруженного секрета не попадает ни в `log()`, ни в
  `OZON_INGESTION_RUNS.error_message`. Проверка идёт по полному тексту до обрезки до 400
  символов.
- **Отложено в бэклог** (`docs/architecture/TECH_DEBT.md`):
  - P2-5 — границы суток и окна Performance длиннее 62 суток;
  - P2-6 — молчаливая потеря CSV-партии из одной кампании;
  - P2-7 — пути арендаторов в доверенной базе AE;
  - P3-4 — схема продаж Client #1.

## 2026-09-24 — GATE 10: автономный жизненный цикл Юнитки (WB + Ozon)

Экономика листов не менялась (регрессия `main` ↔ ветка: WB 138 суточных прогонов и Ozon план
записи — 0 расхождений). Меняется, КТО и КОГДА закрывает день и как растёт структура листа.

- **LCD по платформам.** WB — `LAST_CLOSED_DATE` (`ZZ_CONFIG!B2`), коммит ПОСЛЕ записи,
  перечитывания, QA и Integrity, compare-before-commit (`LCD_COMMIT_CONFLICT` ничего не перетирает).
  Ozon — собственный `OZON_LAST_CLOSED_DATE` (`ZZ_CONFIG!B30`), готовность по окнам
  `ozon_raw.OZON_INGESTION_RUNS`. До миграции Ozon читает `B2` (режим LEGACY) и LCD не пишет.
- **ZZ_CONFIG, новые строки 29–34** (создаёт admin-загрузчик миграции, `B2`/`B3` не трогаются):
  29 заголовок блока; 30 `OZON_LAST_CLOSED_DATE` (засев = число из `B2`); 31 `WB_LCD_MODE`,
  32 `WB_MANUAL_LCD`, 33 `OZON_LCD_MODE`, 34 `OZON_MANUAL_LCD` (AUTO | MANUAL; ручная дата —
  только подмена кандидата). Новый именованный диапазон `OZON_LAST_CLOSED_DATE` → `ZZ_CONFIG!B30`.
- **Формулы листа Ozon:** ссылки `LAST_CLOSED_DATE` → `OZON_LAST_CLOSED_DATE` (одноразово,
  `ozon-unitka-lcd-migration`; значения до/после побайтно равны). Формулы WB не меняются.
- **Структура:** секция нового месяца WB создаётся суточным циклом каноническим генератором
  (`unitka-month-prep` — только администрирование и восстановление). Лист Ozon при новом SKU
  вставляет блок из 25 колонок перед хвостом владельца; геометрия, зеркало LCD и префикс правил
  УФ выводятся из листа — константы `OZON_UNITKA_TAIL_FIRST_COLUMN`, `OZON_UNITKA_BLOCK_SLOTS`,
  `OZON_UNITKA_LCD_REF`, `OZON_UNITKA_EXISTING_CF_RULES` больше не авторитетны. Устраняет
  накопление УФ с 01.10.2026 (правил 43 + 23 × секций при снятии фиксированных 434).
- **Регрессия инцидентов:** 23.09 (LCD WB раньше записи) и 24.09 (гонка WB/Ozon на общем `B2`:
  23.09 на листе Ozon стал закрытым пустым днём; восстановлен catch-up-прогоном 24.09 11:02 МСК).
- Отчёт и ранбук: `docs/ops/GATE10_PRE_PRODUCTION_GATE_2026-09-24.md`.

## 2026-09-24 — PR-PROMO-3: экономика акций на каноне Forward economics

Новые объекты; существующие объекты, колонки, Юнитка и канон экономики не менялись.

- **Снимки базиса (append-only таблицы):** `wb_raw.WB_PROMO_ECONOMICS_BASIS_SNAPSHOT`,
  `ozon_raw.OZON_PROMO_ECONOMICS_BASIS_SNAPSHOT` — копия канонических вью WB_FE_V1 и Ozon
  FORWARD_MODELLED на каждом слоте наблюдения акций. Процедуры
  `wb_mart.sp_snapshot_wb_promo_economics_basis`, `ozon_mart.sp_snapshot_ozon_promo_economics_basis`;
  расписание — `infra/terraform/promo_economics_snapshot.tf`.
- **VIEW:** `wb_mart.V_WB_PROMO_ECONOMICS_{BASIS,SCENARIO}_HISTORY`,
  `ozon_mart.V_OZON_PROMO_ECONOMICS_{BASIS,SCENARIO}_HISTORY`,
  `evetis_mart.V_PROMO_ECONOMICS_{SCENARIO_HISTORY,SCENARIO_CURRENT,COVERAGE_CURRENT}`.
- Вклад при цене акции = `P × удерживаемая доля − постоянные издержки` из снимка канона;
  EXPECTED, downside своей площадки, break-even, требуемый рост продаж с граничными случаями.
- Проверки: `sql/promotions/pr_promo3_economics_validation.sql` (набор `promo_economics`),
  регрессия `tools/promo_economics_render.py run fixtures`, мост к Юнитке (замер)
  `sql/promotions/pr_promo3_unitka_bridge.sql`. Откат — `sql/promotions/pr_promo3_rollback.sql`.
- PR-PROMO-2 V24 сужен до вью состояния: вью экономики проверяет E20.

## 2026-09-24 — AE v1: атакующий разбор безопасности (Git, выключен, IAM не менялся)

Что обнаружено: живой WIF отдаёт `sa-deployer`/`sa-terraform-plan` любому workflow, а
`sa-terraform-apply` — любому workflow на `main`, включая job'ы AE (снимок: 24/25 FAIL). В коде
AE доверенный шаг `verify` исполнял инструмент анализа влияния из песочницы кандидата рядом с
токеном записи. Воспроизведение недоверенного вывода было fail-open без `--expect`.
Переименование из запрещённого пути не замечалось. PR от `GITHUB_TOKEN` доходил до «готово» без CI.

Что изменено: WIF по точным `workflow_ref`/`job_workflow_ref` (`wif.tf`, `autonomy.tf`, **не
применено**) и проверка `tools/autonomy/wif_check.py`. Доверенная база (TCB, 7 классов) →
`HUMAN_DECISION_REQUIRED`. Состояния `AWAITING_VERIFICATION` → `READY_FOR_HUMAN_REVIEW`, диспатч
`sql-current.yml`/`ci.yml` (добавлен `workflow_dispatch`, из `ci.yml` убран pip-кэш). Спецификация
федерации Anthropic (`quality/autonomy/anthropic_federation.json`). Синтетическая цель ввода в
эксплуатацию (`execute: false`, мишень `tools/commissioning/ae_canary.py`). У `autonomy-watch`
убрано расписание. Действия закреплены по SHA, входы workflows строго проверяются.

Листы Google Sheets и объекты BigQuery не затронуты. Проверка: `tools/tests` 679 passed (AE 294),
`validate_current_sql` C1–C18, actionlint, `terraform validate`. Отчёт:
`docs/architecture/AE_V1_SECURITY_COMMISSIONING.md`, раскатка — `AE_V1_RUNBOOK.md` §2.

## 2026-09-24 — Autonomous Engineering v1: контур наблюдатель → инженер → ревьюер → гейткипер (Git, выключен)

Реализован в Git, **выключен** (`AE_ENABLED` не задан). Production не менялся, IAM, расписания и
Terraform не применялись.

- **Детерминированный каркас** `tools/autonomy/`: наблюдатель без модели, машина состояний с
  долговременной записью, гейткипер (модель может только ужесточить итог), детектор ослабления
  ворот, публикатор только в `ae/*` и только draft PR, аудит мутаций по журналу BigQuery.
- **Схемы** `quality/autonomy/`: инцидент, цель, отчёт инженера, вердикт ревьюера, запись прогона;
  единая политика бюджетов и запретов `policy.json`.
- **6 workflows** `autonomy-*.yml`: каждая роль — отдельная эфемерная машина; авторитетное состояние
  пишут только доверенные jobs; недоверенный вывод воспроизводится по sha256 из outputs.
- **Terraform (не применено)**: `sa-ae-reader` только с ролями чтения; **привилегированные SA
  `deployer` и `terraform_apply` привязаны к своим workflow-файлам** — до этого их мог получить
  любой workflow репозитория / любой workflow на main.
- **Приёмка A–F**: 111 тестов AE, весь `tools/tests` — 496 passed (после слияния PROMO-2). Живой наблюдатель на production:
  HEALTHY без вызова модели; попутно пойман новый выкуп CIS без документа (детектор UBR-012).
- **Канарейка UBR-011** подготовлена, не запущена (`execute: false`).
## 2026-09-23 — PR-PROMO-2: каноническое состояние акций WB и Ozon (16 новых VIEW)

Новые объекты, существующие колонки и объекты не менялись. Экономики и рекомендаций нет.

- **`wb_mart`** (вне `sql/current`, датасет не канонизирован): `V_WB_PROMO_OBSERVATION_HISTORY`,
  `V_WB_PROMO_HISTORY`, `V_WB_PROMO_RANGING_HISTORY`, `V_WB_PROMO_SKU_EVIDENCE_HISTORY`,
  `V_WB_PROMO_SKU_STATE_HISTORY`.
- **`ozon_mart`** (`sql/current`, `pending_deploy`): `V_OZON_PROMO_OBSERVATION_HISTORY`,
  `V_OZON_PROMO_HISTORY`, `V_OZON_PROMO_SKU_EVIDENCE_HISTORY`, `V_OZON_PROMO_SKU_STATE_HISTORY`.
- **`evetis_mart`** (`sql/current`, `pending_deploy`): `V_PROMO_OBSERVATION_HISTORY`,
  `V_PROMO_STATE_HISTORY`, `V_PROMO_STATE_CURRENT`, `V_PROMO_SKU_EVIDENCE_HISTORY`,
  `V_PROMO_SKU_STATE_HISTORY`, `V_PROMO_SKU_STATE_CURRENT`, `V_PROMO_OBSERVABILITY_CURRENT`.
- Состояние товара в акции — не булево: оси `participation_state` и `auto_add_state`, итог
  `resolved_state` по правилам R1–R6 с классом доказательности. Автоакции WB —
  `NOT_OBSERVABLE` на уровне акции, строк SKU для них нет.
- Проверки: `sql/promotions/pr_promo2_canonical_validation.sql` (набор `promo_canonical_state`),
  регрессионные сценарии — `tools/promo_canonical_render.py run fixtures`. Откат —
  `sql/promotions/pr_promo2_rollback.sql`. Контракт —
  `docs/promotions/PR_PROMO_2_CANONICAL_STATE_2026-09-22.md`.

## 2026-09-21 — OZON UNITKA: боевой лист переведён на 25 колонок (Gate 6B)

`OZON_Юнит_2025` мигрирован: `465 x 404 -> 650 x 574` за 116 с, 39 батчей. WB не тронут,
BigQuery не менялся, деплоя и планировщика не было.

- **Механизм тот же, что дважды отработал в TEST**: 16 расширений по одной колонке внутрь
  каждого существующего блока справа налево, затем вставка 150 колонок (6 новых блоков)
  перед панелью владельца, затем 185 строк и 4 колонки. Блоки 12..561, панель владельца
  562..570, зеркало LCD в VA.
- **Панель владельца не пострадала**: 0 расхождений на 465 × 9 после переезда 396..404 → 562..570.
- **Корзина сохранена**: 2 183 → 2 183, расхождений 0, стёртых 0, выдуманных нулей 0.
  Карта построена из живого боевого листа непосредственно перед записью.
- **Сверка сутки × SKU**: 1 808 строк, 0 расхождений по заказам, отменам, цене, комиссии
  и логистике. Итоги апреля–сентября совпали с контролями Gate 6A до 0,000000.
- **«Прочие прямые» видны**: 17 726,41 в листе = столько же по составу движка, включая
  августовские 9 350,08 ₽ сбора первых отзывов. Premium остался расходом кабинета.
- **Выкупы 5 из 5** документальными суммами. Объединений 1 604, УФ 434/7 221, дубликатов и
  выходов за сетку нет.
- **Повторную запись в боевой лист не делали**: свойство доказано двумя реальными прогонами
  в TEST. Вместо неё собран план заново на живом размере — вставок 0, значения, формулы и
  объединения идентичны.
- Открытый косметический пункт: подпись блока осталась `9099514444` (канон — `909951444`).
  На экономику не влияет, идентичность берётся из справочника.

## 2026-09-21 — OZON UNITKA: миграция на 25 колонок ИСПОЛНЕНА в TEST-книге

Боевая книга не изменялась (0 записей), BigQuery не менялся, деплоя не было.

- **Переход 24 → 25 отработал с первого прогона.** `465 × 404 → 650 × 574` за 113 с.
  Две разные вставки в обязательном порядке: 16 расширений по одной колонке ВНУТРЬ каждого
  существующего блока справа налево (393, 369, …, 33), затем одна вставка 150 колонок
  (6 новых блоков) перед уехавшей к 412 панелью владельца, затем 185 строк и 4 колонки.
  Итог: блоки 12..561, панель владельца 562..570, зеркало LCD в VA.
- **Мигрировали пересобранную копию боевого листа, а не TEST-лист.** `OZON_Юнит_2025` в TEST
  уже 24-колоночный мигрированный (650 × 552, 728 правил УФ вместо канонических 434) — на нём
  нечего расширять. База собрана из боевого листа побайтно (465 × 404, 1 483 объединения, 0 УФ).
- **Корзина сохранена полностью: 2 183 → 2 183.** Ноль расхождений, ноль стёртых, ноль
  выдуманных нулей. Без механизма `cartBy` запись затёрла бы все 2 183 наблюдения.
- **Панель владельца не тронута**: 0 расхождений на 465 × 9 против боевого листа.
- **«Прочие прямые» видны и сходятся**: 17 726,41 в листе = 17 726,41 по составу движка,
  включая августовские 9 350,08 ₽ сбора первых отзывов. Ссылка в формуле прибыли ровно одна,
  литералов расхода не осталось. Наследие WB в шапке исправлено.
- **Итоги апреля–августа совпали с контролями Gate 5M до 0,000000.** Сентябрь разошёлся на
  +5 706,645 — загрузчик в 16:00 привёз пять доставленных отправлений 16–19.09 без начислений
  комиссии; разложение точное, необъяснённого остатка нет.
- **Выкупы 5 из 5** попали в лист документальными суммами. Premium остался вне SKU.
- **Идемпотентность исполнена, а не доказана рассуждением.** Второй прогон на уже мигрированном
  листе: правил 434→434, диапазонов 7221→7221, объединений 1604→1604, сетка и корзина без
  изменений. Блоки не расширились повторно, панель не уехала, УФ не задвоилось.
- Найденные и исправленные по ходу дефекты сборщика входа: панель владельца принималась за блок;
  подпись `9099514444` двоила SKU; «первая активность» считалась по отправлениям вместо витрины,
  из-за чего два SKU получали блок на месяц позже.

## 2026-09-21 — OZON: блок 25 колонок, «Прочие прямые» и сохранение корзины (запись в лист НЕ выполнена)

Боевой лист не изменялся, WB не тронут, BigQuery не менялся, деплоя не было.
Gate 6A остановлен до записи: PREWRITE_GO_NO_GO = NO_GO.

- **Проба API воронки — решающая.** `hits_view`, `hits_tocart`, `conv_tocart` и все их варианты
  возвращают `400 deprecated metrics used` на действующем ключе. Контрольный запрос доказывает,
  что API отличает «метрика снята» от «метрики нет»: несуществующая даёт другой текст ошибки.
  Живыми остались только `ordered_units` и `revenue`. Эндпоинты `/v2` и `/v3` — 404.
  **Это не Premium и не права: метрики нет ни у кого.** Подписка остаётся расходом кабинета,
  и с доступом к аналитике не связана.
- **Найдена и закрыта опасность стирания.** В боевом листе колонка «Положили в корзину» содержит
  **2 280 заполненных ячеек** (1 750 больше нуля, 530 наблюдённых нулей, строки 50–464) — настоящие
  наблюдения времён, когда метрика работала. Сетка значений писателя заполняется пустыми строками,
  поэтому запись СТЁРЛА БЫ их все. Добавлен проброс `cartBy` в `composeMonth`: значения читаются
  из листа и проносятся через запись без изменений, как доказанные снимки остатка.
- **Блок Ozon стал 25 колонок** (у WB остаётся 24). Карта смещений вынесена в
  `ozon/offsets.ts`; WB-константа не тронута, и регрессия это проверяет явно.
  Новая колонка «Прочие прямые» — смещение 21, между «Хранение» (20) и «налог» (22).
  Всё, что левее вставки, не сдвинулось: воронка и цена остались на местах.
- **Прочие прямые стали видимыми.** Раньше величина вшивалась литералом в формулу прибыли и
  нигде не показывалась. Теперь она лежит в своей колонке, а формула вычитает её ссылкой —
  сумма та же, но расход видно.
- **Миграция ширины 24 → 25 — это ДВЕ разные вставки**, и путать их нельзя. Добавлен
  `widenBlockAt`: каждый из 16 существующих блоков получает колонку ВНУТРИ себя (иначе легаси-апрель
  01–16 окажется под чужими смещениями), и только потом перед хвостом владельца вставляются
  6 новых блоков по 25. Расширения идут справа налево. Итог: блоки 12..561, хвост владельца
  562..570, лист 650 × 574.
- **Снимок до миграции снят** и лежит в `artifacts/gate6a/`: значения, объединения, геометрия,
  sha256 значений и форматов, отпечаток WB. Форматы (96 МБ) в Git намеренно не положены —
  хранится их хеш.
- **Почему остановились.** Механизм `widenBlockAt` ни разу не исполнялся на живом листе, а
  репетиции в этом проекте каждый раз находили настоящий дефект. Условия §22 не выполнены:
  ожидаемый лист офлайн не собран, репетиция на TEST не проведена. Писать в боевой лист в таком
  состоянии — рисковать наполовину мигрированным листом.

## 2026-09-21 — OZON: модель выкупа и возвращённые расходы SKU РАЗВЁРНУТЫ в production BigQuery

Google-лист не менялся, WB не тронут, Cloud Run и Scheduler не трогались, push/merge не делались.

- **Развёрнуто пять объектов** в порядке зависимостей: `ozon_mart.V_OZON_CIS_BUYOUT` (новый) →
  `FCT_OZON_PNL_MONTHLY` → `FCT_OZON_SKU_PNL_DAILY` → `FCT_OZON_SKU_PNL_MONTHLY` →
  `evetis_mart.FACT_SKU_DAILY`. У каждого тело, прочитанное обратно из production, совпало
  с каноническим хешем побайтно.
- **Дрейфа источников нет.** Факты окна 2026-04-17..2026-09-20 побайтно совпали со снимком
  Gate 5L: 0 добавленных строк, 0 удалённых, 0 расхождений по 17 полям в шести месяцах.
  Поэтому контрольные значения Gate 5L остались действительными как приёмочные.
- **Читка из production совпала с ожиданием до 0,000000000** во всех шести месяцах.
  Окно: апрель −2322,921832 · май −2395,514435 · июнь −850,698032 · июль 5118,386278 ·
  август 6864,378785 · сентябрь −20196,684774 (LCD 2026-09-20).
- **Пять выкупов в production верны**: 854,56 · 560,00 · 1210,72 · 643,44 · 611,52.
  Реестр 35 строк, дубликатов нет, DOCUMENT_ONLY=0, BQ_ONLY=0.
- **Потерянные расходы SKU видны**: `sku_promotion_rub` = 10 428,67 ₽.
  `UNCLASSIFIED_FINANCE_AMOUNT` = 0,00 — неизвестный будущий тип по-прежнему останется видимым,
  а не утонет в «прочих».
- **Флаги полноты**: commission_missing_qty = 0, cogs_missing_qty = 0,
  commission_not_applicable_qty = 35, buyout_revenue_unproven_qty = 0.
- **Premium остался расходом кабинета**: май 9 990,00 ₽ в `marketplace_fixed_costs_rub`,
  июнь–август 0; строк, достижимых с зерна SKU, — ноль.
- **Обычные продажи не затронуты**: 400 контрольных отправлений за 5 месяцев и 2 ставки,
  отклонений 0. Помесячная декомпозиция: Δвыручки = поправка выкупа, Δкомиссии = снятое
  «восстановление», Δпрочих прямых = 0. NORMAL_SALE_UNEXPECTED_DELTA = 0,00.
- **Паритет сутки→месяц**: 175 пар, 0 несопоставленных, 0 по количеству, максимум по деньгам
  0,005 ₽ при документированном допуске 0,01 ₽ (месячные вью округляют, суточная — нет).
- **Откат готов и проверен**: `docs/ops/GATE5M_ROLLBACK_RUNBOOK.md`, пять операторов в обратном
  порядке, четыре CREATE OR REPLACE прошли dry-run, пятый — DROP нового объекта. Дословные тела
  до развёртывания лежат в `artifacts/gate5m/predeploy/`.
- **Манифесты переведены** из `pending_deploy` в `captured_live` только ПОСЛЕ читки, с
  `preflight_parity = DEPLOYED_AND_READBACK_MATCH`.

## 2026-09-21 — OZON: forensic май–август, закрытие выкупов и потерянные расходы SKU (только Git)

В BigQuery не записано ничего, production-лист не менялся, WB не тронут, деплоя не было.

- **Материал.** 56 первичных документов Ozon за май–август 2026, все хеши различны, периоды взяты
  ИЗ СОДЕРЖИМОГО, а не из имён файлов: три файла «Отчет о суммах услуг… (1)/(2)/(3)» оказались
  июнем, июлем и августом. Инвентарь — `docs/ozon/OZON_DOCUMENT_INVENTORY_2026-05_2026-08.json`.
- **Пять выкупов закрыты документами.** 0136161223-0034-1 → 854,56 (отчёт №4843050);
  0144805755-0262-1 → 560,00 (№5236973); 0151252173-0059-1 → 1210,72 (№506808);
  0155570588-0181-2 → 611,52 и 91224369-0020-1 → 643,44 (№1963183). Каждая сумма прослежена
  до строки «Выкуп товара у селлера» и до платёжного поручения. `buyout_revenue_unproven_qty` = 0.
- **Два вида первичного документа.** «Отчёт о выкупленных товарах» даёт справочную цену И дисконт;
  «Детализация по выкупленным товарам» даёт только цену реализации. У трёх строк дисконт остаётся
  NULL и НЕ достраивается: документ доказывает сумму, а не ставку.
- **Потерянные расходы SKU.** Начисления 116 «Сбор первых отзывов», 74 «Звёздные товары» и
  48 «Бонусы продавца» приходили СО SKU, но не попадали ни в одну корзину витрины — −10 428,67 ₽
  за историю, из них −9 350,08 ₽ в августе. Новая корзина `sku_promotion_rub`: это маркетинг,
  поэтому не досыпается в логистику, и не смешивается с рекламой — там атрибуция CPC, а не факт
  начисления. Провенанс сохранён в аудит-следе движка.
- **Незаклассифицированный тип.** type 6 не входил ни в одну корзину. Сумма 0,00 ₽, но
  неклассифицированный тип — будущая утечка; отнесён к прочим расходам.
- **Premium — расход кабинета.** Май 9 990,00 ₽ (УПД №41833636, совпал с type 52 в BigQuery),
  июнь–август отсутствует: подписка прекращена, это не сбой загрузки. В юнит-экономику SKU не
  входит и размазыванию не подлежит. Распознаётся по type_id, хардкод `premium = 0` запрещён.
- **Сверки, сошедшиеся точно.** Логистика и услуги реализации: документ = BigQuery ДО КОПЕЙКИ во
  все четыре месяца (9 981,83 / 6 136,57 / 6 638,25 / 14 793,50). Компенсации августа 3 150,10.
  Звёздные товары мая 413,19. Выкупы: 35 в документах = 35 в BigQuery, ни одного в одну сторону.
  Пробелов комиссии у обычных продаж за май–август — 0.
- **Деньги.** Окно Юнитки: апрель −681,27, май −423,54, июнь −431,20, июль −1 444,65,
  август −10 316,40, сентябрь 0. Каждая дельта разложена на выкуп + налоговый резерв + продвижение;
  необъяснённого остатка нет (0,000000).
- **Проект колонок листа.** `docs/ozon/OZON_UNITKA_COLUMN_DESIGN_2026-09-21.md`: мёртвая колонка
  «Положили в корзину» → «Прочие прямые», и «цена минус комиссия WB» → «цена минус комиссия»
  (наследие WB в листе Ozon). НЕ реализовано: production ещё 465 × 404, геометрия Gate 5D–5K туда
  не перенесена, и менять колонки до Gate 6A — значит обесценить доказанные воспроизведение
  и идемпотентность.
- **Контракт источников.** `docs/ozon/OZON_FINANCIAL_SOURCE_OF_TRUTH.md` — матрица «метрика →
  источник → сверка → зерно → политика даты → состояния полноты» и явный список account-level
  расходов, которые размазывать по SKU запрещено.

## 2026-09-21 — OZON: выкуп товара у продавца стал отдельным типом операции (только Git, не развёрнуто)

В BigQuery не записано ничего, production-лист не менялся, WB не тронут, деплоя не было.

- **Причина.** 35 отправлений в Беларусь моделировались как обычная агентская продажа: выручкой считалась
  справочная цена покупателя, а «Дисконт по категории, %» из первичного документа записывался в комиссию
  через захардкоженный `V_OZON_COMMISSION_RECOVERY` (29 строк). Но в документе «Отчёт о выкупленных товарах»
  Покупатель — ООО «Интернет Решения», Продавец — владелец: это купля-продажа, а не агентский договор, и
  агентского вознаграждения у операции не существует как факта.
- **Доказательство.** 14 документов, 30 отправлений (05.2025–04.2026). Тождество
  `цена реализации = справочная × (1 − дисконт)` — 30 из 30 точно. Цепочка сходится по номеру документа:
  отчёт о выкупе №4580668 (1 600,60) → строка «Выкуп товара у селлера» №4580668 в отчёте о взаиморасчётах →
  платёжное поручение №424214 на ту же сумму. Потоки не пересекаются: ни одного выкупа нет в «Позаказном
  отчёте о реализации» (163 отправления), в эквайринге (152 строки) и в ПВЗ/курьерах (172 строки).
  Все 29 прежних «восстановленных комиссий» — EXACT_DOCUMENT_MATCH с дисконтом документа.
- **Объекты.** Новый `ozon_mart.V_OZON_CIS_BUYOUT` (30 строк, провенанс — номер документа и период).
  Переписаны `FCT_OZON_SKU_PNL_DAILY`, `FCT_OZON_SKU_PNL_MONTHLY`, `FCT_OZON_PNL_MONTHLY`,
  `evetis_mart.FACT_SKU_DAILY`. Инлайн-CTE `rec_comm` удалён из обоих месячных вью.
  `V_OZON_COMMISSION_RECOVERY` выведен из использования, но **не удалён** — это точка отката.
- **Контракт полноты.** Комиссия получила три состояния вместо двух: `PRESENT`, `MISSING`,
  `NOT_APPLICABLE`. Новые поля витрины: `commission_not_applicable_qty`, `buyout_revenue_unproven_qty`,
  `buyout_revenue_unproven_rub`. Выкуп больше не завышает `commission_missing_qty` (6 → 0).
- **Деньги.** Выручка −9 740,08, комиссия −9 637,60, вклад −102,48 — одна строка `84981214-0073-1`
  (май 2025, дисконт 21 %, документ есть, «восстановления» не было). Строки, количества, логистика,
  эквайринг и себестоимость не изменились. В окне Юнитки затронут только апрель 2026: +8,7824, потому что
  налоговый резерв 2 % считается от выручки (998,00 × 0,02 против 558,88 × 0,02).
- **Остаточный пробел.** Пять выкупов за 05–08.2026 без первичного документа (справочная выручка 6 929 ₽).
  Ставка к ним не применяется: строка несёт справочную цену и одновременно флаг непроверенной выручки.
- **Состояние.** Все переписанные объекты — `sync_state = pending_deploy`,
  `canonical_schema_verification = unverified`. Проверка выполнена read-only: тела pending-вью подставлены
  инлайном в SELECT. Порядок развёртывания и откат — в манифесте миграции 5.0.0.

## 2026-09-20 — UNITKA: вторая эпоха параметра себестоимости — $R$45 и $S$45 (только код, только Git)

Книга НЕ менялась, `S45` не записана, формулы не переставлены, вью не переопубликованы, образ не задеплоен.

- **Причина.** Книга держит себестоимость блока 252442517 не литералом, а ссылкой на параметр строки 45, и
  правка самой `$R$45` пересчитала бы 20 закрытых месяцев (1 180 формул). Исправить сентябрь 2026 и дальше,
  заморозив закрытые месяцы, можно только второй ячейкой-эпохой. Но `APPROVED_COGS_REFS` был `['R45']`, и
  предпусковой аудит показал: перевод формул на `$S$45` без правки кода (а) не убрал бы ошибку Guard, а
  подменил бы `COGS_SOURCE_MISMATCH` на `COGS_ZERO_OR_MISSING` на тех же 19 SKU-днях и (б) сломал бы
  подготовку ноября — `monthprep.extractPredecessorParams` зовёт тот же `parseCogsTerm` и отказал бы
  с `TEMPLATE_MISMATCH`.
- **Изменено (одна строка + комментарий):** `APPROVED_COGS_REFS = ['R45', 'S45']`. Список задаёт сразу три
  вещи: какие ячейки читает `readCogsRefs`, что принимает `parseCogsTerm` и какой терм подготовка месяца
  переносит в следующий месяц — поэтому больше ничего менять не потребовалось.
  `$R$45` — замороженный параметр закрытых месяцев, `$S$45` — текущий.
- **Белый список остаётся явным:** `$T$45`, `$Q$45`, `$A$45`, `$S$44`, `$S$46`, `$SS$45` и относительные
  формы по-прежнему `UNRECOGNISED` и fail-closed. Строка 45 целиком НЕ открыта.
- **Проверено на живой книге, только чтением.** Патченный Guard против реальной сентябрьской секции:
  при текущем состоянии (AI на `$R$45`) — `COGS_SOURCE_MISMATCH`, 19 недействительных SKU-дней, то есть
  поведение production не изменилось; при гипотетическом переводе блока на `$S$45` = 231,38 — у 252442517
  **ноль** замечаний; при переставленных формулах и ещё не записанной `S45` — `SHEET_BLANK`, fail-closed.
- **Не менялось:** канон COGS в BigQuery, контракт цены, контракт отмен, СПП, генерация формул (кроме
  приёма `$S$45`), семантика сверки.
- Тесты: 827 (+23), включая перенос эпохи в подготовке месяца и оба рассогласования AI ↔ Y.

## 2026-09-20 — UNITKA: контракт цены — один на суточный слой и слой сверки (только Git)

Вью в BigQuery не переопубликованы, образ не задеплоен, лист не менялся, ремонт не выполнялся.

- **Причина — боевая регрессия.** Подстановка цены из воронки жила только в `V_UNITKA_RECON_FACT`. Суточный
  писатель строит план по `V_UNITKA_DAILY_FACT`, где цена оставалась `NULL`, и после ремонта пяти цен
  контролируемый observe `unitka-engine-prod-sj7z6` запланировал их **СТЕРЕТЬ**: 5 ячеек вида `DS744 price 806→`
  (`plan.ts` пишет `want = NULL` пустой строкой). Ближайший прогон с записью откатил бы ремонт на −2 698,83 ₽.
- **Изменено:** `V_UNITKA_DAILY_FACT` получила тот же контракт цены, что и слой сверки — выражения
  `funnel_fallback_ok`, `price` и `price_source` ДОСЛОВНО совпадают в обоих файлах, тест сравнивает их текст
  побайтово и падает при расхождении. Приоритет: `FACT_ORDERS` → `FUNNEL_FALLBACK` по шести условиям → `NULL`.
  Широкого `COALESCE` нет, `ELSE` у `CASE` нет: неразрешённый случай остаётся `NULL`, цена не выдумывается.
- **Допуск подстановки (все шесть через AND):** Orders API не дал цену И не дал НИ ОДНОГО заказа
  (`fact_order_qty = 0`) И счётчик Unitka взят из воронки И он положителен И равен `orders` И сумма воронки > 0.
  Это исключает приём расхождения счётчиков, отмены Orders API, цену в день без заказов и деление на ноль.
- **Проверено на живых данных, только чтением:** пять доказанных строк дают 806 / 1120 / 806 / 1120 / 1274 с
  происхождением `FUNNEL_FALLBACK`; кандидат и слой сверки совпали на **127 из 127** SKU-дней с заказами
  (0 расхождений цены и происхождения); полный набор изменённых строк — **ровно 5**, все `NULL → значение`;
  по остальным колонкам (переходы, корзины, заказы, отмены, остаток, реклама, хранение, происхождение заказов
  и отмен) на всех 475 строках **0** отличий; план суточного прогона против текущей книги — **0 ячеек**,
  разрушительных правок цены 0.
- **Не менялось:** контракт отмен PR #151, COGS, СПП и блогеры, подготовка месяца и дописывание SKU, окно и
  эпоха сверки, Terraform, расписания.
- Тесты: 804 (+13), из них 15 состязательных случаев исполняются на живом BigQuery над синтетическим массивом.

## 2026-09-20 — UNITKA: контракт отмен — одно событие влияет на финансовый результат один раз (только Git)

Документ: `docs/UNITKA_CANCELLATION_CONTRACT_2026-09-20.md`. Вью в BigQuery не переопубликованы, образ не
задеплоен, лист не менялся, формулы листа не трогались.

- **Причина:** `Q` берётся из воронки, `S` бралось из Orders API как ВСЕ отмены на дату заказа. Заказ, отменённый
  в день заказа, воронка в `Q` не включает — значит формула `W = Q·AI − X − AG − S·(AI + AF + REV) + Y` снимала
  прибыль, которой не добавляла. Двойной учёт.
- **Доказательство (не предположение):** официальный экспорт воронки WB за 01–19.09.2026, 466 строк SKU×день.
  На 129 SKU-днях с заказами: «Отменили» воронки = отмены СЛЕДУЮЩИХ дней в 128 случаях (единственное исключение —
  отмена, которую не отдал Orders API). Отмена дня заказа не попадает НИ в «Заказали товаров», НИ в «Отменили».
- **Изменено:** `cancels` в `sql/unitka/engine_v1_views.sql` и `sql/unitka/reconcile_v1.sql` считает только
  `cancel_dt > order_date`; отмена дня заказа остаётся диагностикой `same_day_cancel_qty`. Guard: расхождение,
  полностью объяснённое отменой дня заказа, — `INFO` и действительная строка (вердикт
  `SAME_DAY_CANCEL_EXCLUDED_BY_FUNNEL`), необъяснённое — по-прежнему `DATA_ERROR`.
- **Затронуто в сентябре:** ровно 4 SKU-дня (09.09/535580776, 10.09/535581674, 11.09/438775617, 18.09/535580776),
  эффект +1 013,62 ₽. Период XLSX-бэкфилла уже был корректен.
- **Не менялось:** формулы листа, разрешение цены и fallback, окно и эпоха сверки, COGS, расписания, Terraform.
- Тесты: 791 (+3). Исправленный текст вью проверен на живых данных только чтением.

## 2026-09-20 — UNITKA FINANCIAL INTEGRITY · разделение способностей прогона: контролируемый observe умеет писать снимок наблюдаемости (только Git)

Документы: `docs/UNITKA_FIN_INTEGRITY_V1.md` §7a, runbook §5d. Terraform, вью и схемы таблиц не менялись.

- **Причина (Rollout Gate 4):** первый боевой контролируемый `observe` (`UNITKA_WRITE_ENABLED=0`) успешно оценил
  целостность и посчитал план ремонта, но снимок в `wb_ops.UNITKA_INTEGRITY_ISSUES` не сохранил: блок записи снимка
  стоял ПОСЛЕ раннего выхода ветки SHADOW, куда уводит `writeMode = prod && UNITKA_WRITE_ENABLED`. Маркер прогона не
  записан, `V_UNITKA_INTEGRITY_STATUS` остался `NO_RUN_YET`.
- **Что изменено (только `cloud/src/loaders/unitka/index.ts`):** один флаг `writeMode` разделён на три независимые
  способности — `SHEET_BUSINESS_WRITE` (prod И `UNITKA_WRITE_ENABLED=1`), `OBSERVABILITY_WRITE` (prod И режим сверки
  ≠ `off`), `REPAIR_EXECUTION` (`SHEET_BUSINESS_WRITE` И режим `write`). Запись снимка вынесена в отдельный шаг
  `persistIssueSnapshot()` и вызывается из обеих ветвей; в ветви SHADOW — до QA-гейта листа, потому что снимок
  описывает данные, а не исход записи. Новое значение `issue_snapshot = SKIPPED_NOT_PRODUCTION` для среды `shadow`:
  подавление намеренное, а не через отказ IAM. Протокол снимка прежний: строки issue одного `run_id`, маркер последним.
- **Не менялось:** разрешение цены и fallback, окно и эпоха сверки, семантика отмен дня заказа, Q/S, COGS,
  правила ремонта и журнала ремонта, вью, расписания, схемы таблиц.
- Тесты: 787 (+9 — матрица способностей A–H: контролируемый observe пишет снимок при 0 записей в лист и 0 ремонтов;
  настоящая shadow не пишет ничего; `write_enabled=1` + observe сохраняет суточного писателя; режимы off неизменны;
  сбой issue и сбой маркера не дают завершённой оценки; прогон без DATA_ERROR оставляет маркер; повтор идемпотентен).
## 2026-09-20 — SCALE 1 развёрнут в production; снимок R2C → `captured_live` (метаданные, SQL не менялся)

Документ: `docs/SCALE1_FACT_SKU_DAILY_2026-09-20.md` §8. Источник развёртывания — слитый main `2260c73` (PR #147).

- **Создано в production (4 DDL, все `CREATE`, 10:37:51–10:38:01 UTC):** датасет `evetis_mart` (EU),
  `ozon_mart.V_OZON_COMMISSION_RECOVERY`, `ozon_mart.FCT_OZON_SKU_PNL_DAILY`, `evetis_mart.FACT_SKU_DAILY`.
  Существующие объекты не менялись: отпечатки 11 прежних объектов `ozon_mart`, 70 вью и 7 процедур `wb_mart`,
  34 вью `wb_raw` и `evetis_ref` до и после совпали.
- **Контрольные цифры на живых объектах:** V01–V11 — все `PASS` (72 строки, 0 `FAIL`); 11 783 строки = 11 783 ключа;
  сутки → месяц Ozon — 173 ячейки, штуки точно, деньги 0,00 ₽ после округления месячного вью; адаптеры WB (8 077 строк)
  и Ozon (3 706 строк) — 0 расхождений.
- **R2C на `2260c73`:** `PENDING` — 11 `MATCH` + 3 `PENDING_DEPLOYED_MATCH`. Этот PR переносит в манифесты поля снимка
  дословно из `proposed_capture` и переводит три объекта в `captured_live` / `bigquery_verified`. Канонические тела,
  схемы и описания не тронуты; тесты, закреплявшие состояние `pending_deploy`, приведены к `captured_live`.

## 2026-09-20 — SCALE 1: суточные факты Ozon и нейтральный `FACT_SKU_DAILY` (только Git; production не менялся)

Документ: `docs/SCALE1_FACT_SKU_DAILY_2026-09-20.md`. В production НЕ применено ничего: три новых объекта —
`pending_deploy` в `sql/current`, развёртывает владелец после ревью PR.

- **Зачем:** у Ozon не было суточного слоя фактов, а единственным межплощадочным суточным объектом был
  `CT_ACTUAL_DAILY` со своей логикой Ozon. Нужен один суточный контракт по `internal_sku` для аналитики,
  фактической юнит-экономики и скорости продаж.
- **Новые объекты (все — VIEW):** `ozon_mart.V_OZON_COMMISSION_RECOVERY` (29 postings восстановленной комиссии —
  единый именованный источник), `ozon_mart.FCT_OZON_SKU_PNL_DAILY` (сутки × `internal_sku`, 20 колонок),
  `evetis_mart.FACT_SKU_DAILY` (сутки × площадка × `internal_sku`, 26 колонок, контракт `FACT_SKU_DAILY_V1`).
  Новый датасет `evetis_mart` — нейтральный слой вне `wb_mart`.
- **Вторая реализация экономики не создана.** WB читается из `wb_mart.SKU_PERFORMANCE_V2_DAILY` как есть; суточный
  факт Ozon повторяет `FCT_OZON_SKU_PNL_MONTHLY` дословно (источники, соединения, `type_id`, атрибуция, COGS) —
  без `ROUND`. Существующие объекты не менялись: `wb_mart`, `evetis_ref`, RAW, месячные P&L Ozon.
- **Контрольные цифры (production, только чтение, 11 проверок из 11 PASS):** сутки → месяц Ozon — 173 ячейки
  (18 месяцев × 22 SKU), штуки точно, деньги 0,00 ₽, COGS ≤ 0,005 ₽ на ячейку (округление месячного вью; после
  него — 0 расхождений из 173); выручка Ozon 1 887 926,00 ₽, реклама 471 157,89 ₽, комиссия 704 533,74 ₽.
  Адаптер WB — 8 077 строк, 0 расхождений; адаптер Ozon — 3 706 строк, 0 расхождений; зерно — 11 783 строки =
  11 783 ключа. Трассы HAND / MOIST / ACNE за август 2026 сходятся на обеих площадках.
- **NULL ≠ 0:** `return_qty` Ozon, `acquiring_rub` и `other_marketplace_costs_rub` WB — NULL (метрика недоступна или
  не атрибутируется); COGS закрывается в NULL, если не разрешился. Базис даты различается по площадкам и назван в
  `fact_date_semantics`. Налог не моделируется; это вклад, не прибыль.
- **Валидатор:** одна строка политики — `evetis_mart` читает только `wb_mart`, `ozon_mart`, `evetis_ref`; RAW
  запрещён (C13). R2C не расширялся: до развёртывания покажет новые объекты как `MISSING_LIVE`.
- **Тесты:** `tools/tests/test_scale1_fact_sku_daily.py` (18, включая стража кардинальности соединения с
  `REF_SKU_CHANNEL_MAP`: ключ соединения суточного факта = ключ, уникальность которого доказывает гейт V05
  `fanout_risk_identifier_rows`), фикстуры R2B/R2C приведены к базе снятых объектов; всего 280 проходят.
  Проверки production — `sql/scale1/fact_sku_daily_validation.sql`; откат —
  `sql/rollback/scale1_fact_sku_daily_2026-09-20/R_DROP_NEW_VIEWS.sql` (три `DROP VIEW`, данных нет).

## 2026-09-20 — UNITKA FINANCIAL INTEGRITY · семантика наблюдаемости: NO_RUN_YET / OK / ERROR / STALE, снимок issue в режиме observe (только Git; вью в BigQuery НЕ заменена)

Документы: `docs/UNITKA_FIN_INTEGRITY_V1.md` §7–§8, runbook §5d. Таблицы и Terraform без изменений.

- **Причина:** опубликованная в Gate 2 вью `V_UNITKA_INTEGRITY_STATUS` на пустых таблицах показывает
  `financial_health = OK`, а снимок issue писался только в режиме `write` — весь период `observe` вью оставалась бы пустой.
- **Вью `V_UNITKA_INTEGRITY_STATUS` (структура колонок меняется):** `financial_health` теперь
  `NO_RUN_YET | STALE | ERROR | OK` (значение `DATA_ERROR` заменено на `ERROR`); без завершённой оценки счётчики `NULL`, а не 0;
  новые колонки `reconcile_mode`, `evaluation_age_minutes`, `stale_after_minutes`, `completed_evaluations`;
  `new_since_previous_run` / `resolved_since_previous_run` — `NULL`, пока нет прошлой завершённой оценки. Завершённая
  оценка = строка-маркер прогона prod; строки issue берутся по `run_id` маркера. Порог свежести 1320 минут выведен из
  расписания 10:00 / 12:30 МСК (1290 + 10 + 20) и закреплён тестом по Terraform.
- **Engine:** снимок issue сохраняется в режимах `observe` и `write` (раньше только `write`); маркер прогона пишется
  последним, отдельным оператором, и несёт `reconcile_mode` и число строк; `qa_json.reconcile.issue_snapshot`;
  события `unitka_issue_snapshot`, `unitka_issue_snapshot_skipped`. `observe` по-прежнему не пишет в лист ничего сверх
  режима `off` и не пишет журнал ремонта. Режимы `write` и `off`, разрешение цены, окно, эпоха, COGS, Q/S — без изменений.
- Текст INSERT и схемы таблиц не менялись: Terraform-дифф нулевой.

## 2026-09-20 — UNITKA FINANCIAL INTEGRITY V1: самовосстанавливающаяся сверка окна 35 дней (код, SQL, Terraform — только в Git; production не менялся)

Документы: `docs/UNITKA_FIN_INTEGRITY_V1.md`, `docs/UNITKA_COGS_ARCHITECTURE_2026-09.md`; runbook §5d.
В production НЕ применено ничего: вью, таблицы, IAM, env, расписания, оригинал книги — без изменений.

- **Причина:** заказ без цены лист считает убытком (17.09 / 930334396: −466,97 ₽ вместо +122,15 ₽); Engine не
  возвращается к закрытым дням после смены месяца; состояния данных схлопывались в одно.
- **Engine `unitka-engine/2.1.0`, новая переменная `UNITKA_RECONCILE_MODE` = `off | observe | write`** (по умолчанию
  `off` = прежнее поведение). Окно `[LCD−34, LCD]`, не раньше 01.09.2026; прошлые секции ищет Calendar V2; в прошлых
  месяцах правятся только факт-ячейки (смещения 2, 3, 4, 5, 6, 7, 11, 14, 20); одна запись на прогон; изоляция секций.
- **Цена с происхождением:** `ORDERS_API` — основной источник; `FUNNEL_FALLBACK` — сумма заказов той же строки воронки,
  только когда Orders API пуст и счётчики согласны; иначе цена пуста и строка `DATA_ERROR`. Расхождение счётчиков —
  статус (`LATE_DATA` до 14 дней, затем `WARNING` или `DATA_ERROR`), а не повод пересчитать цену.
- **Финальное ревью (решения владельца 20.09):** эпоха сверки `RECONCILIATION_EPOCH = 2026-09-01` — явный параметр
  (CTE `cfg`, колонка вью `reconciliation_epoch`; отказ `RECON_BEFORE_EPOCH`); расхождение счётчиков — по замерам:
  Orders API отстаёт ≤ 14 дней (p99 = 13,9 дня) → `LATE_DATA`, дальше `WARNING` только при доказанных деньгах, иначе
  `DATA_ERROR`; Orders API опережает воронку → `DATA_ERROR` сразу. Новая диагностическая колонка слоя
  `same_day_cancel_qty`: воронка не считает заказ, отменённый в день заказа, а лист отмену вычитает (4 SKU-дня
  сентября, занижение ≥ 672,92 ₽) — только обнаружение, Q/S/цена не меняются. Журнал ремонта: состояния
  `PLANNED_NOT_WRITTEN | WRITE_FAILED | APPLIED_UNVERIFIED | REPAIRED` («состоялся» = только `REPAIRED`).
  Вторая линия защиты fallback цены в `reconFacts()` (`BQ_SHAPE`). `PRICE_NOT_ON_SHEET` работает и до записи;
  сводка — `repair_available_sku_days`; вью статуса — `repair_available_not_written`,
  `repair_attempts_unconfirmed_7d`, `manual_input_pending`.
- **Guard — изменение поведения:** `COGS_SOURCE_MISMATCH` при активности теперь `ERROR` и делает SKU-дни фин.
  недействительными (было `WARNING`); новые коды `PRICE_ZERO_WITH_ORDERS`, `PRICE_FUNNEL_FALLBACK` (INFO),
  `PRICE_NOT_ON_SHEET`, `STOCK_SNAPSHOT_MISSING`; новая степень `NOT_AVAILABLE`; в сводке — `states`,
  `affected_sku_days`, `oldest_unresolved*`, `price_provenance`.
- **Новые объекты (только исходники):** `sql/unitka/reconcile_v1.sql` — вью `V_UNITKA_RECON_WINDOW`,
  `V_UNITKA_RECON_FACT`, `V_UNITKA_RECON_INTEGRITY`, `V_UNITKA_RECON_COGS_CANONICAL`, `V_UNITKA_INTEGRITY_STATUS`;
  откат `reconcile_v1_rollback.sql`. Существующие вью `V_UNITKA_*` не меняются. Колонки окна: `window_from`,
  `window_to`, `window_days`, `reconciliation_epoch`, `rolling_window_from`.
- **Новые таблицы `wb_ops` (Terraform, не применён):** `UNITKA_REPAIR_LEDGER` (журнал ремонта: repair_id, run_id,
  environment, engine_version, git_sha, detected_at, repaired_at, month_key, business_date, nm_id, field, cell_a1,
  old_value, new_value, source, source_as_of, reason, status) и `UNITKA_INTEGRITY_ISSUES` (снимок issue на прогон:
  run_id, environment, evaluated_at, phase, issue_key, business_date, nm_id, field, code, state, severity,
  financial_valid, source, source_value, diagnostic_value, message). IAM: `dataEditor` на эти две таблицы для
  `sa-loaders-prod`; shadow прав не получает.
- **COGS 252442517 не исправлялся.** Отчёт по архитектуре: строка 45 листа — общая таблица себестоимости, на 27 её
  ячеек ссылаются 13 896 формул; рекомендация — таблица интервалов канона на техническом листе и поиск по SKU и дате.
- **Сентябрьский бэкфилл подготовлен, не выполнен:** 4 цены (DS744, PS745, DS746, PS753), MTD листа
  −6 548,83 → −4 521,02 ₽.
- Расписаний, Apps Script, Ozon, Metabase — без изменений.

## 2026-09-19 — UNITKA CALENDAR V2 · production rollout patch: семейство формулы остатка MTD + исполняемый откат (код; тестовая копия; оригинал не менялся)

Документ: `docs/UNITKA_CALENDAR_V2.md` §10a, §10b; runbook §5a, §5c. Октябрь в production НЕ создан.

- **Причина:** план октября на production остановился `TEMPLATE_MISMATCH` в 24 ячейках остатка MTD (строка 767,
  смещение 7): production хранит родную форму `IFERROR(INDEX(…;MATCH(…)))`, копия книги — ту же формулу в обёртке
  `ARRAY_CONSTRAIN(ARRAYFORMULA(…); 1; 1)`, под которую был подогнан построитель.
- **Формулы создаваемого месяца (структура не меняется):** остаток MTD получает СЕМЕЙСТВО месяца-источника
  (`BlockFormulaParams.mtdStockFamily`; production — `native`, копия — `wrapped`); семантика и экономика те же.
  Проверка шаблона этой ячейки — узкий семантический контракт `recogniseMtdStock` (только два доказанных семейства,
  только диапазоны своего блока и месяца; 9 кодов отказа `MTD_STOCK_*`); остальные формулы сверяются как раньше.
  Эталон `unitka_sept_live_formulas.ts` исправлен на production-форму.
- **Откат:** новый загрузчик `unitka-month-rollback` и `monthrollback.ts` — манифест до записи, fail-closed отказы
  `ROLLBACK_*`, один `batchUpdate`, сверка структуры после. `SheetStructure.rowGroups` (только чтение).
- **Запись месяца:** обязательный `UNITKA_MONTH_PREP_MANIFEST_DIGEST` (отпечаток манифеста из плана);
  `DRY_RUN=1` запрещает структурные записи Calendar V2. Новые переменные: `UNITKA_MONTH_PREP_MANIFEST_DIGEST`,
  `UNITKA_MONTH_ROLLBACK_MANIFEST`, `UNITKA_MONTH_ROLLBACK_WRITE`. Расписаний, Terraform, IAM — без изменений.

## 2026-09-19 — UNITKA CALENDAR V2 · F1–F4: граница сводки, терминальный блок, контракт размеров, дописывание SKU (код; тестовая копия; оригинал не менялся)

Документ: `docs/UNITKA_CALENDAR_V2.md` §3, §8, §10–§12. Октябрь пересоздан ТОЛЬКО в тестовой копии.

- **Структура колонок при подготовке месяца (заменяет запись «24 колонки, 589..612»):** у последнего блока месяца нет
  колонки дня недели; вставка — ровно до его последней метрики: 909951444 = VQ..WM (589..611, 23 колонки), хвост =
  WN..WY, якоря = WY736..739. Геометрия — от хвоста книги (якорь − 11), `TAIL_GEOMETRY_UNKNOWN`.
- Группы колонок: первая колонка хвоста выводится из группы хвоста (иначе Sheets сливает её с группой последнего блока);
  вставка выводится из группы, которую Sheets растянул бы на неё. Откат возвращает обе.
- Граница сводка | SKU — одна грань (правая L); блок 1 левую грань не задаёт. Конец цепочки — правая грань последней
  метрики.
- **Размеры по контракту:** строки новой секции 40 / шапка по переносу (108) / 18 / MTD 33 / 18; вставленные колонки —
  ширина по смыслу; **существующие колонки «доходность (общая)» и «реклама внутренняя» блоков расширяются 84 → 104/100**
  (общая для всех месяцев ширина; 48 колонок; в плане `width_upgrades`, откат возвращает).
- Дописывание SKU в текущий месяц (`monthappend.ts`, гейт `UNITKA_MONTH_PREP_APPEND=1`, не активировано): только в конец,
  основание — остаток > 0 или заказы > 0; существующие блоки, факты и ручной ввод не адресуются; откат
  `planAppendRollback`. Формулы и экономика не менялись; СПП остаётся ручным.

## 2026-09-19 — UNITKA CALENDAR V2 · final visual polish: лёгкое тело дня, защита проекции остатка (код; тестовая копия; оригинал не менялся)

Документ: `docs/UNITKA_CALENDAR_V2.md` §4, §8, §10. Октябрь пересоздан ТОЛЬКО в тестовой копии.

- Границы: обычная ячейка дня — волосяная светлая сетка `#d9d9d9` вместо чёрной (в сентябре та же чёрная сетка лежит
  под заливкой, в новом месяце на белом читалась «клеткой»); сильные линии — только контур сводки, «дата | данные»,
  SKU | SKU. У общей грани один владелец (горизонталь — верх нижней строки; тип строки `dayFirst`); дни пишутся двумя
  полосами форматов, полоса не объединяет строки разного типа.
- **Формулы создаваемого месяца:** проекция остатка (смещение 7, дни 2..N) у КАЖДОГО блока получает защиту
  `=IF($<дата>>LAST_CLOSED_DATE;"";…)` — как у блока 1 живой книги; расчёт закрытого дня не изменён (0 остаётся 0),
  будущий день пуст. Прошлые месяцы и прочие формулы не менялись; нули MTD — отдельные формулы, без изменений.
- Контракт якорей: `unitka_anchor_contract.test.ts` (якорь только по `REVERSE_LEG_RATE`, `ANCHOR_UNRESOLVED`, скан
  исходников на константу колонки). Порядок выката: Engine 2.0 — ДО подготовки месяца в оригинале (§10).

## 2026-09-19 — UNITKA CALENDAR V2 · visual hardening 2: сплошная цепочка блоков, контракт границ (код; тестовая копия; оригинал не менялся)

Документ: `docs/UNITKA_CALENDAR_V2.md` §3, §4, §8, §9. Октябрь пересоздан ТОЛЬКО в тестовой копии.

- **Структура колонок при подготовке месяца (заменяет запись Phase 2C «новые колонки 601..636»):** новый блок
  вставляется сразу за последним (`insertDimension` 24 колонки на индексе 588): 909951444 = VQ..WN (589..612);
  хвост книги (расчёты VQ..VZ, подписи WA, якоря WB736..739) сдвигается на WO..WZ, якоря = WZ736..739.
  Зарезервированного слота 24 больше нет; дыра в цепочке — `CHAIN_GAP`.
- Колонка якорей — по именованному диапазону `REVERSE_LEG_RATE` (`SheetMeta.anchorCol`, `ANCHOR_UNRESOLVED`);
  константа колонки из `BOOK_ANCHORS` удалена.
- Правила УФ прошлых месяцев, кончающиеся на колонке перед вставкой, переиздаются в исходных диапазонах
  (`cfInsertTrims`/`shiftColumnRefs`): иначе Sheets растягивает их на новый блок и красит сентябрь полосой;
  `CF_TRIM_UNSAFE`.
- Сводка A..L — один контур (заголовок A:L, L как A, выходные/будущее включают L); границы — контракт
  `borderSpec` вместо копии строки-шаблона; группа колонок 16..22 у нового блока.
- Формулы и экономика не менялись. Нули будущих дней классифицированы (проекция остатка без защиты по LCD в
  блоках 2..N, MTD по пустому диапазону) — наследие шаблона, без изменений.

## 2026-09-19 — UNITKA CALENDAR V2 · визуальный контракт месяца (код; тестовая копия; оригинал не менялся)

Документ: `docs/UNITKA_CALENDAR_V2.md` §8. Октябрь создан ТОЛЬКО в тестовой копии.

- `visual.ts`: семантика колонок (дата / день недели / ручной ввод / факт / ставка / расчёт), нейтральный вид
  пустого будущего дня (без заливки у факта, ставок и расчёта; ручной ввод — жёлтая зона ввода), заливка
  закрытого дня со значением — правилом УФ; выходные (сб/вс по дате строки) — заливка на дате и дне недели
  сводки и каждого блока. Правила УФ месяца строятся из контракта, а не копируются (в сентябре формулы
  `WEEKDAY(US737;2)` привязаны к первому диапазону правила и для остальных блоков красят каждый день);
  формулы УФ не зависят от якоря (абсолютные колонки + `INDEX(…;1;COLUMN())`).
- Все строки дней нового месяца — из первого дня прошлого месяца (эталон E3): контракт формата закрытого дня
  выполняется без перекраски.
- Колонки листа не менялись сверх записи 2026-09-19 (Phase 2C).

## 2026-09-19 — UNITKA CALENDAR V2 · Phase 2C: репетиция на копии книги и исправления (код; оригинал не менялся)

Документ: `docs/UNITKA_CALENDAR_V2.md` §8. Октябрь создан ТОЛЬКО в тестовой копии; в оригинальной книге, BigQuery,
Cloud Run, Terraform изменений нет.

- Формулы в локали книги (ru_RU: «;» и десятичная «,») — чтение и запись; остаток MTD как формула массива.
- Форматы новой секции — явный `userEnteredFormat` (copyPaste PASTE_FORMAT копировал и УФ); сброс форматов,
  унаследованных новыми колонками; ширина WC..WN; ширины/скрытие блока 25 и высоты строк — по шаблону.
- УФ новой секции — перенос правил прошлого месяца (правило на все блоки → диапазоны блока 25; правило
  последнего блока → клон), наследие шапки не переносится; откат `planMonthRollback`.
- **Структура колонок листа при подготовке месяца:** новые колонки 601..636 (хвост резерва WC..WN — 100 px,
  блок 25 WO..XL — как блок 24); в старых строках новых колонок форматов нет.

## 2026-09-18 — UNITKA CALENDAR V2 · динамический месяц и подготовка месяца (код; НЕ применено)

Документ: `docs/UNITKA_CALENDAR_V2.md`. В Google Sheets, BigQuery, Cloud Run, Scheduler ничего не применялось;
октябрь не создан.

- Engine `unitka-engine/2.0.0`: сентябрьские константы `GRID` удалены из кода. Секция месяца находится по заголовку
  «<Месяц> <год>» в колонке A для месяца LAST_CLOSED_DATE; 28/29/30/31 день — вычислением; отказы до записи:
  `MONTH_SECTION_MISSING` / `_AMBIGUOUS` / `_INVALID` (вместо `MONTH_ROLLOVER_REQUIRED`). Экономика формул,
  QA и Guard не менялись.
- **Структура колонок листа (планируемая, при подготовке месяца):** блоки SKU — слоты по 24 колонки от M;
  слот 24 (VQ..WN) зарезервирован (унаследованные расчёты и якоря WB736..WB739); блок 25 — WO..XL (613..636).
  Для октября 2026 лист вырастет до 803 строк и 636 колонок; существующие строки и колонки не сдвигаются.
- Якоря книги WB736..WB739 — фиксированные ячейки; определяются по виду ячейки, не по колонке 600.
- Новый загрузчик `unitka-month-prep` (не активирован): по умолчанию только план; запись — prod +
  `UNITKA_MONTH_PREP_WRITE=1` + `UNITKA_MONTH_PREP_TARGET`. Идемпотентен (`NO_CHANGE`), СПП/блогеры не пишет,
  COGS нового блока — только из канона `V_UNITKA_COGS_CANONICAL` с происхождением (для 909951444 — 426.735),
  существующие COGS (в т.ч. 240 у 252442517) не исправляются.
- Предупреждение `NEXT_MONTH_SECTION_MISSING` за ≤ 5 дней до конца месяца (`UNITKA_MONTH_PREP_WINDOW_DAYS`).
- Тесты: календарь (в т.ч. 2100/2000), геометрия 28–31, слоты 1/24/25/26/40, поиск секции, эталон живых формул
  сентября, золотой октябрь, COGS канона, идемпотентность, цепочка месяцев до марта 2028.

## 2026-09-18 — UNITKA INTEGRITY GUARD V1 · shadow-ready foundation (код; НЕ применено)

Документ: `docs/UNITKA_INTEGRITY_GUARD_V1.md`. В BigQuery, Sheets, Cloud Run, Scheduler, IAM ничего не применялось.

- Engine `unitka-engine/1.2.0`: модуль `cloud/src/loaders/unitka/integrity.ts` — правила PRICE_MISSING_WITH_ORDERS,
  PRICE_MISSING_NO_ORDERS, COGS_ZERO_OR_MISSING, COGS_SOURCE_MISMATCH, COGS_SNAPSHOT_STALE (> 26 ч),
  COGS_SNAPSHOT_UNAVAILABLE, SKU_WITHOUT_BLOCK, SPP_MISSING, STORAGE_MISSING (время МСК, срок 12:15),
  ORDERS_SOURCE_DIVERGENCE; `integrity_status` отдельно от `qa_status` (DATA_ERROR ≠ падение Job'а).
  Режим `UNITKA_INTEGRITY_MODE` off/observe/enforce, по умолчанию off — поведение прежнее. Бюджет Guard
  `UNITKA_INTEGRITY_BUDGET_MS` (90 с) — серверный `jobTimeoutMs` BigQuery. Колонки и формулы листа не меняются;
  WB738/WB739 только зарезервированы. `qa_json.integrity` в `UNITKA_ENGINE_RUNS` без изменения схемы.
- Канонический COGS — физическая копия `wb_mart.UNITKA_COGS_EFFECTIVE` (+ журнал, замок, процедура
  `sp_publish_unitka_cogs`; `sql/unitka/cogs_publication_v1.sql`): runtime-учётки Unitka не получают доступ к
  `evetis_ref`. Вью `V_UNITKA_INTEGRITY` и `V_UNITKA_COGS_CANONICAL` (`sql/unitka/integrity_v1.sql`) читают только
  wb_raw/wb_mart.
- Terraform (объявлено, не применено): `unitka_cogs_publication.tf` — `sa-unitka-cogs-pub`, jobUser, dataViewer на
  evetis_ref, routine IAM на одну процедуру, потабличный dataEditor на 3 таблицы, Scheduler `:50 07–23 МСК`;
  actAs в `iam.tf`; `UNITKA_INTEGRITY_MODE = "off"` у обоих Job'ов (значение при создании).
- `deploy-shadow.yml`: `unitka-engine-shadow` получает `UNITKA_INTEGRITY_MODE=observe`; prod не активируется.
- Отложено: журнал issue `UNITKA_QA_ISSUES`, алерты, УФ, production-включение Guard.
- Тесты: сентябрьские контрольные случаи, свежесть копии COGS, бюджет, статическая граница evetis_ref,
  qa PASS + DATA_ERROR = exit 0. Зафиксировано: `DRY_RUN=1` для `unitka` не защищает от записи в лист.
## 2026-09-18 — SKU PERFORMANCE V2 PHASE C1: Portfolio dashboard

Документ: `docs/SKU_PERFORMANCE_V2_PHASE_C1_PORTFOLIO_2026-09-18.md`. Dashboard 3, Executive V2 и backend Phase B не менялись.

- Metabase: новый dashboard 11 «EVETIS · WB SKU Portfolio V2» (коллекция 7), карточки 218–229: строка статуса данных,
  8 KPI со сравнением к предыдущему периоду внутри карточки (Δ % / п.п. / ₽, «н/с»), «Требуют внимания» (5 правил,
  пороги 3–5 — эмпирические V1: p5/p95 по 14-дневным окнам SKU; порядок: убыток → реклама без выкупов → аномалии
  спроса, выкупа и ДРР по величине → nmId), таблица «Товары» из 14 колонок (цена и Δ цены рядом с заказами и Δ заказов,
  «Реклама, ₽» перед ДРР, вклад, маржа, ₽/выкуп, статус надёжности), «Заказы и средняя цена по дням». Период по умолчанию — 30 дней, кончающиеся позавчера.
- Контракт малой выборки: фактическое изменение показывается всегда, если окна сопоставимы; при базе < 10
  (порог Phase B не менялся) рядом нейтральная пометка «мало данных» (KPI) / «малая выборка» (таблица); правила
  «Требуют внимания», требующие надёжной выборки, на ней не срабатывают; несопоставимые окна — по-прежнему «н/с».
  KPI без базы показывает «—» вместо пустой плитки.
- Сборка `tools/metabase_sku_v2_portfolio_build.py`; регрессия `tools/sku_performance_v2/portfolio_regression.py`
  (3 757 / 0, включая LS-1…LS-4) и `portfolio_metabase_check.py` (72 / 72).
- Производительность: 18 → 12 запросов, последняя плитка 16,0 → 6,5–8,8 с, 0,109 → 0,008 ГБ, 1 322 → ~18 slot-с на открытие.
- Снимок Metabase: dashboard 11 и карточки 218–229 добавлены в `metabase/manifest.json`.

## 2026-09-18 — SKU PERFORMANCE V2 PHASE B: backend и metric contract

Документ: `docs/SKU_PERFORMANCE_V2_PHASE_B_BACKEND_2026-09-18.md` (аудит — `…_PHASE_A_AUDIT_2026-09-18.md`).
Dashboard 3, Metabase и Executive V2 не менялись.

- BigQuery `wb_mart`: `SKU_PERFORMANCE_V2_DAILY` (day × nm_id, только суммы, 8 027 строк), журнал, замок,
  `SKU_PERFORMANCE_V2_CONFIG` (`min_reliable_units = 10`), `sp_build_sku_performance_v2_daily` (TEMP → ASSERT S1–S6 →
  транзакция), `V_DASH_SKU_PERFORMANCE_V2_DAILY`, `TVF_SKU_PERFORMANCE_V2_PERIOD` (период + предыдущее окно, Δ% / п.п.,
  надёжность, статус), `V_SKU_PERFORMANCE_V2_EXEC_BRIDGE_DAILY` (мост к Executive, остаток 0 по каждым суткам).
- Контракт: цена продавца (заказы / выкупы), цена покупателя, начисление — ratio-of-sums; цепочка цены с 13.07 (раньше
  NULL); хранение SKU с 01.09 (без распределения); реклама — атрибуция; себестоимость по дате выкупа, как Executive;
  «Вклад SKU до / после себестоимости»; возвраты финотчёта вычитаются (в мосте — строка KI-2, 254,88 ₽).
- Terraform `infra/terraform/sku_performance_v2_layer.tf` + actAs в `iam.tf`: `sa-sku-v2-layer`, Scheduler
  `sku-performance-v2-layer-build` `20 7-23 * * *` МСК. Целевой plan 10/0/0 просмотрен и применён.
- Валидация 39/39; регрессия против независимого пересчёта 735/735 (7 окон); Executive V2 97/97.
- Поправка Phase A: Executive считает себестоимость по дате выкупа, а не финотчёта.

## 2026-09-17 — EXECUTIVE V2 PHASE C3: closeout, Executive V2 FROZEN

Документ: `docs/EXECUTIVE_V2_CLOSEOUT_2026-09-17.md`. Metric contracts, бизнес-логика SQL, раскладка Executive и
материализованный слой не менялись; BigQuery и Metabase — без изменений.

- Валидация: устаревшие C-7, C-12, C-14…C-17 (`pr_dash_finance_corrected_validation.sql`), D-12
  (`pr_dash_executive_economics_validation.sql`), G-11, G-13 (`pr_dash_settlement_validation.sql`) приведены к
  FIN CONTRACT V2 / C2: формула v1 → V2 с точным равенством, снимки количества объектов → инварианты слоёв и
  закрытые списки потребителей, G-11 — по токенам имени вместо подстроки. Мутационные тесты ловят нарушения.
  Итог 97/97 ASSERT в 6 файлах.
- Metabase: репозиторий = live (состав 109/3/4, dashboard 2 целиком); отличия только в `last_used_at` /
  `query_average_duration`, не коммитятся.
- KI-2026-09-16-1/2/3 — OPEN KNOWN ISSUES; backlog BL-EXEC-V2-01 `skip-if-sources-unchanged` (не реализовано).

## 2026-09-17 — EXECUTIVE V2 PHASE C2: материализованный дневной слой

Документ: `docs/EXECUTIVE_V2_PHASE_C2_MATERIALIZED_LAYER_2026-09-17.md`. Только производительность: ни одна
формула, знак, правило покрытия или финальности не менялись.

- BigQuery `wb_mart`: таблица `EXECUTIVE_V2_DAILY` (73 колонки, грейн `day`), `EXECUTIVE_V2_BUILD_LOG`,
  `_EXECUTIVE_V2_BUILD_LOCK`, процедура `sp_build_executive_v2_daily` (TEMP → ASSERT A1–A6 → транзакция),
  view `V_DASH_EXECUTIVE_V2_DAILY` (84 колонки: календарь и статусы момента чтения пересчитываются в view;
  новые поля свежести `source_data_through`, `layer_built_at`, `last_build_status`, `layer_build_alert`).
  SQL `sql/dash/executive_v2_daily_v1.sql`, валидация 16/16, откат `sql/rollback/executive_v2_daily_2026-09-17/`.
- Terraform `infra/terraform/executive_v2_layer.tf` + actAs в `iam.tf`: `sa-exec-v2-layer`, Cloud Scheduler
  `executive-v2-layer-build` `10 7-23 * * *` МСК. Целевой plan 10/0/0 просмотрен и применён.
- Metabase: 31 копия «… · слой C2» (187–217), dashboard 2 переключён (`tools/metabase_exec_v2_c2_switch.py`),
  снимок Phase B `metabase/rollback/exec_v2_phase_c2_before/`; откат проверен до переключения.
- Эквивалентность: SQL 30 карточек × 6 периодов — 180/180 идентичны до знака; вывод Metabase 180/186 (различие
  только «Витрина собрана»). Загрузка 1440 px: 66,9 → 14,8 с, 7,55 ГБ → 2 МБ, 47 448 → 163 slot-с.
  Сборка слоя ~77 с / 1,8 ГБ / 13,1 тыс. slot-с × 17 в сутки.

## 2026-09-16 — EXECUTIVE V2 PHASE C: финализация (metadata) + аудит производительности

Документ: `docs/EXECUTIVE_V2_PHASE_C_PERFORMANCE_2026-09-16.md`. BigQuery не менялся; рефакторинг — только предложение.

- Metabase dashboard 2: карточка 186 «Статус результата» (🟢/🟡/🔴) в блоке «Финансовый результат»; короткие
  описания ключевых KPI (44, 49, 53, 76, плитки 164, карточки 160, 178). Регрессия 30 карточек × 5 окон — идентично.
- Аудит: одно открытие = 36 запросов, 7,43 ГБ, ~33 300 slot-с, ~67 с в браузере; `V_DASH_KPI_DAILY` пересчитывается 32 раза.
- Предложение: таблица `wb_mart.EXECUTIVE_V2_DAILY` + `sp_build_executive_v2_daily` + `V_DASH_EXECUTIVE_V2_DAILY`;
  прототип `sql/dash/proposals/executive_v2_daily_PROPOSAL.sql`, доказательство на temp table: 93/93 пар
  идентичны, медиана карточки 5,70 → 0,96 с, slot-время 120 509 → 80 с. Скрипты `tools/exec_v2_phase_c/`.

## 2026-09-16 — EXECUTIVE V2 PHASE B: Metabase dashboard 2

Документ: `docs/EXECUTIVE_V2_PHASE_B_IMPLEMENTATION_2026-09-16.md`. BigQuery не менялся.

- Dashboard 2 «EVETIS · WB Executive» переложен: ширина `full`, 7 рядов (статус → продажи → от цены продавца
  до начисления WB → операционные расходы → финансовый результат → расчёты с WB → динамика), 44 dashcards.
- Созданы 20 карточек «Executive V2 · …» (157–162, 164, 167–169, 173–178, 182–185) в коллекции 6; 9
  промежуточных V2-карточек архивированы. Старые карточки не изменены и не удалены — только сняты с раскладки.
- Сборка `tools/metabase_exec_v2_build.py`, откат `tools/metabase_exec_v2_rollback.py`, снимок «до»
  `metabase/rollback/exec_v2_phase_b_before/`. Снимок Metabase и `manifest.json` обновлены (77 карточек).
- Приёмка 31.08–13.09: все контрольные значения сходятся; прибыль −5 484 ₽, выплата 37 466 ₽, статус
  ПРЕДВАРИТЕЛЬНЫЕ (12/2/0); визуально 1440 и 1920 px.

## 2026-09-16 — EXECUTIVE V2 BACKEND: GAP-01…05 и статус данных

Документ: `docs/EXECUTIVE_V2_BACKEND_2026-09-16.md`. FIN CONTRACT V2 не изменён; Metabase не менялся.

**Production (BigQuery), миграция `sql/dash/executive_v2_backend_2026-09-16.sql`:**
- NEW `wb_mart.V_WB_FINANCE_PRICE_COMPONENTS` — цепочка цены строки финотчёта (СПП, vw, vwNds,
  acquiringFee, ppvzReward). LEGACY до 13.07.2026 — NULL (полей в источнике нет).
- NEW `wb_mart.V_DASH_EXECUTIVE_BREAKDOWN_DAILY` — `spp_rub`, разложение `marketplace_fee_rub`
  (`wb_remuneration_rub`, `wb_remuneration_vat_rub`, `acquiring_rub`, `pvz_reward_rub`, `fee_spp_rub`),
  плечи логистики `logistics_*_rub` (сумма = `logistics_rub`).
- NEW `wb_mart.V_DASH_BUYOUT_COHORT_DAILY` — когортный процент выкупа (srid-связь заказ → исход).
- ADD `wb_mart.V_DASH_SETTLEMENT_DAILY` — **новые колонки** `post_sale_*_rub` (разложение удержаний
  после реализации) и `settlement_*` (цепочка цены → к перечислению за товар).
- ADD `wb_mart.V_DASH_EXECUTIVE_ECONOMICS_DAILY` — **новые колонки** `exec_*_day`,
  `executive_incomplete_day` / `executive_provisional_day` / `executive_final_day`, `executive_data_status`.

Существующие колонки не удалены, не переименованы и не пересчитаны: 742 дня × 20 контрольных
колонок до/после — 0 расхождений. Валидация `sql/dash/executive_v2_backend_validation.sql` 16/16,
`fin_contract_v2_validation.sql` 19/19. Откат: `sql/rollback/executive_v2_backend_2026-09-16/`.

**Не исправлено:** KI-2 — строка «Возврат» 21.07.2026 с положительным `forPay` суммируется как
поступление; KI-3 — логистика SKU вне universe (14 960 ₽, в результате 1 сутки, 1 360 ₽).

## 2026-09-16 — FIN CONTRACT V2: управленческий финансовый контракт Executive

Решения владельца по forensic reconciliation WDS × SellMonitor (31.08–13.09.2026).
Документ: `docs/FIN_CONTRACT_V2_2026-09-16.md`.

**Production (BigQuery), миграция `sql/dash/fin_contract_v2_2026-09-16.sql`:**
- `wb_mart.REF_COST_MAP` — 3 строки возмещений (перевозка/перемещение, ПВЗ)
  `CREDIT` → `MEMO`: техническое перераспределение вознаграждения WB, P&L-эффект 0.
- `wb_mart.V_WB_FINANCE_AMOUNTS_LONG_MAPPED` — ветка `MEMO → 0`.
- `wb_mart.V_DASH_FINANCE_CORRECTED_DAILY` — реклама результата периода = биллинг WB
  по дате услуги. **Новые колонки:** `ads_billing_covered`, `ads_billing_is_final`,
  `ads_billing_provisional_day`, `ad_spend_financial_rub`, `ad_billing_campaigns`,
  `ad_attribution_minus_billing_rub`, `tariff_option_minimum_payment_rub`.
  `period_result_eligible` дополнен гейтом `ads_billing_covered`.
  `economics_basis`: `PRE_COGS_AD_BILLING_CORRECTED_EXCL_EXCEPTIONAL` →
  `PRE_COGS_AD_BILLING_SERVICE_DATE_EXCL_EXCEPTIONAL`. Существующие колонки не удалены
  и не переименованы.

**Metabase:** карточки 46 «Реклама», 47 «ДРР», 51 «От выручки к результату»,
83 «Прочие расходы WB» — источник рекламы атрибуция → биллинг; описания 46, 47, 51, 79,
83, 85 приведены к контракту. Названия, визуализация, фильтры и раскладка не менялись.

**Контрольные суммы 31.08–13.09.2026:** результат после себестоимости −5 527,99 → −5 483,68;
до себестоимости 37 489,53 → 37 533,84; реклама 20 862,25 → 20 750,00; себестоимость 43 017,52
и выплата 37 465,76 — без изменений. Вся история: выплата 11 009 085,98 и себестоимость
971 922,01 без изменений, 0 суток выпало из результата.

**Репозиторий:** back-port MEMO в seed `sql/mart/pr_mart2a_finance_longform.sql`;
раздел 3/3 `sql/mart/pr_deductions_direct_labels_v1.sql` помечен SUPERSEDED;
валидация `sql/dash/fin_contract_v2_validation.sql` (19 ASSERT, PASS); откат
`tools/fin_contract_v2_rollback.sh` + `sql/rollback/fin_contract_v2_2026-09-16/`.

**Не исправлено (KI-2026-09-16-1):** строка продажи 09.07.2026 с `sku_match_status = not_found`
завышает результат суток на 638,72 ₽; изолирована в валидации по одному ключу.

## 2026-09-15 — STEP 5A: production hardening контура ADS → MART → UNITKA

Ветка `hardening/step5a-production` (база `e2bf058`). Реакция на инцидент 15.09:
`runWbAdsDaily` упёрлась в 6-минутный лимит Apps Script, `finally` не выполнился,
`INGEST_RUNS` остался `STARTED`, freshness-гейт не открылся, витрина и Юнитка встали.

- `apps-script/WbAdsRawLoader.gs` — deadline guard `wbAdsCanStartOp_`/`wbAdsRunHasRoom_`;
  резервы выведены из фактического retry-контракта `wbFetchWithRetry_`, а не из прототипа.
- `apps-script/IngestRunLog.gs` — `ingestReapStaleRuns_` (только `source='apps_script'`,
  порог ≥ 15 мин, activation floor, guarded DML, никогда не ставит `COMPLETE`) и
  `ingestLatestAttempt_`.
- `apps-script/WbAdsDaily.gs` — `runWbAdsDailyCore_(triggerType)`, preflight-reaper,
  catch-up (`wbAdsCatchUpDecision_`, `runWbAdsDailyCatchUp`), provenance SCHEDULED/MANUAL/CATCHUP.
- `apps-script/WbAdsRawLoader.gs`, `WbAdsDaily.gs` — тексты приведены к фактической Фазе B
  (D−14 … D−1); константа `WB_ADS_COSTS_OPERATIONAL_DAYS_ = 14` не менялась.
- `apps-script/WbAdsQueryBids.gs`, `WbAdsQueryStats.gs` — хвост Ads-2/Ads-3 ограничен стеной прогона.
- `sql/ops/step5a_detectors.sql` — 5 read-only детекторов (dryRun PASS).
- `tools/step5a_appsscript_tests/` — offline node-`vm` харнесс: 15/15 PASS на репозитории,
  1/15 на production-выгрузке.
- `docs/production_hardening/` — реализация, evidence и дизайны отложенных решений.

Production не затронут: Apps Script не обновлён, Script Properties не заданы, триггеры
не созданы, BigQuery DML не выполнялся.

## История изменений

### 2026-09-11 — UNITKA 2.0 Stage 8: сентябрь на всех 24 WB SKU + сводка магазина

`SEPTEMBER ALL-SKU MASTER READY = YES`. Документ: `docs/UNITKA_2_0_STAGE8_ALL_SKU_MASTER.md`.

**Ставки считаются, а не хардкодятся.** `s8fin_()` берёт окно D-30..D-1 от зеркала `LAST_CLOSED_DATE`
и считает по `wb_raw.V_WB_FINANCE_CANONICAL`: логистика = (Логистика + Доставка) / выкупы, комиссия =
тариф WB + эквайринг. При `n < 10` выкупов — общемагазинные ставки. В книге 16 разных значений
логистики и 16 разных комиссий. Таблица `S8_PARAM` первого прохода выведена из расчёта.

**Все 24 метрики в 24 блоках.** Формулы выведены из эталона крема токенизацией, себестоимость —
по каждому nm_id из `evetis_ref`. MTD переходов и корзин отсутствовал во всех блоках (пусто в самом
эталоне) — добавлено 48 формул. `MTD METRICS MISSING = 0`, `FORMULA ERRORS = 0`.

**Будущие дни.** Убрана оценка хранения «остаток × 0,13» — 483 ячейки с `0 ₽` на будущие дни.
`FUTURE-DAY LEAKAGE = 0`. Реальные GAP источника оставлены пустыми: переходы 72, корзины 72,
остатки 24, цена 159 ячеек. Планировочная прокрутка остатка сохранена как модель владельца.

**Визуал — 18 правил вместо 432.** Одно правило УФ на условие с 24–25 диапазонами внутри:
относительные ссылки Sheets разрешает от угла каждого диапазона. Проверено фактическим фоном
оборачиваемости в 58 ячейках всех блоков. Правил на листе 4 307 — столько же, сколько было.
Строки 735/736 не менялись: индивидуальность товара сохранена.

**Сводка A:K.** «7 SKU» → «24 SKU»; ДРР по дням больше не пропускает блок 2 (`MOD(COLUMN;24)`);
ДРР MTD — отношение сумм вместо `AVERAGEIF` по дневным процентам; будущие дни пустые.
Сверка сводки с суммой 24 блоков: max |Δ| = 0 по всем метрикам. Сверка с BigQuery: 1 944 ячейки,
`MISMATCH = 0`.

**Открыто:** `909951444` активен в мастере, но без сентябрьского блока (ISSUE, 25-й блок не создавался);
себестоимость крема `$R$45` = 240 ₽ против 231,38 ₽ в `evetis_ref`; `I767` вычитает отмены поверх
блоковой экономики. Август, Ozon и Unitka Engine не затрагивались.

### 2026-09-10 — Owner Control Tower Phase 1.2: упрощение UX для владельца

Без новой бизнес-логики и без Phase 2: только подписи, иерархия, тексты действий и раскладка.
Документ: `docs/control_tower/CT_PHASE12_IMPLEMENTATION_2026-09-10.md`.

**Подписи.** «Карточки» → «Проданные позиции, шт.» (1 проданный соло-SKU = 1, 1 проданный набор = 1), «флаконы» в KPI →
«Физические единицы, шт.», единые «План продаж / Факт продаж / Выполнение плана / Прогноз месяца / Надёжность прогноза / Вклад
(не прибыль) / Операционный результат», статусы СРОЧНО / ВНИМАНИЕ / ПО ПЛАНУ / РОСТ вместо RED/YELLOW/GREEN/BLUE, Ozon вместо OZON.
Технические коды из seed-текстов действий заменены словами (оригинал — в `reason_text` на Деталях).

**Действия.** `V_CT_ACTION_QUEUE`: тексты не обрезаются «…» (перенос строк), «Зачем» одной фразой (`why_owner`, перечень SKU — в
`sku_breakdown` для Деталей), финансовый эффект всегда с типом (`effect_line`: «Потенциальная выручка: +500 тыс ₽», «Риск списания:
−1.8 млн ₽», «Перерасход рекламы: −94 тыс ₽», «Потенциальный cash effect: +451 тыс ₽», «Стоимость решения: −87 тыс ₽»).

**Owner Home.** KPI (6, два ряда, контекст vs план дня и vs тот же день недели неделю назад; остаток — vs план на сегодня и начало сезона)
→ A План месяца → B Требует решения владельца (топ-5) → C Исполнить сегодня (топ-7) → D Главные риски (топ-5) → E Крем для рук →
F Запас и деньги; отгрузки/наборы/свежесть — на Деталях. `V_CT_OWNER_HOME`: + `*_dby`, `*_lw`.

**Sales Plan.** Фильтры «Период» (Сегодня | 7 дней | Текущий месяц | Сезон) и «Канал» (Все | WB | Ozon) фиксированными списками;
порядок: продажи за период → текущий месяц по неделям → топ-12 SKU (таблица) → каналы → сезон → SKU × канал (9 колонок).

**Сводка дня.** Шесть коротких секций (Вчера · План месяца · Главные отклонения · Сегодня сделать · Решения владельца · Данные), ≤ 7 действий.

**QA и тесты.** Встроенный браузер 1 440×900: 0 горизонтальных overflow, 0 внутренних прокруток, 0 ellipsis, 0 «…» на дашбордах 5/6/9.
`ct_phase12_validation.sql` T33–T40 — 8/8; регрессия Phase 1 22/22, Phase 1.1 10/10. Откат: `tools/ct_phase12_rollback.sh` +
`tools/metabase_ct_phase12_rollback.js`.

### 2026-09-10 — Owner Control Tower Phase 1.1: автообновление, рабочий процесс владельца, уверенность прогноза, визуальный UX

Phase 1 превращена в систему, которая обновляется сама, читается владельцем без горизонтальной
прокрутки и даёт закрывать действия одним кликом. Metabase сохранён; отдельный фронтенд не строился.
Документ: `docs/control_tower/CT_PHASE11_IMPLEMENTATION_2026-09-10.md`.

**Сверка чек-листа Phase 1.** «Незавершённые стадии 8–11» (Metabase, тесты, откат, коммит) фактически
завершены: 13 таблиц, 18 витрин, 3 процедуры, 22/22 ASSERT, дашборды 5/6, откат, коммит `075f45a`
(не запушен — публикует владелец). Реальные пробелы — автозапуск, смена статусов без консоли,
уверенность прогноза и 6 из 7 таблиц Owner Home с горизонтальным overflow — закрыты этой фазой.

**Автообновление — прецедент проекта.** `infra/terraform/ct_refresh.tf`: Cloud Scheduler `ct-refresh-prod`
→ BigQuery jobs API → `CALL evetis_ref.sp_ct_refresh_daily()` под `sa-ct-refresh` (jobUser; dataViewer на
четыре датасета; dataEditor потаблично на шесть CT-таблиц) — ровно так с 06.09 работает `wb-ops-health-prod`.
Расписание `40 7,9,12,16,19` МСК выбрано по `LOADER_RUNS`/`MART_RUNS`/`INGEST_RUNS` за 03–10.09: после
витрины (завершается 07:04–07:06) и загрузок Ozon, мимо окон загрузчиков. Процедура получила guard по
отпечатку источников (повтор → `SKIP` за 5 с), `freshness_gate` (WARN, если витрина за D-1 не COMPLETE),
DML-only запись и полный журнал `OK/SKIP/WARN/ERROR`. `V_CT_REFRESH_STATUS` даёт OK/STALE/ERROR и строку
«CONTROL TOWER UPDATED AT …» на Owner Home. 🔴 **`terraform apply` — штатно через workflow `infra`
(шаг владельца), ожидается 14 to add, 0 to change, 0 to destroy.**

**Уверенность прогноза.** LOW/MEDIUM/HIGH по закрытым плановым дням (0–2 / 3–9 / ≥ 10) с понижением за
неполные данные, риск наличия ≥ 10 % плана и расхождение с сезонной кривой > 50 %; причина словами.
Сегодня: «341 из 789 (43 %) · LOW — только 1 закрытый плановый день из 22; …». Тест T27.

**Рабочий процесс действий.** Metabase не пишет в BigQuery (Actions ≠ BigQuery), поэтому один клик
реализован через `apps-script/CtOwnerActions.gs` (web-app, Execute as me / Only myself) → тот же
`sp_ct_action_update`. Ссылки ✅/▶ строятся витриной из `CT_CONFIG.action_webapp_url`. Сквозной тест на
CT-0022: DONE убирает из активной очереди (29 → 28), правила не воскрешают, аудит в
`CT_ACTION_STATUS_LOG`. Деплой web-app — одноразовый шаг владельца (домен script.google.com закрыт
для сессии).

**Визуальный UX.** Owner Home: ширина `full`, строка обновления + полоса свежести, 6 KPI-плиток Trend с
сравнением к плану дня, «Что делать сегодня» разделено на «Требует решения владельца» и «Исполнение»
с полным переносом текста и колонками P · что · кол-во · кому · срок · почему · эффект · ✅ · ▶,
«План и факт» = график + сводка с прогнозом и уверенностью, крем для рук — gauge + плитки, запас —
плитки + progress к цели сезона + риски, свежесть компактная. Sales Plan: траектория + итоги сезона,
месяц по неделям, каналы, Top-12 SKU без «Other», таблица контроля Top-20 SKU × канал. Новые
дашборды «ДЕТАЛИ» (id 8, drill-down с историей) и «DAILY BRIEF» (id 9). Визуальный QA в реальном
браузере 1 440×900: **0 карточек с горизонтальным overflow и 0 с внутренней прокруткой на Owner Home
и Sales Plan** (замер DOM). Семь дефектов найдены глазами и исправлены (см. §8 документа).

**Ежедневная сводка.** `V_CT_DAILY_BRIEF_LINES` / `V_CT_DAILY_BRIEF`: Вчера · План · Главные отклонения ·
Сегодня сделать (≤ 4) · Требует решения владельца (≤ 3) · Обновление данных; без SQL-терминов.

**Тесты.** Phase 1: 22/22 до и после. Phase 1.1: `ct_phase11_validation.sql` 10/10 (T23–T32).
**Откат.** `tools/ct_phase11_rollback.sh` + `tools/metabase_ct_phase11_rollback.js` (к состоянию `075f45a`).
**Не начато:** Phase 2. Production вне CT_* не изменён.

### 2026-09-10 — Owner Control Tower Phase 1: план, факт и очередь действий в BigQuery + Metabase

Сезонная модель из `docs/analysis/season_2026_2027/` переведена в живой контур.
План версионирован в BigQuery, факт собирается из production-витрин WB и Ozon без
изменения их семантики, запас считается из источников, а не из константы. Владелец
открывает две панели Metabase вместо чтения CSV.

**Границы соблюдены.** Control Tower читает production и пишет только новые объекты
`CT_*` / `V_CT_*`. Stage B, `V_ADV_COSTS`, `FACT_*`, `MART_*`, `V_DASH_*`, `REF_*`,
`ozon_mart` и загрузчики Apps Script не изменялись — сверено инвентарём объектов до и
после (47 вне CT-namespace в `wb_mart`, 14 в `evetis_ref`).

**Создано.** 13 таблиц `evetis_ref.CT_*` (версии плана, месячный seed, суточная кривая,
дневной план, OPEX, партии и сроки, срез запаса, план сборки наборов, очередь действий
и журнал статусов, материализованные факт и запас, журнал прогонов); 18 витрин
`wb_mart.V_CT_*` (BOM, план, факт, физические единицы, движение поставок, правда о
запасе, план/факт, запас→деньги, наборы, потребность в отгрузке, крем для рук, алерты,
кандидаты действий, очередь, свежесть, Owner Home); 3 процедуры `sp_ct_*`.

**Metabase.** Коллекция «00 · Owner Control Tower» (id 9), 20 карточек, дашборды
EVETIS OWNER HOME (id 5) и EVETIS SALES PLAN (id 6). Коллекции 5–8 и дашборды 1–4 не
затронуты.

**Сверка.** Факт WB сходится с `V_DASH_SKU_DAILY` с нулевой дельтой по пяти метрикам
августа, факт Ozon — с `FCT_OZON_SKU_PNL_MONTHLY` по шести. Итоги плана равны
утверждённому SET (16 806,2 карточек / 21 302,9 фл. / 14 885 717 ₽). Открытие сезона
34 514 фл., OPEX 527 000 ₽. Два расхождения оставлены как есть и задокументированы:
округление флаконов в seed-артефакте (1,6 фл. на сезон) и разное время срезов ФФ и
площадок (+5 фл.). Production под CSV не подгонялся.

**Тесты.** `sql/control_tower/ct_phase1_validation.sql` — 22 теста на ASSERT, 22/22
проходят. Воспроизводимость плана проверена отдельно: генерация из
`ct_03_daily_curve_and_plan.sql` даёт ровно те же 7 710 строк дневного плана.

**Ограничение.** Автозапуск `sp_ct_refresh_daily()` не настроен — вызывается вручную;
пока не запущен, витрина свежести честно показывает домены Control Tower как STALE.

**Откат.** `tools/ct_phase1_rollback.sh --dry-run`, затем `--all --confirm`. Удаляются
только объекты Control Tower; существующая аналитика продолжает работать.

Документация: `docs/control_tower/CT_PHASE1_IMPLEMENTATION_2026-09-10.md`.


### 2026-09-10 — Stage B cutover: исправлен контракт окна, снят манифест отката

По решению владельца (STAGE B CUTOVER — CONDITIONAL GO) до шага B1 внесены две
обязательные правки порядка работ (`docs/ops/STAGE_B_BOOTSTRAP_RUNBOOK.md` §10,
ревизия 2).

**1. `wb-mart` на паузе всё окно.** Прежний шаг B10 (resume сразу после Фазы B)
удалён: после B9 Stage 3B ещё меняет процедуры, логику MART и зависимые вью, и
плановый прогон попал бы на промежуточное состояние. Снятие паузы — финальный шаг
**K**, только после полного PASS приёмки `J` и решения владельца.

**2. Полный манифест отката** — `docs/ops/STAGE_B_CUTOVER_ROLLBACK_MANIFEST.md` и
`sql/rollback/stage3b_pre_cutover_2026-09-10/` (`R1`–`R8`, `FP_fingerprint.sql`,
справочный `SCHEMA_pre_cutover.sql`). Определения сняты из `INFORMATION_SCHEMA.*.ddl`
production, а не реконструированы из Git: обе процедуры и все 8 вью шага I
побайтово равны живым объектам (sha256). Все операторы проверены dry-run
постейтментно.

**Что выяснилось при снятии.**
* Четыре вью (`V_ADS_FUNNEL_QUERY_DAILY/_28D/_90D`, `V_ADS_FUNNEL_SKU_28D`) не
  имеют побайтовой копии ни в одной из 199 версий Git. Не дрейф: у трёх отличие
  только в комментариях, у четвёртой — ровно то переименование колонки, которое
  вносит шаг I. Но откат из Git был бы неточным.
* Между production `sp_bootstrap_facts` (`5461db8`) и HEAD логика шести
  существующих FACT не меняется — только гейт и §1.7/§1.8.
* Stage 3B для `MART_SKU_DAILY` строго аддитивен, а действующая
  `sp_build_mart_sku_daily` не читает `FACT_ADS_COSTS_DAILY` вообще. Отсюда самый
  жёсткий гейт окна: 57 существующих колонок витрины обязаны пройти его побайтово.
* Переименовываемую колонку `mart_ad_spend_rub` читают только две вью, которые шаг
  I сам пересоздаёт; ни одна из 96 карточек Metabase на них не опирается.
* `wb-mart-prod` работает 4 раза в сутки (07/09/12/16 MSK), а витрина уже отстаёт
  от RAW (финансы и продажи обновились после сборки 07:04). Добавлен шаг **B2a** —
  контрольная пересборка на прежней семантике, чтобы B0 снимался на свежей сборке
  и эффект cutover не смешивался со свежими данными.

### 2026-09-10 — PHASE A CLOSED: правка контракта I2 и закрытие гейта

По ACK владельца в `sql/raw/adv_costs_snapshot_validation.sql` внесена **только**
согласованная узкая правка: `I2` оценивает конфликт окон среди строк, чья
`updDate` попадает в запрошенный интервал `period_from … period_to`.
Проверяемое свойство прежнее — дата не может собираться из двух окон одного
рана; изменился периметр, из которого исключены строки, в canonical и так не
попадающие (`I4 = 0` это подтверждает).

Out-of-window ответы **сохранены**: ни одна строка не удалена и не подавлена.
Добавлен наблюдаемый показатель `I2b` — без ожидания «0», потому что это
поведение источника, а не наше свойство. Авторитетный счётчик —
`RAW_WB_ADV_COSTS_RUNS.rows_out_of_window`, RAW пересчитывается для сверки.
Замер: журнал 5, RAW 5, из 6 900 журналированных строк (0,07 %).

**Регрессия пройдена полностью.** Новый `I2 = 0`; прежней формулировкой `I2 = 3`,
и все три относятся только к `2026-07-12` (на других датах 0). `I1`, `I3`, `I4`
= 0. `I5` без изменений: `day_lost 0 · day_new 0 · day_changed 2 · −300 ₽`.
`I6` violations 0, settled 136 из 150, unsettled 14 — **все только по возрасту**,
по иным причинам 0. `I7` поздних ревизий 0, `I8` 0, `P1.needs_recheck` 0.
Инвариант держится: sha256 тела `V_ADV_COSTS` совпал, загрязнения
`ADSBACKFILL_`/`ADSAUDIT_`/`ADSRECHECK_` в canonical 0/0/0.

# PHASE A CLOSED — GO FOR STAGE B CUTOVER PRECHECK

Все семь пунктов гейта §6 пройдены. **Cutover не выполнялся:** `V_ADV_COSTS`
по-прежнему `UNION_PREBOOTSTRAP`, гейт Stage 3B `FALSE`, объектов Stage 3B в
production 0, `_MART_BOOTSTRAP_LOCK` свободен. B4a, B4b, deploy Stage 3B и
`wbAdsBqCreateViews()` не выполнялись.

Последовательность cutover (precheck P-1…P-7, Фаза B B1–B10, Stage 3B C–J,
откат одной строкой) записана в `docs/ops/STAGE_B_BOOTSTRAP_RUNBOOK.md` §10.

### 2026-09-10 — Stage B Recovery: bootstrap PASS 3, гейт открыт по одному пункту

Ран `ADSBACKFILL_20260910_083850_614`, 08:38:49…08:39:38 MSK: 5 окон из 5 с
commit-marker, 2 104 строки. Три прохода выполнены в три разные календарные
сутки — 08.09, 09.09, 10.09.

**Цель bootstrap достигнута.** `settled` 13 → **136 из 150**, `not_loaded` 0,
`needs_recheck` 0. Все 14 unsettled суток не проходят только по `age_ok`: они
моложе `contract_settle_days = 15`, и двенадцать из них уже имеют
`stable_ok = true`. `billed_complete` покрывает весь расчётный период целиком.

**Коррекция подтверждена трижды.** `I5` третьи сутки подряд: `day_lost 0 ·
day_new 0 · day_changed 2 · total_delta −300 ₽`, те же две даты — `2026-07-12`
−108 ₽ (OUT_OF_WINDOW) и `2026-08-05` −192 ₽ (TRANSIENT_SPIKE).

**Инвариант держится.** sha256 тела `V_ADV_COSTS` не менялся, строк
`ADSBACKFILL_`/`ADSAUDIT_`/`ADSRECHECK_` в canonical 0/0/0, контур `ADSPROBE_`
заморожен трое суток. Апрель–август совпали с baseline до копейки, изменился
только сентябрь. `FACT` совпал с canonical копейка в копейку (539 193 ₽).
Ни одна из 6 287 bootstrap-строк в экономику не попала.

🔴 **GATE NOT PASSED — открыт ровно один пункт: `I2 = 3` при ожидании 0.**
Все три нарушения — одна и та же пара `(run_id, 2026-07-12)`, повторённая в
каждом проходе: окно w2 (12.06…11.07) получает от WB одну строку с датой 12.07,
окно w3 возвращает по этой дате законные 16 строк. Это не дефект данных:
загрузчик такое поведение WB знает и считает явно (`rows_out_of_window`, сейчас
5 строк из 6 900), canonical эти строки отбрасывает — `I4 = 0`, а тот же `I2`,
ограниченный строками внутри окна, даёт 0. Четвёртый проход не поможет: он
добавит четвёртое такое же нарушение.

Предложена узкая правка формулировки `I2` в
`sql/raw/adv_costs_snapshot_validation.sql`. **Без ACK владельца не вносится** —
ослаблять гейт ради продвижения этапа запрещено контрактом Stage B. Пока пункт
открыт: Фаза A OPEN, Stage 3B не разворачивать, B4a не выполнять,
дополнительный проход не назначается.

Разбор и доказательства: `docs/ops/STAGE_B_BOOTSTRAP_PASSES.md`.

### 2026-09-09 — Stage B Recovery: bootstrap PASS 2 выполнен

Ран `ADSBACKFILL_20260909_184946_692`, 18:49:45…18:50:37 MSK: 5 окон из 5 с
commit-marker, 2 095 строк, одна вне окна. Дублей маркеров 0, сирот RAW 0,
RAW 7 651 → 9 783.

**Коррекция воспроизвелась на независимом чтении.** `I5` дал те же числа, что
сутки назад: `day_lost 0 · day_new 0 · day_changed 2 · total_delta −300 ₽`, и те
же две даты — `2026-07-12` −108 ₽ (OUT_OF_WINDOW) и `2026-08-05` −192 ₽
(TRANSIENT_SPIKE). Совпадение до рубля означает, что −300 ₽ — устойчивое
свойство данных, а не артефакт одного ответа API.

**Первая настоящая сверка прироста.** Между baseline-отметкой и проходом прошёл
штатный ран `ADSRAW_20260909_050725_879` (окно 02.09…08.09), поэтому production
canonical законно вырос: 2 089 → 2 096 строк, 536 457 → 537 513 ₽. Р2 показывает
37 строк после baseline на 9 356 ₽ при итоговом приросте 7 строк / 1 056 ₽:
30 строк вытеснили свои прежние копии с тем же ключом — работа дедупа, а не
потеря. Р3: затронуты ровно семь дат 02.09…08.09, то есть operational-окно того
же рана, и ни одной другой. Помесячно апрель–август совпали с baseline до
копейки, изменился только сентябрь. `FACT` совпал с canonical копейка в копейку
(537 513 ₽, `lag` 1 сутки). Строк `ADSBACKFILL_`/`ADSAUDIT_`/`ADSRECHECK_` в
canonical 0/0/0 — ни одна из 4 183 bootstrap-строк в экономику не попала.

**Покрытие.** `stable_reads` min 1 → 2, avg 1,9 → 2,93; `settled` 11 → 13;
`not_loaded` 0. Ни одни сутки больше не имеют единственного чтения.

**Прогноз по гейту.** `contract_n_stable = 3`, `contract_settle_days = 15`.
Связывающее ограничение ровно одно — `stable_ok` (124 суток не проходят), и всем
им не хватает **ровно одного** чтения: `stable_reads = 2`, из них 122 уже
`age_ok`. Ожидание после PASS 3 — `settled` ≈ 135 из 149; оставшиеся 14 моложе
15 суток и не расчётны по контракту. Оговорка: счётчик стабильности сбрасывается
при изменении `fingerprint`, поэтому это ожидание, а не гарантия.

Фаза A остаётся OPEN. Следующий шаг — PASS 3 (2026-09-10) и полный validation
pack. Журнал проходов: `docs/ops/STAGE_B_BOOTSTRAP_PASSES.md`.

### 2026-09-08 — Stage B Recovery: bootstrap PASS 1 выполнен

Владелец выполнил `loadWbAdsCostsBootstrapPass()` 19:06:43…19:08:00 MSK.
Ран `ADSBACKFILL_20260908_190645_927`: 5 окон из 5 с commit-marker, 2 088 строк,
одна вне окна, `status = OK`. Дублей маркеров 0, сирот RAW без журнала 0.

**Блокер Stage B снят.** `not_loaded` 122 → **0**, `I5.day_lost` 122 → **0**,
`day_new = 0`. Снапшот покрыл историю целиком: 116 → 2 087 строк,
28 684 → 536 157 ₽, 13.04…07.09, 145 суток.

**Production invariant выдержан полностью.** Тело `V_ADV_COSTS` не менялось
(sha256 `0699a82e…`), строк `ADSBACKFILL_`/`ADSAUDIT_`/`ADSRECHECK_` в canonical
0/0/0, RAW выросла 5 563 → 7 651. Штатных ранов между baseline-отметкой и
проходом не было, поэтому canonical совпал с baseline побайтово: 2 089 строк /
536 457 ₽, помесячные суммы `A1` до копейки, `FACT` 536 457 ₽ и лаг 1 сутки —
без движения. 2 088 строк легли в RAW, ни одна не попала в экономику.

**Дельта снапшота против union: −300 ₽ на двух датах, обе объяснены.**
`2026-07-12` −108 ₽ — OUT_OF_WINDOW, разобран на уровне строк: окно w2
(12.06…11.07) вернуло строку с датой 12.07, окно w3 запрашивало эту дату и
вернуло 16 строк на 3 986 ₽, union хранит 4 094 = 3 986 + 108, снапшот лишнюю
строку отбрасывает. `2026-08-05` −192 ₽ — TRANSIENT_SPIKE, совпадает с
ожиданием X1 точно. Ожидания X1 по трём другим датам к PASS 3 нужно
переизмерить: они сняты симуляцией 20.08 на узких окнах, bootstrap читает WB
заново окнами по 30 суток.

**Фаза A остаётся OPEN.** `day_lost = 0` необходимо, но не достаточно:
`settled` 11 из 148, `stable_reads` min 1 / avg 1,9 / max 8 — `billed_complete`
требует `N_STABLE` независимых чтений. Следующий шаг — PASS 2 (2026-09-09).

### 2026-09-08 — Stage B Recovery: runbook bootstrap, ревизия 2

Уточнены три места, где инструкция была бы неверна на практике.

**Production invariant больше не фиксированная сумма.** Требовать неизменности
`2 089 строк / 536 457 ₽` после каждого прохода — значит запрограммировать ложную
тревогу на второй же день: штатные раны `ADSRAW_` идут всё время bootstrap и
законно двигают обе величины. Инвариант переформулирован: тело `V_ADV_COSTS`
неизменно (sha256), вклад `ADSBACKFILL_`/`ADSAUDIT_`/`ADSRECHECK_` в canonical
равен нулю, RAW не уменьшается; прирост допускается только от ранов `ADSRAW_`
после baseline-отметки `2026-09-08 05:08:03` и подлежит отдельной сверке по
датам. Отдельно зафиксировано, что перетекание строк между контурами
`ADSPROBE_` → `ADSRAW_` при неизменном итоге — это работа дедупа по ключу
`(advertId, updTime, updSum)`, а не загрязнение.

**Три прохода — минимум наблюдений, а не доказательство завершения.** Введён
completion gate из семи пунктов: разные календарные сутки, полный validation
pack, `I5.day_lost = 0`, `day_new = 0` либо объяснение, разобранные `day_changed`,
пройденные проверки стабильности и покрытия, отсутствие дублей и потерь. Если
после PASS 3 гейт не пройден — Фаза A остаётся OPEN, Stage 3B не разворачивается,
B4a не выполняется, назначается дополнительный проход в следующие сутки.
`N_STABLE` не понижается, timestamps не правятся, журнал не редактируется.

**Порядок проверок закреплён:** PASS 1 и PASS 2 — A1, P1, production invariant;
PASS 3 и каждый дополнительный проход — полный pack (A1, P1, I1–I9, X1, invariant,
gate). Описано назначение X1: это проверка механизмов (revoked record,
out-of-window, transient spike) на четырёх известных датах, а не совпадение суммы
−334 ₽, измеренной симуляцией 20.08.2026.

B4a разрешён только после фактического прохождения гейта, а не после третьего
запуска как такового. Прежние запреты сохранены и собраны в §9 рунбука.
Все девять SELECT-запросов рунбука проверены dry-run: синтаксис и имена сходятся.

### 2026-09-08 — Stage B Recovery: PASS 1 bootstrap НЕ выполнен (BLOCKED)

Production не менялся, DDL и DML не выполнялись. Этап дал операционную инструкцию.

**Почему BLOCKED.** `loadWbAdsCostsBootstrapPass()` — Apps Script в проекте
владельца, привязанный к таблице. Пути запуска из репозитория нет, и это
проверено: script ID в репозитории отсутствует; токен `gcloud` не имеет scope'ов
Drive/Sheets/Apps Script (Drive API отвечает 403 `ACCESS_TOKEN_SCOPE_INSUFFICIENT`);
`script.googleapis.com`, `sheets`, `drive` в GCP-проекте не включены; загрузчика
`adv/v1/upd` нет ни в `cloud/`, ни в `pipelines/`. Эмуляция функции SQL-запросами
означала бы подделку commit-marker и запрещена по существу.

**Baseline подтверждён без дрейфа** относительно отчёта Stage B: `V_ADV_COSTS` =
`UNION_PREBOOTSTRAP` (sha256 `0699a82e…`), Stage 3B объектов 0, оба
`_MART_BOOTSTRAP_LOCK` свободны, ранов `ADSBACKFILL_` 0, I5 `day_lost = 122`,
I6 settled 10 / unsettled 138 / not_loaded 122, 13 слоёв OPS OK, 0 инцидентов.

🔴 **Новая находка — `wbAdsBqCreateViews()` откатит шаг A5.** Функция
безусловно пересоздаёт `V_ADV_COSTS` дедупом по всей `RAW_WB_ADV_COSTS` без
фильтра по префиксу рана (`apps-script/WbAdsBigQuery.gs:331`). Сегодня безвредно
— `UNION_LEGACY` и `UNION_PREBOOTSTRAP` совпадают (2 089 строк / 536 457 ₽ обе).
После первого же прохода bootstrap вызов втянет строки `ADSBACKFILL_` в
production-экономику и молча завысит `FACT_ADS_COSTS_DAILY`. Защиты в коде нет;
запрет внесён в `CLAUDE.md`.

**Ответ по шагу B4a** (`WB_ADS_COSTS_OPERATIONAL_DAYS_` 7 → 14,
`apps-script/WbAdsRawLoader.gs:112`): выполнять ПОСЛЕ завершения bootstrap,
внутри Фазы B между B3 и B4b. Раньше нельзя — ежедневные раны `ADSRAW_` входят в
действующий canonical, union умеет только расти, и расширение окна подняло бы
суммы `FACT` до cutover, обессмыслив сам гейт I5.

Инструкция на три прохода: `docs/ops/STAGE_B_BOOTSTRAP_RUNBOOK.md`.

### 2026-09-08 — Stage B: cutover рекламного биллинга НЕ выполнен (NO-GO)

Production не переключался, DDL и DML не выполнялись. Этап дал диагностику.

**Причина.** Собственный гейт проекта I5 из
`sql/raw/adv_costs_snapshot_validation.sql` даёт `day_lost = 122` при требуемом 0.
Переключение `V_ADV_COSTS` на `V_ADV_COSTS_SNAPSHOT` стёрло бы 94,7 % истории
рекламных списаний: снапшот покрывает 116 строк и 28 684 ₽ против 2 089 строк и
536 457 ₽ в действующем canonical, апрель–июль обнулились бы полностью.

**Корень.** Snapshot-слой считает авторитетными только строки с commit-marker в
журнале окон. История 13.04–12.08 снималась до появления журнала. Единственный
механизм её оживления — `loadWbAdsCostsBootstrapPass()` (шаги A7–A9 роллаута),
и он никогда не запускался: ранов `ADSBACKFILL_` не существует ни одного.
Фаза A остановилась после A5–A6.

Доделать в одну сессию нельзя: по контракту функции три прохода обязаны идти в
разные сутки, а `billed_complete` дополнительно требует стабильности N_STABLE
последовательных чтений. Плюс это Apps Script в проекте владельца.

**Что при этом проверено и работает.** На 23 сутках, покрытых обоими слоями,
коррекция снапшота составляет −1 ₽: механика (последний полный ответ, ключ
advertId+updTime, отброс строк вне окна) исправна. Проблема ровно одна — покрытие.

**Измеренное расхождение статистики и биллинга** (подтверждает аудит, не артефакт
одной сборки): апрель +1 795,47 · май +3 864,53 · июнь +3 410,99 · июль +235,46 ·
август +105,36 · сентябрь +64,61. Итого +9 476,42 ₽ (+1,76 %). Это и есть величина,
на которую после Stage 3B снизится рекламный расход в экономике и вырастет вклад.

**Почему Stage 3B нельзя развернуть в обход.** Гейт `pr_mart1_facts.sql:74-78`
даёт FALSE — корректно. Stage 3B берёт `billed_complete` из
`V_ADV_COSTS_DAY_COVERAGE`, а на неполных сутках все billed-KPI по контракту NULL.
Сегодня таких суток 138 из 148: витрина потеряла бы рекламную экономику на 93 %
истории.

Разбор, дорожная карта и проверочный запрос —
`docs/ops/STAGE_B_CUTOVER_BLOCKED_2026-09-08.md`.

### 2026-09-08 — Stage A Closeout: поправка к F-04, adoption Terraform, гейт деплоя

**Поправка к находке F-04 — важнее остального в этой записи.**
Аудит утверждал, что `sa-ozon-ingestion` имеет `bigquery.dataEditor` и
`dataViewer` на уровне всего проекта и может писать в WB-датасеты. Это неверно.
Обе привязки — УСЛОВНЫЕ: `dataEditor` ограничен `datasets/ozon_raw`, `dataViewer`
ограничен `datasets/evetis_ref`. Изоляция маркетплейсов была реализована ДО
Stage A и реализована правильно.

Ошибка возникла из-за формы проверки: `gcloud projects get-iam-policy
--format="value(bindings.role)"` молча отбрасывает поле `condition`, и условная
привязка выглядит как безусловная. Права проверять только через `--format=json`
с чтением `bindings[].condition`.

Следствия:
- запись `WRITER` в ACL датасета `ozon_raw`, добавленная 08.09 как «шаг сужения
  прав», удалена как избыточная — ACL вернулся в состояние до Stage A.
  Эффективные права SA за весь этап не менялись ни разу;
- `infra/terraform/ozon_iam.tf` переписан: описывает реальные условные привязки
  вместо dataset-ACL;
- `docs/ops/STAGE_A_OZON_IAM_CUTOVER.md` переписан из runbook в разбор ошибки;
  команды снятия ролей удалены — выполнять их не нужно;
- дымовой прогон `ozon-runtime-fast` уже без избыточной записи: stocks 197 строк,
  fbo_postings 175 строк, errors 0.

**Terraform adoption выполнен.** `terraform apply` сохранённого плана:
12 imported, 4 added, 4 changed, **0 destroyed**, ни одного forces replacement.
Повторный plan — `No changes`. Ревизия сервиса коммуникаций осталась
`00025-rq8`, флаги публикации `true`, расписание и заголовки планировщика не
изменились. В state 115 ресурсов вместо 99.

**F-19 закрыта fail-closed.** Добавлены:
- `services/wb-communications/deploy/preflight_env.py` — преддеплойный гейт,
  сравнивает env-файл с живым Cloud Run и возвращает ненулевой код при любой
  неподтверждённой дельте; недоступность живой конфигурации — тоже отказ;
- `services/wb-communications/deploy/env.production.live.yaml` — снимок
  фактической несекретной конфигурации (40 переменных, 7 секретных исключены);
- `services/wb-communications/tests/test_deploy_contract.py` — 8 тестов:
  незадекларированное расхождение, исчезнувший поведенческий флаг, затирание
  secret-backed переменной литералом, секреты в файлах, наличие гейта, DEPLOY.md;
- `DEPLOY.md` переписан: команда деплоя идёт только после гейта.

Гейт окупился при первом запуске: нашёл ВОСЬМОЕ расхождение, пропущенное в
отчёте Stage A — `TELEGRAM_CHAT_ID` в файле указывает на личный чат, а в
production стоит групповой. Плюс `TELEGRAM_WEBHOOK_URL`: в файле пустой литерал,
в production значение из Secret Manager — деплой файлом оборвал бы вебхук.
Живая конфигурация НЕ менялась.

**F-18 вынесена в реестр.** `docs/ops/SECURITY_BACKLOG.md`: сервис коммуникаций
доступен из интернета (`ingress=all`, `run.invoker` у `allUsers`), `/poll`
защищён статическим заголовком, читаемым из конфигурации планировщика. Не
исправлялось намеренно — это изменение способа вызова сервиса. Заведён гейт:
пока F-18 открыта, новые компоненты с правом записи во внешние сервисы, включая
репрайсер, не добавляются. Ссылка продублирована в `CLAUDE.md` и
`docs/CURRENT_PROJECT_STATE.md`.

Шесть коммитов Stage A на момент Closeout уже находились в `origin/main`
(проверено `git ls-remote`), push не потребовался.

### 2026-09-08 — Stage A: восстановление контроля над production

Этап не менял бизнес-логику аналитики и не добавлял функциональности. Задача —
сделать уже работающие компоненты воспроизводимыми и управляемыми.

**Что изменено.**

- `sql/ref/stage3_4b1_management_landed_cogs.sql` — восстановлен авторитетный
  источник двух объектов, которые существовали только в production: таблицы
  `evetis_ref.REF_COST_ADDITIONAL_LANDED` (DDL + 16 строк регистра) и вью
  `evetis_ref.V_PRODUCT_COGS_EFFECTIVE` редакции 3.4B.1. Сверка с production —
  семантический MATCH. Сид неразрушающий (CREATE TABLE IF NOT EXISTS + MERGE
  WHEN NOT MATCHED). Добавлен гейт против повторного прогона аддитивного UPDATE
  себестоимости: он не идемпотентен и второй прогон удвоил бы аллокацию
  сертификации по пяти SKU. В `pr_ref_cogs_history.sql` и
  `stage3_4b_canonical_cogs.sql` добавлены гейты регрессии контракта.
- `services/wb-communications/` — в репозиторий заведён сервис ответов на отзывы
  и вопросы WB. Код восстановлен из архива сборки Cloud Build `e7f0e35c`,
  побайтово совпадает с образом ревизии `00025-rq8`. Провенанс и расхождение
  живой конфигурации с `deploy/env.production.yaml` описаны в `PROVENANCE.md`.
- `infra/terraform/wb_communications.tf`, `infra/terraform/ozon_iam.tf` — Cloud Run
  Service, Scheduler, service accounts и целевые привязки IAM описаны через
  `import`-блоки. `terraform plan`: 11 to import, 4 to add, 4 to change,
  **0 to destroy**, ни одного forces replacement. Apply выполняет владелец.
- `.github/workflows/ci.yml` — `paths` расширены на `services/**` и `pipelines/**`;
  добавлены job'ы `wb-communications` (compileall, 195 тестов, docker build) и
  `ozon` (compileall, тесты контракта, сборка обоих образов). Деплоя в CI нет.
- `pipelines/ozon/tests/test_deployment_contract.py` — четыре офлайновых теста
  согласованности `REGISTRY` и `ENTITIES` в Terraform: пропущенная сущность,
  неизвестная сущность, несовпадение каденции и mutable-тег вместо digest.
- `pipelines/ozon/DEPLOYMENT.md` — доказанный провенанс образов и контракт
  «build once → promote digest». Зафиксировано, что тег `latest` указывает на
  образ на трое суток старше работающего в production.
- `sql/ops/stage_a_stocks_registry_truth.sql` — реестр конвейеров приведён к
  фактам: производителем `wb_raw.RAW_WB_STOCKS` объявлен `stocks_snapshot`
  (Apps Script), `stocks_cloudrun` выключен как не введённый в эксплуатацию.
- `docs/ops/STAGE_A_OZON_IAM_CUTOVER.md` — незавершённый шаг изоляции прав Ozon.
- `README.md`, `CLAUDE.md`, `docs/CURRENT_PROJECT_STATE.md` — приведены к
  фактической архитектуре. `ARCHITECTURE.md`, `DATA_MODEL.md`, `PROJECT_RULES.md`
  помечены как исторические, содержимое не тронуто.

**Что изменено в production.**

- ACL датасета `ozon_raw`: выдан `roles/bigquery.dataEditor` для
  `sa-ozon-ingestion` (аддитивно, прав ни у кого не убыло).
- `wb_ops.OPS_PIPELINE_REGISTRY`: обновлены две строки метаданных
  (`stocks_snapshot`, `stocks_cloudrun`).

Больше ничего. Данные заказов, продаж, финансов, остатков, себестоимости,
рекламы и Ozon не затронуты; дашборды не менялись; ни одного отзыва или ответа
в Wildberries не опубликовано.

**Как проверено.** Контрольные величины до и после этапа совпадают: FACT_ORDERS
4610, FACT_SALES 4284, FACT_FINANCE 206304, MART_SKU_DAILY 7777, COGS — 38
интервалов, сумма 11503.104774, 0 нерезолвленных строк витрины, 4283 покрытых
единицы. Тесты: cloud 187, wb-communications 195, ozon 4; typecheck, lint,
terraform fmt и validate — PASS. Детектор здоровья после правки реестра: 7
чеков HEALTHY, 0 активных инцидентов.

**Что осталось открытым.** Снятие двух проектных ролей BigQuery у
`sa-ozon-ingestion` (заблокировано политикой среды, где выполнялся этап) и
`terraform apply`. Оба шага описаны и передаются владельцу.

### 2026-09-07 — Гигиена репозитория: возврат production-кода в Git и политика хранения

**Зачем.** В рабочем дереве накопилось 99 неучтённых файлов. Разбор показал не беспорядок, а два дефекта целостности.

🔴 **Production-код работал вне Git.** `pipelines/ozon/runtime/entities.py` с приёмом полного тарифного контракта Ozon и сущностью `seller_info` существовал только на диске. Доказательство: `ozon_raw.RAW_OZON_PRICE_COMMISSIONS` (600 строк) и `ozon_raw.RAW_OZON_SELLER_INFO` (2 строки) записаны Cloud Run 07.09.2026 в 03:31 UTC, а писать в них может только этот код. Туда же — авторитетный DDL шести вью `ozon_mart`, уже развёрнутых и участвующих в решениях, но без исходника в репозитории. Потеря ноутбука означала бы потерю воспроизводимости живого загрузчика.

🔴 **Правило игнора молча теряло код.** Список исключений перечислял пять скриптов `_bf_*.py`, а их было шесть: `_bf_sku_spend_boundary.py` (97 строк, догрузка границы чанков SKU-расхода Performance API) не попадал ни в репозиторий, ни в `git status`. Исключения переведены на маску `!docs/ozon/audit_*/raw/backfill_v1/*.py`. Добавлена проверка, ловящая именно этот класс ошибок: `git ls-files | xargs -n1 git check-ignore --no-index` должен быть пуст.

**Политика.** `docs/architecture/REPOSITORY_DATA_POLICY.md` — что живёт в Git, что в BigQuery, что в GCS, что остаётся локально. Принцип: Git хранит решения и код, данные живут в BigQuery и GCS; правило `.gitignore` не удаляет файл, а лишь перестаёт им управлять.

**Возвращено в Git:** 81 файл — production-код Ozon, 1 417 строк DDL с откатами, 7 скриптов backfill, генератор ТЗ, 5 отчётов этапов 3.4D/3.5A, 59 файлов доказательств, 4 плана поставок. Четыре официальные тарифные книги Ozon оставлены как первичное доказательство: архивную редакцию 15.07–27.08 повторно скачать нельзя.

**Выведено из-под версионирования (файлы остались на диске):** сгенерированные книги `docs/**/*.xlsx`, рабочая папка `Claude outputs/`, операционные ТЗ фулфилменту `docs/tz_ozon_*/`.

🔴 **Требует решения владельца.** `docs/EVETIS_прайс-лист_РРЦ_2026-09.xlsx` содержит РРЦ — решение владельца, которого нет ни в одной таблице `evetis_ref` (проверено по INFORMATION_SCHEMA: колонок rrc/rrp/msrp не существует). Сейчас это единственная копия на одном диске. Место таких данных — `evetis_ref`, а не книга Excel.

🔴 **Репозиторий публичный.** В нём уже опубликованы себестоимость по SKU в рублях, маржинальность, идентификаторы кампаний и планы поставок. Это не утечка учётных данных — секретов в дереве и истории не найдено, — но коммерческая информация открыта. Требуется решение: закрывать репозиторий или сознательно принять открытость.

**Не сделано.** Коммит ADS-5 (`2e2b115`, дашборд Metabase «Search Queries», 6 892 строки) остаётся вне `origin/main`: он живёт на локальной `main` и на `origin/feat/pr1-wb-price-observer`. Это отдельное решение о слиянии, а не задача гигиены.


### 2026-09-07 — Stage PR-1: наблюдатель цен WB (READ-ONLY) и валидация ценовой семантики

**Что построено.** `wb_raw.RAW_WB_PRICES` — первая в проекте история наблюдений цены продавца Wildberries, append-only, грейн `nm_id × size_id × observed_at`. Плюс манифест наблюдений `wb_raw.WB_PRICES_OBSERVATIONS` (покрытие, свежесть, дрейф схемы) и три вью: `V_WB_PRICES_CURRENT` (текущее состояние выводится из истории, а не хранится перезаписью), `V_WB_PRICES_OBSERVED_CHANGES`, `V_WB_PRICES_OBSERVER_HEALTH`. Источник — `GET /api/v2/list/goods/filter` (`discounts-prices-api`), 25 SKU одним запросом, каденс 20 минут. **Это наблюдение, а не репрайсинг:** мутирующих методов WB в коде нет физически, целевые цены не считаются, ни одна цена маркетплейса не менялась.

🔴 **Токен `WB_PRICES_READ_TOKEN` фактически read-write.** Официальная документация WB («Decoding and verifying WB API tokens», 05.08.2026) определяет бит 30 поля `s` как признак read-only. В выданном токене `s = 8` (только бит 3 — «Цены и скидки»), **бит 30 не установлен** — то есть токен способен вызывать `POST /api/v2/upload/task`. Проверено разбором подписанного JWT; мутирующий вызов не совершался и совершаться не должен. Следствие: `google_cloud_scheduler_job.wb_prices_prod` создан `paused = true`, деплой ожидает перевыпуска токена в режиме «Только чтение». Побочно это исправляет вывод PR-0 о том, что WB не позволяет выдать read-only токен на цены — позволяет, штатным механизмом.

**Интрадей-идемпотентность без изменения схемы.** `LOADER_RUNS` идемпотентен по `(environment, loader_name, logical_period)`; у суточных загрузчиков период — дата. Наблюдателю такое подавление нужно внутри окна и категорически не нужно между окнами, иначе суточный ключ подавил бы все прогоны после первого и интрадей молча выродился бы в один снимок в сутки. Решение: `logical_period` наблюдателя — 20-минутное окно UTC (`2026-09-07T10:20`). Колонка имеет тип STRING и формат не ограничивает, политика периода объявляется загрузчиком в `registry.ts` — механизм, который авторы каркаса уже применили для витрины (D-1 МСК). DDL `LOADER_RUNS` не менялся. Три уровня идемпотентности: guard по окну, детерминированный `jobId` load-джобы, манифест по `observation_id`.

**Fail-closed.** Пустой ответ — отказ, а не «снимок без товаров». Исчезнувшее обязательное поле — отказ до записи. **Отсутствующая цена никогда не становится нулём:** `0` — валидная цена, `null` — отсутствие данных, смешение исказило бы будущий ценовой пол. Новое поле WB — прогон успешен, `schema_status = DRIFT_NEW_FIELDS`, поле залогировано. Покрытие считается от справочника, а не от прошлого снимка, и лишний товар не компенсирует пропавший: 24 из 25 плюс один неожиданный дают 96 %, а не 100 %.

🔴 **Разрыв цен WB/Ozon из PR-0 — PARTIALLY VALIDATED, и база сравнения была неоднородной.** PR-0 сообщил медиану 0,49, сравнивая WB `finished_price` с Ozon posting `price_rub`. Реконструкция 16 транзакций WB и 18 отправлений Ozon показала, что это величины по разные стороны маркетплейс-субсидии. Для WB установлено тождество `finished_price = price_with_disc × (1 − spp/100) − payment_sale_amount` (проверено на 6 транзакциях до рубля) — это сумма, уплаченная покупателем **деньгами**, после СПП и после списания баллов. Для Ozon `price_rub` в отправлении растёт ровными ступенями (1133 → 1183 → 1233 → 1374) и совпадает с каталожной ценой: из 24 пар «отправление × снимок каталога той же даты» **12 совпадений точно, средняя доля 0,9675**; `payout_rub` составляет устойчивые ~59 % именно от неё. То есть Ozon `price_rub` — цена **продавца**, скидки «за счёт Озон» применяются к покупателю поверх и в поле не отражены. На корректной базе (обе стороны — цена продавца, 14 SKU) медиана **0,62**, для 9 несоставных товаров **0,57**. Разрыв реален и материален, но PR-0 его завышал.

🔴 **`total_price` в продажах WB — не каталожная цена.** У `nm_id 252442517` при неизменном `discount = 60 %` в августе встречается 10 различных значений `total_price`, причём в один и тот же день (21.08: 750, 775, 900, 1248), тогда как текущая каталожная цена — 1600. Это транзакционная величина уровня заказа, а не наблюдение текущей цены. Использовать её как «текущую цену продавца» нельзя — ровно этот пробел и закрывает наблюдатель.

**Истинный consumer-price parity — NOT DETERMINABLE FROM AVAILABLE SELLER DATA.** Цена покупателя Ozon не раскрывается ни pre-sale (`marketing_price` удалён), ни post-sale (posting-цена — величина продавца, `actions[]` даёт названия механик без сумм). Сравнение «цена покупателя WB против цены покупателя Ozon» из данных продавца не строится в принципе.

**СПП: pre-sale — НЕТ, post-sale — ДА, как живой вход репрайсера — НЕТ.** Наблюдается только по проданным SKU: 5–12 `nm_id` в сутки из 25 (покрытие 20–48 %), лаг от часа до трёх суток. PR-1 вокруг СПП не строится.

🔴 **Риск отключения `supplier/orders` и `supplier/sales` подтверждён, дата не объявлена.** Замена `POST /api/analytics/v1/order-feed` содержит только `sellerPrice`; `spp`, `finished_price`, `total_price` и `payment_sale_amount` в ней отсутствуют. Отключение уничтожит единственный оперативный источник СПП и цены покупателя WB. Миграция в PR-1 не выполнялась — рекомендован отдельный стейдж.

**Ozon не трогали.** Суточное схлопывание `(snapshot_date, offer_id)` в `RAW_OZON_PRICES` описано с требованиями к будущей миграции: новая таблица, а не изменение существующей (под ней живут `V_OZON_SKU_FORWARD_ECONOMICS_CURRENT`, `V_OZON_AGENT_DECISION_INPUT`, `V_OZON_SKU_CURRENT_TARIFF`, `V_OZON_TARIFF_CHANGE_LOG`), backfill невозможен.

**Тесты.** 55 новых (`prices_bucket` 12, `prices_normalize` 22, `prices_append` 8, `prices_loader` 13). Полный набор — 166 тестов в 19 файлах, все проходят; регрессий нет. Доказано тестами: период наблюдателя — окно, а не сутки; соседние окна дают разные `jobId`, поэтому неизменившаяся цена сохраняется; одно окно даёт тот же `jobId`, поэтому повтор не задваивает историю.

**Не сделано и почему.** Наблюдатель **не развёрнут**: Cloud Scheduler на паузе до перевыпуска токена. Двух реальных наблюдений нет — локальное исполнение невозможно, BigQuery API недоступен для локальных креденшелов (HTTP 403 на всех эндпоинтах). `roles/secretmanager.secretAccessor` на `WB_PRICES_READ_TOKEN` не выдан: политика секрета пуста, широкие гранты не выдавались, минимальный грант описан в Terraform. Строка `OPS_PIPELINE_REGISTRY` подготовлена, но закомментирована — включение до снятия паузы дало бы ложный инцидент. Состояние акций WB не собирается (вне границ стейджа).

**Файлы.** `sql/pricing/pr1_wb_price_observer.sql`, `sql/pricing/pr1_wb_price_observer_rollback.sql`, `infra/terraform/wb_prices_observer.tf`, `cloud/src/loaders/prices/*`, `cloud/test/prices_*.test.ts`, `docs/pricing/PR1_WB_PRICE_OBSERVER.md`.

### 2026-09-06 — Stage ADS-4: экономический потолок рекламы по SKU

**Что построено.** `wb_mart.V_ADS_SKU_ECONOMIC_LIMITS` отвечает на один вопрос: сколько рекламы товар выдерживает, прежде чем его вклад станет отрицательным. Окна 7 / 28 / 90 закрытых суток, `as_of = 2026-09-05`, незакрытые сутки не используются. Дашбордов, Decision Engine и целевого DRR нет.

**Контракт.** `contribution_before_ads = buyouts_rub − marketplace_fee_rub − logistics_cost_positive − net_product_cogs_rub`; `contribution_after_ads_and_product_cogs = contribution_before_ads − ad_spend`; `max_ad_drr_breakeven = contribution_before_ads / buyouts_rub`. 🔴 Ни одно поле не является прибылью: не включены хранение, штрафы, приёмка и прочие удержания уровня счёта, фулфилмент, OPEX и налоги, поэтому потолок — **оптимистичная верхняя граница**. Целевого DRR не вводится ни в каком виде: ADS-0 доказал, что единый допустимый DRR по ассортименту невалиден, а операционная цель — предмет ADS-7. Отрицательная экономика не обрезается: при отрицательном вкладе до рекламы потолок выходит отрицательным, и это факт, а не ошибка формулы. Fallback-себестоимости нет — при неполном покрытии COGS потолок NULL и состояние `MISSING_COGS`.

**Покрытие COGS — 25/25, включая наборы.** Статусы разрешения только `RESOLVED` (1 617 строк) и `NOT_APPLICABLE` (6 110); `UNMAPPED_SKU`, `UNKNOWN_NO_INTERVAL`, `CONTRACT_VIOLATION_MULTI`, `RETURN_LINK_UNRESOLVED` — ноль, непокрытого количества — ноль. 🔴 **14 из 25 SKU — наборы, и у всех есть явная себестоимость уровня набора** (`FF_ASSEMBLED_DERIVED` / `IMPORTED_FINISHED_SET`): компонентную экономику слой не собирает, STOP по §12 не потребовался. COGS меняется исторически (у 9 SKU по 2–3 интервала) и разрешается по дате.

🔴 **Историческая база ADS-0 воспроизведена, и расхождение объяснено.** Фактический DRR совпал по всем 12 SKU — значит выкупы и расход не менялись. Max DRR оказался ниже у шести (Крем Амбра 14,9 % → 7,0 %, Крем Вишня 7,2 % → 4,2 %, Энзимная пудра 21,6 % → 18,3 % и др.). Причина не в формуле: на момент замера ADS-0 витрина была собрана в 02.09 04:04 UTC, а финансовые строки за 01.09 загрузились в 09:24 UTC — **позже сборки**. Продажи грузятся почасово и независимо, поэтому окно ADS-0 содержало выручку 01.09 **без её затрат**. Пересборка ADS-1A внесла за 01.09 сбор 3 501,76 ₽ + логистику 730,63 ₽ = 4 232,39 ₽ против выручки 7 655 ₽. Себестоимость не менялась — удельные значения совпадают со справочником до копейки. Текущие числа корректны; значения ADS-0 были оптимистичны из-за структурно неполного последнего дня застывшей витрины.

🔴 **За 28 закрытых суток портфель убыточен после рекламы: вклад до рекламы 30 857 ₽ против расхода 36 321 ₽ → −5 464 ₽.** Четыре SKU убыточны ДО рекламы (`NEGATIVE_BEFORE_ADS`), пять тратят выше точки безубыточности (`ABOVE_BREAKEVEN`), десять ниже неё, три без рекламы, три без выручки.

**Самое дорогое наблюдение.** `EVT-HC-HAND-300` («Крем Руки») убыточен до рекламы на всех трёх окнах — max DRR −7,8 % / −21,4 % / −5,0 % — и при этом является крупнейшим потребителем бюджета: 57 665 ₽ за 90 суток, вклад после рекламы −72 416 ₽. Он единственный из четырёх убыточных до рекламы, кто вообще рекламируется. Выше точки безубыточности за 90 суток: Крем Амбра (24,2 % против 55,3 %), Энзимная пудра (29,6 / 47,1), Тоник УВЛ, Крем Вишня, Набор увл. тоник+сыворотка, Сыворотка АКНЕ.

**Сверка рекламного расхода — дельта 0 по всем окнам** между экономическим слоем, `MART_SKU_DAILY` и `FACT_ADS_SKU_DAILY` (11 241,72 / 36 320,73 / 274 809,77 ₽). Расход берётся из `MART_SKU_DAILY.ad_spend`, отдельного join к рекламному факту нет, поэтому рассинхронизация невозможна. Остаток 4,29 ₽ из ADS-1A здесь неприменим — то была scope-разница вью воронки поисковых запросов.

**Возвраты.** Числитель — `buyouts_rub` (валовая реализованная выручка, никогда < 0). Себестоимость совместима: `buyouts_qty × unit_cogs − reversal_cogs`, где reversal привязан к дате исходной продажи через `srid`. Возвраты живут отдельными полями и в базис выручки не входят, поэтому их себестоимость не может быть учтена дважды.

**Классификация только фактическая:** `NEGATIVE_BEFORE_ADS`, `ABOVE_BREAKEVEN`, `BELOW_BREAKEVEN`, `NO_AD_SPEND`, `NO_REVENUE`, `MISSING_COGS` — прямые следствия арифметики. Ни `SCALE`, ни `PAUSE`, ни `DECREASE_BID` не вводятся: это ADS-7.

**Качество.** 75 строк = 75 уникальных ключей `as_of × window × nm_id` (25 SKU × 3 окна), дублей 0, строк с открытым днём 0, нарушений тождества `after = before − ads` — **0**, нарушений формулы вклада — **0**, строк без COGS 0. SKU с нулевой рекламой присутствуют (33 строки из 75). Fan-out нет.

**Регрессия чистая.** Не менялись `MART_SKU_DAILY`, `FACT_ADS_SKU_DAILY`, `V_ADS_CAMPAIGN_DAILY`, вью воронки Ads-4, детектор здоровья (7 проверок, 0 unhealthy).

**Отложенные пункты ADS-3 подтверждены отложенными:** `ADS3-DEFER-1` (физическая `FACT_ADS_CAMPAIGN_DAILY` ждёт Stage 3B cutover) и `ADS3-DEFER-2` (`atbs`/`shks`/`canceled` в `FACT_ADS_SKU_DAILY` ждут безопасного пути деплоя `sp_bootstrap_facts`). Stage 3B не открывался; ни один из пунктов ADS-4 не блокировал.

**Файлы.** `sql/ads/ads4_sku_economic_limits.sql`, `docs/ADS4_SKU_ECONOMIC_LIMITS_2026-09-06.md`.

### 2026-09-06 — Stage ADS-3: производительность рекламы на уровне кампании (§5 заблокирован гейтом Stage 3B)

**Что построено.** `wb_mart.V_ADS_CAMPAIGN_DAILY` — производительность рекламы на грейне `day × advert_id` со всеми полями воронки, пересчитанными коэффициентами и конфигурацией кампании, приклеенной as-of. Дашбордов, экономики и Decision Engine нет.

**Закрытие ADS-2.** Push выполнен (`origin/main` = `0b67467`, divergence 0/0). 🔴 Проверка future-proof контракта суточной свёртки — **FAIL**: первая редакция брала последнюю строку по `(snapshot_date, advert_id, nm_index)` независимо для каждого `nm_index`, и при двух номенклатурах с удалением одной из них склеила бы синтетическое состояние из разных снимков — удалённая номенклатура воскресала бы как текущая. Доказано фикстурой, исправлено отдельным коммитом `dc8f356`: сначала выбирается целый снимок кампании, потом отдаются его nm-строки. Результат не изменился (21 011 строк), но пар «сутки × кампания» из более чем одного `snapshot_ts` теперь 0.

🔴 **`FACT_ADS_SKU_DAILY` НЕ изменялся — §5 заблокирован, и это правильно.** `atbs`, `shks`, `canceled` там действительно отсутствуют, но добавить их можно только через `sp_bootstrap_facts`, а его авторитетный исходник `sql/mart/pr_mart1_facts.sql` намеренно опережает production: он содержит отложенный код Stage 3B (`e30f668` / PR #116, §1.7 `FACT_ADS_SPEND_ALLOC_DAILY`, §1.8 `FACT_ADS_SPEND_UNALLOC_DAILY`) и открывается fail-closed 0-GATE, запрещающим деплой до Phase B cutover. Production подтверждает, что гейт закрыт корректно: `FACT_ADS_SPEND_ALLOC_DAILY` не существует, развёрнутая процедура на неё не ссылается, `V_ADV_COSTS_SNAPSHOT` не использует; расхождение измерено — 472 строки кода тела в репо против ~351 в проде. Прогон файла сегодня либо остановился бы на гейте, либо выкатил неготовый Stage 3B. Три недостающие метрики доступны на уровне кампании прямо сейчас; на уровне SKU — после открытия гейта, и это решение владельца.

🔴 **Объект отдан как VIEW, а не как таблица `FACT_ADS_CAMPAIGN_DAILY`.** В этом проекте `FACT_*` — таблицы, которые целиком пересобирает `sp_bootstrap_facts`; таблица вне конвейера протухла бы в тот же день, а добавить сборку нельзя по той же причине. Вью всегда свежая и не создаёт оркестрационного долга. Материализация под требуемым именем — один шаг после открытия гейта.

**`appType` измерен, ярлыки не введены.** Значения `{0,1,32,64}`. 🔴 `appType=0` — **959 строк, во всех метриках нули, прекратились 16.07.2026**: это пустой артефакт, а не строка-итог. Компоненты дизъюнктны: 323 877 (32) + 197 203 (64) + 22 738 (1) = 543 818 ₽ ≈ 543 817 ₽ в `FACT_ADS_SKU_DAILY`, то есть агрегация по `appType` двойного счёта не даёт. Семантика значений НЕ ДОКАЗАНА — desktop/mobile не пишем, платформенных срезов нет.

**Коэффициенты пересчитаны, а не усреднены.** Производность источника доказана с нулевым расхождением на 10 455 строках: `ctr = 100·clicks/views`, `cpc = sum/clicks`, `cr = 100·orders/clicks`. 🔴 Знаменатель WB-шного `cr` — **клики, а не корзины**, поэтому поле названо `cr_orders_per_click_pct`. ⚠️ Воронка **не монотонна**, и универсальное правило `views ≥ clicks ≥ atbs ≥ orders` не навязывается: `atbs > clicks` в 1 974 строках, `orders > atbs` в 366, `ctr` доходит до 300 % — следствие окна атрибуции WB, а не порча данных.

**Атрибуция raw и dedup разделены именами.** Дедуп определён внутри кампании (алгоритм дословно повторяет `sp_bootstrap_facts §1.6`), поэтому суммирование оценки по `nm` до кампании детерминировано и владельца атрибуции не выдумывает. Поля `ads_revenue_dedup_estimate_rub` и `ad_orders_dedup_estimate` названы оценками; поля с именем просто `revenue` в слое нет.

**Конфигурация приклеена as-of**, наивного равенства дат нет: последний снимок с `snapshot_date ≤ day`. Fan-out невозможен — кампанийные поля константны внутри `(snapshot_date, advert_id)`, проверено, 0 пар с расхождением. 🔴 Разрыв 13–21.07 не интерполируется молча: перенос вперёд **виден** в `config_age_days` (максимум ровно 9 — длина разрыва) и `config_is_same_day`. Для 2 553 строк за 89 суток до первого снимка конфигурация остаётся NULL — честное «неизвестно».

**Сверка — дельта 0 во всех окнах.** 8 метрик × 4 окна (вся история / 90 / 28 / 7 суток) против `V_ADV_CAMPAIGN_STATS` совпали точно. Кампанийный расход против биллинга кабинета пересчитан и воспроизводит ADS-0: **1,0239 / 1,0148 / 1,0030** по периодам апр–май / июн–июл / авг–сен. Равенство не навязывается — у источников разный момент учёта.

**Качество.** 3 334 строки = 3 334 уникальных ключа `day × advert_id` = ожиданию из источника; дублей 0, NULL в ключе 0, отрицательных счётчиков 0, fan-out от join конфигурации нет.

**Downstream-регрессия чистая.** `FACT_ADS_SKU_DAILY` не менялся (5 870 строк, 543 817,49 ₽, 2 437 заказов — как в базе ADS-0). Все семь вью Ads-4 выполняются, fan-out нет. Metabase не трогался.

**`V_ADVERTISING_RECONCILIATION_DAILY` не чинился** и в приёмке не участвует: суточное равенство атрибуции и недельно-пакетного биллинга там невалидно по построению. Остаётся BL-2.

**Файлы.** `sql/ads/ads3_campaign_performance.sql`, `docs/ADS3_CAMPAIGN_PERFORMANCE_2026-09-06.md`, `sql/ads/ads2_campaign_config_snapshot.sql` (исправление §0.2, коммит `dc8f356`).

### 2026-09-06 — Stage ADS-2: история конфигурации кампаний WB и кампанийных ставок

**Что построено.** `wb_raw.V_ADV_CAMPAIGN_CONFIG_SNAPSHOT` — read-model поверх `RAW_WB_ADV_CAMPAIGNS.raw_json`, извлекающий конфигурацию кампаний и **кампанийные ставки на размещение**, которые с 11.07.2026 копились в JSON и не были извлечены ни в одну колонку. Плюс детерминированный суточный срез `V_ADV_CAMPAIGN_CONFIG_DAILY`. Дашбордов, Decision Engine и API-writes нет — этап только про историю конфигурации.

**Форма JSON разобрана по факту, а не по документации.** Все 18 путей присутствуют в 100 % из 22 291 строки. Домены: `status ∈ {7,9,11}`, `bid_type ∈ {manual,unified}`, `payment_type ∈ {cpc,cpm}`, `currency = RUB`, `timestamps.*` парсятся на 100 %. 🔴 `campaign_type` в `raw_json` ОТСУТСТВУЕТ — единственный источник — плоская колонка `type` (всегда `'9'`). 🔴 Плоские колонки `payment_type`, `name`, `campName`, `nm_ids` пусты во всех 22 291 строке, использовать их нельзя.

🔴 **Гипотеза грейна из ADS-0 отвергнута данными.** Предлагалось `snapshot_date × advert_id × nm_id`. Замер: `(load_ts, advert_id)` даёт 22 291 уникальный ключ = числу строк, а `(date, advert_id)` — только 21 011, то есть суточная свёртка **потеряла бы 1 280 строк**. 1 280 пар «сутки × кампания» имеют по 2 снимка, и **22 пары несут РАЗНУЮ конфигурацию внутри одних суток** (преимущественно смена `status` 9↔11). Принят грейн `snapshot_ts × advert_id × nm_index`; суточная свёртка вынесена в отдельную вью с явным правилом «последний снимок суток» и предупреждением в описании, что внутридневные состояния там теряются по построению.

**NULL-семантика — три разных состояния, zero-fill нигде.** `nm_settings` приходит JSON null у **11 752 строк (52,7 %, 226 кампаний)** — у кампании нет пономенклатурной настройки, и тогда `nm_id`, обе ставки и `subject` = NULL. Где настройка есть (10 539 элементов), обе ставки присутствуют всегда и не бывают NULL, а ноль — **реальное значение WB**: `search=0` в 208 элементах, `recommendations=0` в 2 520. NULL и 0 означают разное.

**Enum не выдумывались.** `status_raw` остаётся `{7,9,11}` с пометкой UNPROVEN, `campaign_type_raw` = `'9'` — UNPROVEN. `appType` в этом слое не участвует.

**Кампанийные ставки строго отделены от ставок по запросам.** `RAW_WB_ADV_QUERY_BIDS` — другая сущность: ставка на поисковый запрос, грейн `snapshot_date × advert × nm × norm_query`, история только с 14.08.2026, 17 кампаний `manual`+`cpm`. Здесь — ставка на размещение (search/recommendations), 430 кампаний, история с 11.07. Слои не объединяются.

**Покрытие.** 2026-07-11 … 2026-09-06, **49 суток из 58 календарных**, 430 кампаний, 21 nm_id, 22 291 снимок, 21 011 строк суточной вью. 🔴 Разрыв **13–21.07.2026 (9 суток) сохранён видимым** — интерполяция и backfill не выполнялись.

**Слой действительно видит изменения ставок.** На грейне `advert × nm × placement`: 408 комбинаций, **382 (93,6 %) не менялись**, **26 (6,4 %) менялись**, всего 96 изменений, максимум 8 на комбинацию, с 22.07 по 03.09. Пример: `37727911 / 535581675 / search` — 52500 → 53000 → 54500 → 55500 → 56500 → 54000 → 69500 копеек. ⚠️ Эти 96 изменений несопоставимы с 9 изменениями из query-bids: другая сущность, другой грейн, другая история.

**Качество данных — 12 проверок, все чистые.** Строк вью = строк RAW (22 291) — ни потерь, ни fan-out; уникальность грейна 22 291, дублей 0; `advert_id`/`snapshot_ts` без NULL; отрицательных ставок 0; конверсия `kopecks/100` — 0 расхождений по обоим полям; строк с `nm_settings_count > 1` — 0 (максимум 1); `settings_updated_at` не распарсился 0 раз; повторный запуск обеих вью даёт идентичные хеши. Fan-out невозможен по построению: `LEFT JOIN UNNEST` по массиву длины ≤ 1, причём `LEFT` обязателен — иначе 11 752 снимка кампаний без пономенклатурной настройки исчезли бы из истории.

**Файлы.** `sql/ads/ads2_campaign_config_snapshot.sql`, `docs/ADS2_CAMPAIGN_CONFIG_SNAPSHOT_2026-09-06.md`.

### 2026-09-06 — Stage ADS-1B FINAL: детектор здоровья включён в production и доказан автономно

**Что сделано.** Инфраструктура ADS-1B развёрнута штатным CI-путём (workflow `infra`, `action=apply`, WIF + `TERRAFORM_APPLY_SA`), `wb-ops-health-prod` работает по расписанию, автономное исполнение доказано цепочкой Scheduler → BigQuery → процедура → `OPS_HEALTH_STATE`. Ручной `CALL` в качестве приёмки не использовался.

**Перед apply устранён чужой дрейф — три атомарных коммита по классам дефектов.** Authoritative CI-план до этого показывал `6 to add, 5 to change, 0 to destroy`, и пять изменений к ADS-1B не относились. `terraform apply` работает по всей конфигурации, поэтому включение детектора протащило бы их с собой.

🔴 **`warehouse_code` (`786c84d`) — колонка чуть не была удалена.** План предлагал выпилить её из `RAW_WB_STOCKS__CR`. Доказано данными до правки: 272 строки из 4 676 (5,82 %) её несут, и у **всех 272** `warehouse_id IS NULL` — после того как 16.08.2026 WB обезличил склад отгрузки, код остаётся **единственным** идентификатором склада. Это ключ грейна (`warehouse_key = COALESCE(NULLIF(warehouse_code,''), CAST(warehouse_id AS STRING))`), потребляемый `pr_mart1_facts.sql`, `pr_mart1_validation.sql`, `cloud/src/loaders/stocks/{normalize,bq}.ts` и `WbStocks*.gs`. Колонка back-портирована в `bigquery.tf` последней — под ordinal 18 прода. Побочно доказано, что `INTEGER→INT64` и `BOOLEAN→BOOL` не были дрейфом: после добавления одной колонки весь diff по ресурсу исчез, включая типы.

🔴 **`seller_info` (`a9ca841`) — production чуть не откатили.** `ozon-runtime-daily` работает с сущностью `seller_info` и образом `sha256:14f8a4c8` со Stage 3.4D.3, но эта правка жила только в рабочем дереве; на `main` её не было, и terraform планировал убрать сущность. Значения сверены с живым job'ом и back-портированы. Закоммичен **только** `infra/terraform/ozon_ingestion.tf`; `pipelines/ozon/runtime/entities.py` и 20 untracked Ozon-файлов не тронуты — они принадлежат владельцу Ozon-этапа. Ничего в проде от этого коммита не меняется: это фиксация уже развёрнутого поведения.

**`client` / `client_version` (`4683239`).** Вечный diff на четырёх Cloud Run job'ах. `terraform providers schema` показал: оба поля `optional`, НЕ `computed`, описание «Arbitrary identifier/version for the API client» — отметка о том, каким инструментом последний раз писали ресурс, а не конфигурация job'а. Владеть ими Terraform осмысленно не может: любое записанное значение было бы неправдой, зануление стирает происхождение без выгоды, а хардкод `568.0.0`/`577.0.0` был бы подгонкой под вывод. Решение — `ignore_changes` на двух дрейфующих блоках; `wb_stocks_prod` и `wb_mart_prod` не тронуты, у них diff'а нет.

После разведения CI-план дал ровно **`6 to add, 0 to change, 0 to destroy`**.

🔴 **Первый apply упал, и это вскрыло пробел в собственной декларации ADS-1B (`7cf07e5`).** Прогон `34048893917`: пять ресурсов создались, `wb-ops-health-prod` упал с `403 iam.serviceAccounts.actAs` на `sa-ops-health`. Cloud Scheduler требует у создающего принципала `actAs` на SA из `oauth_token`; в проекте это решает карта `local.terraform_actas_targets` в `iam.tf`, и `sa-ops-health` в ней не было. Добавлен туда же — паттерн проекта сохранён, отдельного биндинга не заводилось. Плюс явный `depends_on`: ссылочной связи между биндингом и scheduler'ом нет, Terraform был вправе создавать их параллельно, и scheduler проигрывал гонку. Повторный прогон `34049039880` — `Apply complete! Resources: 2 added, 0 changed, 0 destroyed`.

**Production state.** `wb-ops-health-prod`, `europe-west1`, **ENABLED**, `paused=false`, `0 */3 * * *` `Europe/Moscow`, retry 1, deadline 320s, identity `sa-ops-health`, target `POST bigquery.googleapis.com/.../jobs` → ``CALL `wb_ops.sp_evaluate_pipeline_health`()``. Декларация и production совпадают.

**Доказательство автономного исполнения** (штатный `Run now`, инициатор — Scheduler): `lastAttemptTime 2026-09-06T17:36:59.651998Z`, `status.code` пуст → через 87 мс BigQuery job `job_QIVWa1UEe6OW8uqyjg--UQgMzsco` принципалом `sa-ops-health`, SCRIPT, DONE, 17:36:59.775 → 17:37:29.250 (29 475 мс), плюс 8 дочерних job'ов тем же принципалом (`_res`, `_prev`, `_eval`, INSERT `OPS_HEALTH_STATE`, MERGE и UPDATE `OPS_INCIDENT`, INSERT `OPS_ALERT_EVENT`) — все DONE. `OPS_HEALTH_STATE` обновлён семью строками с `check_ts 17:36:59.879`. Значения пересчитаны, а не переписаны: H3 14,5→15,4 ч, H4 11,5→12,4 ч.

**Идемпотентность на втором штатном прогоне** (`17:38:14.287206Z`, job `job_ovHH2KJrcUq1i0xjN5lKJgjAAtT_`, DONE): 3 прогона → 21 снимок (3 × 7), дублей `(scope, scope_id, check_ts)` — **0**, переходов после bootstrap — **0**, инцидентов **0**, alert-событий **0**. Шторма нет.

**Текущее здоровье:** 7 проверок, все `HEALTHY`, unhealthy 0, активных инцидентов 0, алертов 0. Реальных проблем в проде не возникло — подавлять было нечего.

**Fail-open подтверждён фактически, а не декларативно:** на `wb_ops`/детектор не ссылается ни одна из 2 процедур `wb_mart`, ни одна из 25 вью `wb_mart`, ни одна из 24 вью `wb_raw`, ни один файл `cloud/src`, `apps-script`, `pipelines`. Детектор ссылается на конвейеры 9 раз — направление `detector → pipelines`, как и требуется.

**Backlog.** BL-12 **ЗАКРЫТ**. Остаются OPEN и в ADS-1B не реализовывались: BL-10 (доставка алертов; сначала исследовать существующий `evetis_communications`, параллельную систему не создавать), BL-11 (`recovery_deadline_ts` / `CLOSED_UNRECOVERABLE`), BL-13 (внешний watchdog: H0 внутри детектора не заметит, что детектор вообще перестал запускаться), BL-8/BL-9 (parity-гейт только у `pr_mart2a`; таблицы `wb_ops` создаются вне репозитория).

**Файлы.** `infra/terraform/{bigquery,ozon_ingestion,cloud_run_jobs,iam,ops_health}.tf`, `docs/ADS1B_HEALTH_DETECTOR_2026-09-06.md`.

### 2026-09-06 — Stage ADS-1B: детектор здоровья конвейеров WB (объекты развёрнуты, автозапуск ждёт решения)

**Зачем.** Инцидент ADS-1A прожил незамеченным трое суток: витрина падала 15 раз подряд, а `wb_ops` — реестр из 14 конвейеров с SLA — стоял с пустыми `OPS_HEALTH_STATE`, `OPS_ALERT_EVENT`, `OPS_INCIDENT`. Реестр был, детектора не было.

🔴 **Отдельная находка forensic-этапа: весь датасет `wb_ops` не имел ни строки в репозитории** — ни DDL, ни дизайна, ни доменов значений. Тот же класс дефекта, что Stage 1.6 нашёл в `sp_build_mart_sku_daily`, а ADS-1A — в `REF_COST_MAP`. Схема Stage 3.1A задавала структуру и намерение (в `OPTIONS.description`), но не задавала значения: что такое `health_status`, какие бывают `reason_code`, `alert_type`, `state`, как строятся `condition_fingerprint` и `incident_id`. Всё это заведено здесь и зафиксировано как НОВЫЙ контракт, а не как «использование существующего». Таблицы Stage 3.1A вынесены в `sql/ops/ads1b_health_detector.sql` §0 как as-is снимок (BL-9).

**Что построено.** Две процедуры и две вью. `sp_evaluate_pipeline_health()` вычисляет проверки по живым данным, пороги берёт из `OPS_PIPELINE_REGISTRY`, а не из констант. `sp_ops_apply_health(results, ts)` — чистое применение переходов состояния; разделение сделано не для красоты, а чтобы прогонять детерминированный lifecycle-тест на изолированном scope, не трогая production. Плюс dashboard-ready `V_OPS_CURRENT_HEALTH` и `V_OPS_ACTIVE_INCIDENTS`. Карточек Metabase не создавалось.

**Семь проверок.** H1 повторный отказ витрины (CRITICAL) · H2 отставание витрины от последней закрытой даты, допуск 2 суток из реестра (CRITICAL) · H3 свежесть рекламной загрузки, 36 ч из реестра (HIGH) · H4 пропущенный невосстановимый снимок ставок (HIGH) · H5 деградация `coverage_ratio` (MEDIUM) · H6 денежные пары вне `REF_COST_MAP` (HIGH, прямой урок ADS-1A: ловит причину ДО падения витрины) · H0 отметка прогона самого детектора.

🔴 **H1 отличается от буквальной формулировки ТЗ, и это выяснилось на практике.** Правило «≥2 ERROR на один `target_date` без последующего COMPLETE» по всей истории даёт вечное срабатывание: `target_date` 02–04.09 никогда не получат COMPLETE, потому что процедура делает полную пересборку и конвейер уходит на новый `target_date`. Данные за те сутки при этом восстановлены. Первый bootstrap с буквальным правилом дал `UNHEALTHY` на заведомо здоровом проде; ложное срабатывание снято, состояние переинициализировано начисто. Итоговое правило берёт последний по времени `target_date` и считает ERROR в сегменте после последнего COMPLETE. **Раннее обнаружение не потеряно:** replay даёт то же срабатывание.

🔴 **H5 не использует `query_spend / total_ad_spend`** — по находке B-2 из ADS-0 query-разбивка покрывает лишь ~35 % бюджета, это свойство API WB. Используется `coverage_ratio` (покрытие scope query-источника). Порог 0,90 обоснован статистикой: 143 суток, min 0,8211 · p05 0,9353 · median 1,0110 · max 2,6433; ниже 0,90 — 4 суток (2,8 %), ниже 0,80 — ноль. Сутки с нулевым биллингом (`NULL` ratio, знаменателя нет) в проверку не входят.

**Исторический replay — обязательный acceptance test.** Read-only по фактическим `MART_RUNS`, исторические ops-таблицы не менялись. **H1 стал бы истинным 2026-09-03 06:04 UTC (09:04 МСК)** — на втором подряд отказе, `target_date=2026-09-02`, severity CRITICAL. Фактически отказ обнаружен 06.09 около 14:42 МСК побочно, при работе над Ozon. Разница — **77,6 часа**, то есть трое суток. H2 сработал бы 05.09 (lag=3 при допуске 2), на 35,7 ч раньше.

**Тест жизненного цикла** на изолированном scope `TEST_LIFECYCLE`: HEALTHY → UNHEALTHY → UNHEALTHY → UNHEALTHY → RECOVERY → повторный RECOVERY. Результат: **1 инцидент** (`observation_count=3`, закрыт с `closure_reason=CONDITION_CLEARED`) и ровно **2 alert-события** — `OPEN` и `RECOVERY`. Три подряд `UNHEALTHY` не породили ни второго инцидента, ни шторма; повторный recovery не создал дубля и не переоткрыл инцидент. Идемпотентность обеспечена детерминированным `alert_event_id = <incident_id>|<alert_type>`. Фикстура удалена после снятия доказательств.

**Bootstrap production:** 7 проверок, все `HEALTHY`, 0 инцидентов, 0 alert-событий. Ложных исторических инцидентов не создано.

🔴 **Доставка алертов НЕ реализована, и это видно в данных, а не спрятано.** Схема предполагает доставщика (`channel`, `recipient_mask`, `sent_at`, AT_LEAST_ONCE), но построение доставки прямо исключено из периметра ADS-1B. События пишутся как `state='RECORDED'`, `channel='NONE'`, `recipient_mask='n/a'` — честное «событие зафиксировано, никому не отправлено». Пока алерт это запись в таблице, а не оповещение. Выбор канала и получателя — решение владельца (BL-10). `CLOSED_UNRECOVERABLE` тоже не реализован: он требует политики `recovery_deadline_ts`, а назначать срок наугад для невосстановимых снимков ставок нельзя (BL-11).

🔴 **Автозапуска нет.** `infra/terraform/ops_health.tf` написан и проходит `terraform validate` (Success) и `terraform fmt`, но **`terraform apply` не выполнялся**: это изменение инфраструктуры — новый service account `sa-ops-health` и четыре IAM-биндинга. Создавать их мимо terraform означало бы повторить ровно тот дефект, который чинили в ADS-1A. Механизм выбран штатный: Cloud Scheduler → BigQuery `jobs.insert`, тот же resource и паттерн, что у `wb-mart-prod`, без контейнера и Cloud Run job. Каденс `0 */3 * * *` Europe/Moscow обоснован самым коротким SLA реестра (`orders` = 180 мин). BigQuery scheduled query отвергнут как новый для проекта механизм; встраивание в `wb-mart-prod` отвергнуто как нарушающее fail-open. До apply детектор запускается вручную (BL-12).

**Fail-open.** Детектор не вызывается ни из одного конвейера и не может их заблокировать: отдельный job, отдельный SA, отдельная процедура. Обратное тоже верно — отказ витрины не мешает детектору о ней сообщить.

**Чего этап не делает.** Campaign config extraction, bids mart, advertising dashboard, Decision Engine, Metabase advertising cards, organic rank, BL-8, автоуправление ставками, API writes.

**Файлы.** `sql/ops/ads1b_health_detector.sql`, `infra/terraform/ops_health.tf`, `docs/ADS1B_HEALTH_DETECTOR_2026-09-06.md`, `docs/ops/INCIDENT_2026-09-06_WB_MART_FAILURE.md` (диагностический артефакт, написан при работе над Ozon до ADS-1A).

### 2026-09-06 — Stage ADS-1A: восстановление MART_SKU_DAILY, классификация переименованных операций WB и разбор инцидента stale-seed

**Что обнаружено.** `MART_SKU_DAILY` не собиралась с 02.09.2026 — 22 прогона подряд ERROR на fail-closed гейте `sp_build_mart_sku_daily:101` «unknown money-pair». Причина: WB **переименовал две операции** финансового отчёта с 01.09.2026 — «Логистика» → «**Доставка**» (`logistics_amount`) и «Возмещение издержек по перевозке/по складским операциям с товаром» → «**Возмещение издержек по перемещению и операционной обработке товара**» (`commission_amount`).

**Семантика доказана до изменения mapping, а не после.** Чистая посуточная передача эстафеты без единого дня пересечения: старые имена присутствуют 92/92 суток 01.06–31.08 и исчезают 01.09, новые появляются 01.09 и присутствуют 5/5 суток. Тождественны amount_field, полярность знака (0 отрицательных строк из 85 у «Доставки», 0 положительных из 125 у возмещения), привязка к SKU (125/125 matched) и — главное — непрерывность величин через границу: логистика на строку 52,41–66,50 ₽ до и 53,01–70,39 ₽ после; отношение возмещение/логистика 0,065–0,103 внутри исторического диапазона 0,014–0,199. Ступени нет ни в одном ряду. Внешнее подтверждение: оферта WB от 01.09.2026, п. 13.1.4 — услуга переименована из «организации доставки» в «доставку».

🔴 **Отрицательная сумма в `commission_amount` НЕ названа вознаграждением маркетплейса.** Классифицирован экономический смысл операции: `CREDIT` / `reimbursement_logistics` — это возмещение издержек продавца. Обе категории **переиспользованы существующие**, новые не заводились: `dashboard_contract_v2 §fin_long_day` уже разносит `reimbursement_logistics` отдельной строкой, а в `logistics_cost_positive` витрины попадают только `logistics` и `wb_reward` — новое имя категории увело бы «Доставку» из контрибуции SKU, а возмещение — в остаточную корзину «Прочие расходы WB». Старые пары не удалены: они несут историю по 31.08. Новые пары не имеют ни одной строки до 01.09 (`rows_before_sep = 0`), поэтому историческая семантика не может измениться по построению.

🔴 **ИНЦИДЕНТ: stale-seed regression.** При применении был выполнен authoritative seed `sql/mart/pr_mart2a_finance_longform.sql`. Файл оказался **старше production**: Stage 1.5 (26.08.2026) правил `REF_COST_MAP` **прямым UPDATE** четырёх знакопеременных пар и в seed **не вернулся**. Прогон откатил их в дофиксовое `COST`/`ABS`. Тот же класс дефекта Stage 1.6 уже находил в `sp_build_mart_sku_daily` — но для REF расхождение замечено не было. Ни один гейт seed'а этого не ловил: §2 и §5 проверяют seed на внутреннюю согласованность и **ни один не сравнивал seed с тем, что уже живёт в production**.

**Что остановило.** Guard `fix #5` в `sp_build_mart_sku_daily:112` (запрет знакопеременной пары в ветке COST/CREDIT) — секция `§pre`, до `_MART_BOOTSTRAP_LOCK` и до любой записи. Витрина на испорченной карте **не пересобралась**. Потенциальное искажение, если бы гейта не было: Продажа/`commission_amount` 2 231 127,66 ₽ · Удержание/`deduction` 307 917,84 ₽ · Пересчет платной приемки 4 000,00 ₽ · Штраф 548,00 ₽. Фактический ущерб ограничен ~20 минутами между публикацией и repair: вью считает `cost_amount_positive` на лету, поэтому Metabase Executive в этом окне показывал дофиксовые величины (удержания 79 168,68 вместо 33 312,68). `MART_SKU_DAILY`, `FACT_*` и RAW не пострадали.

**Восстановление и синхронизация.** `sql/mart/ads1a_ref_cost_map_repair_2026-09-06.sql` — тот же UPDATE четырёх строк, что делал Stage 1.5, плюс шесть ASSERT приёмки; идемпотентен (предикат `economic_direction = 'COST'`, повторный запуск ловит 0 строк). Stage 1.5 back-портирован в seed. Программное сравнение по ключу `op_key|amount_field|direction|category|sign`: 21/21, `seed_only = 0`, `prod_only = 0` — **PARITY PASS**.

**Новый гейт §4b SOURCE-OF-TRUTH PARITY.** В seed добавлено fail-closed сравнение семантического множества действующего production с тем, что собирается опубликовать `__BUILD`, **до** публикации. Именно он поймал бы этот инцидент. Логика проверена read-only на проде (prod_only=0, seed_only=0). Обходить гейт правкой ASSERT запрещено; при намеренном удалении пары — сначала удалить из production с обоснованием, потом прогонять seed.

**Восстановление витрины — штатным pipeline.** Cloud Run job `wb-mart-prod` → `sp_bootstrap_facts` → `sp_build_mart_sku_daily(2026-09-05)`. Ручных INSERT/UPDATE в MART не было, ASSERT не обходились, guard не отключался, процедура не менялась. `target_date` = D−1 МСК = 2026-09-05 — фактическая последняя закрытая дата. Прогон `wb-mart-prod-gvvj4` = **COMPLETE**, восстановлены 02–05.09 (по 25 строк / 25 SKU в сутки), разрывов нет, оба лока свободны.

**Рекламная сверка — главный acceptance test.** `V_ADS_FUNNEL_SKU_28D.mart_ad_spend_rub` против `FACT_ADS_SKU_DAILY`, одно и то же окно 09.08–05.09, `as_of_date = 2026-09-05`: MART **30 077,94 → 36 316,44 ₽**, FACT 36 320,73 ₽ (не менялся), gap **6 242,79 → 4,29 ₽**, **17,19 % → 0,012 %**. Остаток 4,29 ₽ разложен полностью: подельная сверка даёт **Δ = 0,00 ₽ по каждому из 16 SKU с расходом**, а расхождение — исключительно scope вью (`q LEFT JOIN m` по воронке поисковых запросов): три SKU имели расход, но ни одной строки `normquery/stats` в окне — EVT-SET-MOIST-TONIC-SERUM 3,28 + EVT-SET-TON-CREAM-MOIST 0,78 + EVT-SET-SER-CREAM-ACNE 0,23. 36 316,44 + 4,29 = 36 320,73 до копейки.

**Регрессия — чисто.** Пять контрольных величин Stage 1.5 за 27.07–16.08 совпали до копейки: удержания 33 312,68 · wb_reward 42 584,09 · логистика 29 605,33 · хранение 8 905,24 · штрафы 6 320,00. Структурно: 7 627 → 7 727 строк (+100 = 4 суток × 25 SKU), уникальных ключей = строк (дублей 0), NULL в `day`/`nm_id` = 0, разрывов дат нет. `other_sku_rub` и `other_account_rub` = **0,00 ₽** на обоих окнах — новые операции в остаточные корзины не попали; контрольные агрегаты окна Stage 1.5 сошлись (`account_level_total` 47 895,51 · `finance_long_total` 124 915,91 · `mart_carried` 72 189,42).

⚠️ **Единственное изменение истории объяснено и к REF отношения не имеет.** За day ≤ 31.08 сдвинулись только заказы: `orders_qty` 4 096 → 4 101 (+5), `orders_rub` 3 472 835,65 → 3 477 332,16 (+4 496,51). Выкупы, сбор маркетплейса, wb_reward, логистика, реклама, обе контрибуции и «к перечислению» — без изменений. Причина: `sp_bootstrap_facts` пересобирает `FACT_ORDERS` из живого инкрементального RAW, и с 02.09 04:04 UTC пришло 11 поздних строк за 18–31.08 — 8 новых незаотменённых (+6 496,51 ₽) и 3 перевода ранее известных заказов в отменённые (−2 000,00 ₽); каждый из трёх `srid` присутствовал в RAW до последней сборки как `is_cancel=false`, то есть это флип. `8 − 3 = 5` и `6 496,51 − 2 000,00 = 4 496,51` воспроизводят дельту точно.

**Dashboard smoke test — PASS.** Одиннадцать `V_DASH_*` / `V_ADS_*` / COGS-вью выполняются; грейн без fan-out (`V_DASH_KPI_DAILY` 732 строки = 732 суток, `V_DASH_SKU_DAILY` 7 727 = ключей); NULL в ключевых KPI на восстановленных сутках 0; восстановленный рекламный хвост 6 238,50 ₽ виден. Dashboards и карточки Metabase **не менялись**.

**Чего этап не делает.** ADS-1B, `V_ADV_CAMPAIGN_CONFIG_SNAPSHOT`, расширение campaign FACT, Decision Engine, Metabase Advertising dashboards, `target_ad_drr`, organic-position, изменение ставок, API writes, изменения scheduler и процедур.

**Backlog ADS-0 сохранён** (8 пунктов, включая новый BL-8: parity-гейт добавлен только в `pr_mart2a`, остальные seed/DDL-скрипты `sql/` такой защиты не имеют — severity HIGH, целевой Stage ADS-10). См. `docs/ADS1A_MART_RECOVERY_2026-09-06.md` §11.

**Файлы.** `docs/ADS_STAGE0_FORENSIC_AUDIT_2026-09-06.md`, `docs/ADS1A_MART_RECOVERY_2026-09-06.md`, `sql/mart/pr_mart2a_finance_longform.sql`, `sql/mart/ads1a_ref_cost_map_repair_2026-09-06.sql`.

### 2026-08-28 — Stage 3.1H-POLISH: финальный управленческий UX Executive (BigQuery DDL = 0, экран заморожен)

**Зачем.** После Stage 3.1H Executive стал корректным и компактным, но владелец за 10–15 секунд всё ещё не мог ответить на два вопроса: «как изменились показатели к сопоставимому периоду» и «почему из 363 159 ₽ выручки осталось 93 151 ₽». Первое отсутствовало вовсе, второе объяснялось только waterfall'ом далеко внизу экрана. Этот этап — финальная UX-доводка перед переходом к Advertising Analytics.

🔴 **BigQuery DDL = 0.** Измерено до и после: `wb_mart` = 42, `wb_raw` = 56, `evetis_ref` = 4. Новых dashboard-facing VIEW не потребовалось — всё нужное уже существовало в слое. Классификатор Stage 3.1F, формула выплаты Stage 3.1G, Product COGS resolver, COGS history, нормализация финансов, семантика seller-base выручки и attributed-рекламы, базы дат operational/settlement, bundle resolver и return reversal — не менялись. Числовая регрессия по 17 контрольным величинам: расхождений **ноль**.

**Gate A — PASS. Механизм сравнения переиспользован, а не изобретён.** Сопоставимый предыдущий период уже был реализован в Stage 2 карточкой 68 «Сравнение с предыдущим периодом (SKU)»; её контракт взят как есть: границы текущего окна из плотного календаря `V_DASH_KPI_DAILY`, предыдущее окно той же длины непосредственно перед текущим (`[d1 − len; d1 − 1]`), покрытие считается отдельно для каждого окна по маске конкретной метрики, при неравном покрытии сравнение не строится вовсе. Даты нигде не захардкожены — всё вычисляется от фильтра дашборда. Второго, несовместимого механизма не создано.

**Контроль Gate A: 27.07–23.08.2026 против 29.06–26.07.2026, покрытие 28/28 суток в обоих окнах по всем маскам.** Заказы 586 ← 638 (−52, −8,15 %) · отменено 56 ← 73 (−17, −23,29 %) · выкуплено 513 ← 581 (−68, −11,70 %) · выручка по цене продавца 363 159,18 ← 547 718,93 (−184 559,75, −33,70 %) · attributed реклама 50 194,07 ← 123 267,84 (−73 073,77, −59,28 %) · результат до себестоимости 93 150,86 ← 162 602,03 (−69 451,17, −42,71 %) · рентабельность до 25,65 % ← 29,69 % (−4,04 п.п.) · результат после себестоимости −26 183,14 ← **+20 174,03** · рентабельность после −7,21 % ← +3,68 % (−10,89 п.п.).

🔴 **Процент показывается только там, где метрика не может пересечь ноль** — и это реализовано ПО ПОСТРОЕНИЮ, а не заплаткой на одно окно. Счётчики, выручка и реклама неотрицательны, для них smartscalar показывает %. Карточка результата до себестоимости выводит предыдущую точку только при совпадении знака, а изменение результата ПОСЛЕ себестоимости показано отдельной карточкой **в рублях** (−46 357 ₽). На контрольном окне это ровно тот случай: предыдущий период был прибыльным (+20 174,03), текущий убыточен (−26 183,14), и относительное изменение дало бы бессмысленные −229 %. Ratio сравниваются в процентных пунктах, считаются как ratio-of-sums на одинаковой маске eligibility; `AVG(суточный ratio)` не используется нигде. Полный период с неполным не сравнивается: при неравном покрытии предыдущая точка не выводится и Δ отсутствует.

🔴 **«Прочие расходы WB, нетто» — агрегат ДОКАЗАН, а не принят на веру.** Владелец прямо оговорил: объединять мелкие статьи можно только после доказательства, что это не ломает семантику. Величина определена как ОСТАТОК по построению — `выручка − результат до себестоимости − вознаграждение WB − реклама − логистика − хранение`, — поэтому новая категория удержаний у WB не может потеряться: всё неназванное автоматически попадает в остаток. Сверка остатка с явным перечислением статей (штрафы + транзит + минимальный платёж + утилизация + приёмка + прочие/неопознанные удержания + возмещения + баллы за отзывы) проведена на **пяти окнах**: 27.07–23.08 (7 608,89), 29.06–26.07 (−15 317,49), 01–26.08 (9 912,97), 01–30.06 (8 209,97), 01–31.05 (21 548,94) — расхождение **0,000000** везде. Величина НЕТТО и может быть отрицательной: в окне 29.06–26.07.2026 кредиты WB превысили мелкие удержания (внутри `unclassified_deduction_rub` = −15 079,20), поэтому в названии стоит «нетто», а отрицательное значение означает чистый кредит, а не ошибку. В остаток по построению не могут попасть себестоимость товара (остаток считается до неё), разовая компенсация форс-мажор (Stage 3.1F OPTION B), рекламный биллинг WB, фулфилмент, OPEX и налоги.

**Новый первый экран.** Высота 51 → 55 строк, dashcards 30 → 37 — рост целиком оплачен новым блоком расходов и сравнениями, при этом до прокрутки теперь видны актуальность данных, вся операционная активность, вся экономика периода и начало расходов. Экономика читается колонками: под каждым результатом стоит ЕГО рентабельность (93 151 над 25,65 %, −26 183 над −7,21 %), себестоимость товара стоит в колонке результата до себестоимости — той величины, из которой вычитается. Иерархия задана размером карточки штатно: LARGE `size_y = 4` (выручка, оба результата), MEDIUM `size_y = 3` (счётчики, расчёты с WB, полоса расходов), SECONDARY `size_y = 2` (рентабельности, Product COGS, buyer-paid, дельты, контроль).

**Новый блок «Основные расходы периода — куда ушли деньги»** объясняет переход 363 159 → 93 151 без прокрутки до моста: удержано WB из цены **164 684** · реклама **50 194** (ДРР 13,8 % рядом) · логистика **37 529** · хранение **9 992** · прочие расходы WB нетто **7 609**. Все компоненты берутся на сутках `period_result_eligible` — той же маске, на которой считается результат, поэтому полоса сходится с мостом и со scalar-карточкой на любом окне, а не только на контрольном.

**Мост упрощён до управленческого:** 12 шагов → 7 + итог. Выручка 363 159,18 → удержано WB −164 683,60 → реклама −50 194,07 → логистика −37 529,30 → хранение −9 992,46 → прочие расходы WB −7 608,89 = **93 150,86** → себестоимость −119 334,00 = **−26 183,14**. Сходится к копейке, `ABS` не применяется, знаки источника сохранены, кредиты WB двигают мост вверх. Разовой компенсации форс-мажор и рекламного биллинга в мосте нет — они показаны отдельными карточками и вторым расходом не являются.

**Контроль рекламы** переведён из таблицы со скроллбаром в три компактные карточки: распределено на SKU **50 194** · биллинг WB **52 838** · нераспределено **2 644** (существующее поле `ad_spend_unallocated_rub`, знак источника сохранён, `ABS` не применён). «Распределено на SKU» — тот же card 46, что и в полосе расходов, вторым dashcard: дубликата карточки не создано. Карточка биллинга уменьшена до `size_y = 2`, чтобы 52 838 ₽ не выглядели крупнее операционного расхода 50 194 ₽. Карточка форс-мажора переименована в **«Разовая компенсация WB»**, 20 000 ₽, вне операционного результата.

**Таблица товаров** получила управленческий порядок колонок (Товар · Выкупы · Выручка ₽ с mini-bar · Реклама ₽ · ДРР · Доход до себест. ₽ · Доходность % · Заказы · Отменено) и закреплённые ширины: все семь приоритетных колонок видны **без горизонтальной прокрутки**, правее остаются только операционные «Заказы» и «Отменено». Подсветка: отрицательный доход и доходность — красным (ловит реальный случай Крем Амбра −969,13 ₽), ДРР ≥ 30 % — оранжевым (Тоник АКНЕ 36,9 %). SQL и экономика таблицы не менялись. 🔴 Колонка сознательно НЕ переименована в «Результат до себестоимости», как предлагалось: на уровне SKU в неё не входят расходы кабинета (хранение, штрафы, удержания) — источник не даёт их связки с товаром, и такое название создало бы ложную сопоставимость с одноимённой карточкой блока экономики, к сумме этой колонки не сводящейся.

**Семантическая окраска изменений** сделана штатным `scalar.switch_positive_negative`, без misleading color: для «Отменено» и «Реклама» снижение окрашено зелёным (падение отмен и падение расхода — это хорошо), для результатов и объёмов зелёным окрашен рост.

**Контроль 27.07–23.08.2026 — без изменений:** 586 / 56 / 513, возвраты 0 · выручка **363 159,18** · оплачено покупателями **287 184,29** · реклама **50 194,07** · ДРР **13,8 %** · результат до себестоимости **93 150,86** (**25,65 %**) · Product COGS **119 334,00** · результат после себестоимости **−26 183,14** (**−7,21 %**) · к перечислению **198 475,40** · удержания после реализации **−88 373,44** · к выплате от WB **110 101,96** · биллинг **52 838,00** · нераспределено **2 643,93** · разовая компенсация **20 000,00**.

**Карточки.** Созданы **80** (удержано WB из цены), **81** (логистика), **82** (хранение), **83** (прочие расходы WB нетто), **84** (изменение результата после себестоимости, ₽), **85** (реклама: биллинг WB). Переведены в `smartscalar` с SQL сравнения: **42, 43, 44, 46, 53, 55**. Упрощён мост **51**. Переупорядочена таблица **52** (только визуализация). Переименованы **72, 73, 74, 77, 78**; карточка **79** переведена из таблицы в scalar «Реклама: нераспределено». Не менялись определения 40, 41, 45, 47, 48, 49, 50, 54, 75, 76. **Dashboard 3 и карточки 56–71 не тронуты.**

🔴 **Визуальная приёмка — PASS, с фактическим просмотром.** Браузерная сессия оказалась аутентифицированной; credentials не вводились и authentication не обходилась. Дашборд открыт на контрольном периоде и просмотрен сверху донизу; найдено и исправлено шесть визуальных дефектов, каждый затем проверен повторным просмотром: полоса расходов при ширине 4 колонки сокращала числа до «165k ₽» (ширина 8 → «164 684 ₽»); обрезались названия «Удержано …», «Оплачено покупателя…», «Рентабельность до се…» (короткие подписи `card.title` + ширина 8); два заголовка рендерились мелким текстом вместо heading (`virtual_card.display = heading` у всех семи); waterfall при высоте 6 схлопывался, повёрнутые подписи съедали график (высота 7); в таблице SKU «Доходность» уходила за горизонтальный скролл (короткие заголовки + `table.column_widths`); биллинг 52 838 ₽ выглядел крупнее расхода 50 194 ₽ (высота карточки 3 → 2). Осознанно принятые ограничения Metabase, хаки не делались: waterfall печатает отрицательные значения в бухгалтерских скобках «(50 194) ₽»; smartscalar выводит над дельтой дату начала текущего окна; дефис-минус вместо U+2212; у таблиц покрытия остаётся полоса прокрутки при полностью видимых значениях.

**Чего этап не делает.** Не начинает Advertising Analytics, fulfilment и Stage 3B billed-ad allocation. Не переоткрывает uuid36-популяцию 2025. Не меняет dashboard 3. Не создаёт новых экономических метрик ради визуала.

**Откат.** `tools/stage3_1h_polish_rollback.sh [--dry-run]` — валидирован `--dry-run` (15 снимков, 21 шаг). Механизм восстановления доказан фактическим прогоном «вперёд → назад → вперёд» в Stage 3.1H и разрушающе повторно не проверялся. DDL в откате нет.

**Статус: Executive UX-FROZEN.** Дальнейшие изменения — только точечные по запросу владельца. Следующий этап — Stage 3.2 Advertising Analytics, начинается только после отдельного подтверждения.

**Файлы.** `docs/STAGE3_1H_POLISH_EXECUTIVE_FINALIZATION_2026-08-28.md`, `tools/stage3_1h_polish_rollback.sh`, `docs/CURRENT_PROJECT_STATE.md`, снимок Metabase (новые cards 80–85, изменённые 42/43/44/46/51/52/53/55/72/73/74/77/78/79, dashboard 2, manifest). Снимок обновлён выборочно; манифест пересобран fail-closed, все sha256 сверены с диском.

### 2026-08-28 — Stage 3.1H: Executive UX & semantic cleanup (только Metabase, BigQuery не затронут)

**Зачем.** Executive стал математически корректным, но читался как набор независимых SQL-KPI: девять одинаково крупных scalar-карточек без иерархии, contribution как главный показатель верхнего уровня, и один bar chart, в котором визуально смешаны расходы, положительные корректировки и control-only величины — пользователь естественно складывал их и получал несуществующую сумму. Этап превращает экран в управленческую панель владельца, не трогая экономику.

🔴 **Ни одного DDL.** `wb_mart` = 42, `wb_raw` = 56, `evetis_ref` = 4 — как до этапа, измерено. Классификатор Stage 3.1F, формула выплаты Stage 3.1G, Product COGS resolver, COGS history, нормализация финансов, семантика seller-base выручки и attributed-рекламы, базы дат operational/settlement — не менялись. Новых dashboard-facing VIEW не потребовалось: всё нужное уже существовало в слое. Числовая регрессия по 16 контрольным величинам: расхождений **ноль**.

**Gate A — PASS по всем четырём проверкам.**

**Gate A1 — buyer-paid revenue ДОКАЗАНА.** Поле `wb_mart.V_DASH_KPI_DAILY.sales_revenue_buyer_paid_rub` уже существовало: `SUM(IF(NOT is_return, finished_price, -finished_price))` по `FACT_SALES`, первичное поле — `RAW_WB_SALES_RETURNS.finished_price` (WB `finishedPrice`). Грейн `sale_date`, универсум `nm_id IN ref_universe` — тот же, что у `buyouts_qty`; контрольный счётчик `buyouts_qty_control` = **513** = `buyouts_qty`; покрытие 28/28 суток, NULL-суток 0. За 27.07–23.08.2026 — **287 184,29 ₽**. Включение СПП проверено на данных, а не по названию поля: отношение buyer/seller монотонно падает — 99,32 % при `spp` = 0, 93,52 % при `spp` < 10, 84,03 % при 10–20, **60,49 % при `spp` ≥ 20**. Формула `price_with_disc × (1 − spp/100)` воспроизводит `finished_price` лишь на 94 строках из 513, поэтому производная величина не строилась: показывается само поле WB.

🔴 **Seller-base НЕ подменена.** Метрика выведена дополнительно и secondary-размером под выручкой по цене продавца. Комиссия WB, ДРР и обе рентабельности считаются от seller-base; если сделать buyer-paid главным KPI, деление показанного результата на показанную выручку перестанет давать показанную рентабельность (−26 183 / 287 184 = −9,12 % против −7,21 % на экране). Две revenue-семантики носят разные названия: «Выручка по цене продавца» и «Продажи по цене покупателя». 🔴 Это **не** «Вайлдберриз реализовал Товар (Пр)» = 287 114,04 ₽: та величина settlement, база даты — дата финансового отчёта, другой универсум строк; близость чисел (delta 70,25) означает, что обе измеряют одно явление на разных базах, а не что они тождественны.

**Gate A2 — формат ₽ достижим штатно.** `prefix`/`suffix` в `column_settings` поддерживаются Metabase v0.63.15.1 для числовых колонок. Переход с `number_style: currency` на `number_style: decimal` + `suffix: " ₽"` даёт `363 159 ₽`, `-26 183 ₽`, `25,65 %` без CSS и браузерных хаков. Проверено не глазами, а собственным форматтером Metabase — экспорт `--format-rows` возвращает ровно те строки, что рисует UI. 🔴 Ограничение: Metabase печатает дефис-минус `-`, типографский `−` (U+2212) штатной настройки в v0.63 не имеет; хак ради одного символа не делался.

**Gate A3 — daily after-COGS PASS.** `V_DASH_EXECUTIVE_ECONOMICS_DAILY` содержит на одном грейне `day` выручку, `period_result_after_product_cogs_rub` и гейт `after_product_cogs_eligible`; 28/28 суток eligible, суммы совпадают со scalar-карточками. **Gate A4 — знаки разделены:** `reimbursement_account_rub` = −794,79 и `review_points_refund_rub` = −2 928,00 суть кредиты в расходном универсуме (показаны как **+795** и **+2 928**), `exceptional_compensation_rub` = +20 000 — инверсия уже сделана в 3.1F и повторно не выполняется, `ad_billing_reconstructed_rub` = 52 838 — control-only.

**Новая структура: высота 52 → 47 grid-строк**, семь блоков в порядке чтения: актуальность данных → операционная активность → экономика периода → расчёты с Wildberries → динамика → расходы и корректировки → товары за период. Каждая из 47 строк заполнена ровно на 24/24 единицы, перекрытий и пустых областей нет — проверено программно. Иерархия задана размером карточки штатным средством Metabase (scalar масштабирует шрифт под карточку), без кастомного HTML: главное `size_y = 4` — выручка, результат до и после себестоимости; средний уровень `size_y = 3` — мост расчётов с WB; secondary `size_y = 2` — обе рентабельности, Product COGS, реклама, ДРР, buyer-paid и операционные счётчики. Результат и рентабельность стоят в одной колонке: 93 151 ₽ над 25,65 %, −26 183 ₽ над −7,21 %.

**Операционная активность** — `586 | 56 | 513 | 0` в одну строку одинаковым размером. 🔴 KPI «невыкупы» **не создан**: order-date и buyout-date — разные временные базы, и разность 586 − 56 − 513 = 17 не является ни одной реальной величиной. Разные базы дат объяснены в описаниях карточек, а не в их названиях.

**Contribution убран из верхнего уровня.** Карточка 45 «Доход до себестоимости, ₽» снята с дашборда, но **не удалена и не заархивирована** — живёт в коллекции 6 и по-прежнему отдаёт 110 752,21 ₽. Метрика остаётся видимой на Executive колонкой в таблице SKU и промежуточной суммой моста.

**Мост вместо смешанного bar chart.** Карточка **51**: «Структура затрат за период» → «Расходы и корректировки периода», display `row` → **`waterfall`**. Знаковое правило одно на все статьи: `шаг = −значение источника` — оно не выводится «по смыслу статьи» и не требует ручных исключений, поэтому кредиты WB поднимают мост вверх автоматически, а не изображаются «отрицательным расходом»; Metabase красит рост и падение разными цветами. Мост сходится к копейке, и обе контрольные точки возникают как промежуточные суммы, а не как отдельно посчитанные величины: 363 159,18 → комиссия −164 683,60 → логистика −37 529,30 → реклама −50 194,07 = **110 752,21** (доход до себестоимости) → хранение −9 992,46 → штрафы −6 320,00 → транзит −3 258,94 → мин. платёж −1 714,74 → утилизация −38,00 → возмещения **+794,79** → баллы за отзывы **+2 928,00** = **93 150,86** (результат до себестоимости) → себестоимость −119 334,00 = **−26 183,14**. Статьи берутся на сутках своего гейта (`period_result_eligible`, `after_product_cogs_eligible`), поэтому мост сходится не только на контрольном окне; нулевые статьи периода не выводятся.

🔴 **Из моста вынесено.** Компенсация форс-мажор **+20 000 ₽** — отдельная карточка **78**: по OPTION B Stage 3.1F она остаётся вне операционного результата, тихого возврата в operating result не произошло. Рекламный биллинг WB — отдельная карточка **79** «Контроль рекламы WB» (распределено на SKU 50 194 / биллинг WB 52 838 / разница 2 644): это сверка двух измерений одних и тех же денег, а не два расхода, поэтому биллинг больше не стоит в одном ряду с attributed-рекламой, где его естественно складывали. Разница — не арифметика карточки, а существующее поле `V_DASH_FINANCE_CORRECTED_DAILY.ad_spend_unallocated_rub` = **2 643,93**; **`ABS` не применён**, знак источника сохранён (плюс = биллинг больше распределённого).

**Новый daily chart.** Карточка **50**: «Выручка и вклад по дням» → «Продажи и результат по дням». Линия переключена с `contribution_pre_cogs_rub` на `period_result_after_product_cogs_rub`, источник — `V_DASH_EXECUTIVE_ECONOMICS_DAILY`, ноль показан явной линией `graph.show_goal` с подписью «0 ₽». Ось одна и **закреплена** (`graph.y_axis.auto_split: false`): результат сравнивается с продажами в том же масштабе, а не на отдельной подстроенной оси. Сутки вне гейта дают разрыв линии (NULL), а не ноль; пять суток из 28 в контрольном окне отрицательные. Вопрос графика: в какие дни были продажи и создавали ли они положительный экономический результат.

**Таблица «Товары за период».** Карточка **52**, SQL и экономика не менялись. Высота 9 → **11** строк (при 25 SKU видно существенно больше без внутреннего скролла), mini-bar по колонке «Выручка, ₽», условное форматирование: «Доход до себестоимости, ₽» и «Доходность, %» < 0 подсвечиваются красным — за окно это ловит реальный случай **Крем Амбра, −969,13 ₽ при ДРР 56,5 %**. Product COGS в таблицу не заводился: поартикульного распределения себестоимости в Executive нет, и придумывать его ради колонки этап не стал.

**Контроль 27.07–23.08.2026 — без изменений:** 586 / 56 / 513 заказов-отмен-выкупов, возвраты 0 · выручка по цене продавца **363 159,18** · доход до себестоимости **110 752,21** · attributed реклама **50 194,07** · ДРР **13,8 %** · результат до себестоимости **93 150,86** (**25,65 %**) · Product COGS **119 334,00** · результат после себестоимости **−26 183,14** (**−7,21 %**) · к перечислению за товар **198 475,40** · удержания после реализации **−88 373,44** · к выплате от WB **110 101,96** · рекламный биллинг **52 838,00** · исключительная компенсация **+20 000,00**. Новое: продажи по цене покупателя **287 184,29**.

**Карточки.** Созданы **77** «Продажи по цене покупателя, ₽», **78** «Компенсация форс-мажор (вне операционного результата), ₽», **79** «Контроль рекламы WB». Изменены **50** и **51** (SQL + display + название), **52** (только визуализация), **44/46/49/53/72/73/75/76** (только формат чисел). Карточка **45** снята с дашборда. Не изменялись определения 40, 41, 42, 43, 47, 48, 54, 55, 74. Все 7 заголовочных dashcard переиспользованы, существующие dashcard-id карточек сохранены, новые — 111, 112, 113; названия на дашборде заданы override `card.title` на dashcard, поэтому определения карточек в коллекции не искажены. Фильтр периода и все `parameter_mappings` не менялись. **Dashboard 3 и карточки 56–71 не тронуты.**

**Приёмка.** Числовая — **PASS**, расхождений ноль. 🔴 Визуальная — **USER_SCREENSHOT_REQUIRED**: ни одна доступная браузерная сессия не аутентифицирована в Metabase (`localhost:3000` отдаёт `/auth/login`), credentials не вводились, поэтому визуальная приёмка PASS не объявляется. Без UI проверено: раскладка программно (30 dashcards, высота 47, 47/47 строк на 24/24, перекрытий нет), рендер чисел форматтером Metabase, определения карточек сверкой live ↔ standalone snapshot ↔ embedded в дашборде — 23 карточки × 7 полей, расхождений 0. Взгляда владельца требуют: читаемость подписей waterfall при 12 столбцах, достаточность высоты 2 строк для таблиц покрытия, общая плотность на 1920px.

**Откат доказан фактическим прогоном**, а не dry-run. `tools/stage3_1h_executive_ux_rollback.sh` выполнен целиком: дашборд вернулся к 28 dashcards и высоте 52, определения всех 11 изменённых карточек совпали со снимком по полям `name`/`display`/`description`/`dataset_query`/`visualization_settings`, карточки 77–79 заархивированы. Единственное расхождение — dashcard карточки 45 вернулся с новым server-side id (44 → 114) при идентичных позиции, размере и настройках; id dashcard назначает сервер, семантической частью контракта он не является. Затем этап применён заново и снимок переэкспортирован. DDL в откате нет.

**Чего этап не делает.** Не начинает Advertising dashboard, fulfilment / FF и Stage 3B billed-ad allocation. Не переоткрывает uuid36-популяцию 2025. Не меняет dashboard 3. Не создаёт новых экономических метрик ради визуала.

**Файлы.** `docs/STAGE3_1H_EXECUTIVE_UX_SEMANTIC_CLEANUP_2026-08-28.md`, `tools/stage3_1h_executive_ux_rollback.sh`, `docs/CURRENT_PROJECT_STATE.md`, снимок Metabase (cards 44/46/49/50/51/52/53/72/73/75/76 + новые 77/78/79, dashboard 2, manifest). Снимок обновлён выборочно — ровно по изменённым объектам, чтобы волатильные поля не переписали файлы SKU Performance; манифест пересобран fail-closed, все sha256 сверены с диском.

### 2026-08-28 — Stage 3.1G: блок «Расчёты с Wildberries» в Executive (`V_DASH_SETTLEMENT_DAILY`)

**Зачем.** Executive показывал управленческую экономику, но не отвечал на вопрос «сколько Wildberries реально перечислил». Stage 3.1E доказал формулу выплаты на восьми закрытых еженедельных финотчётах; этот этап выводит её на экран отдельным блоком: к перечислению за товар → удержания после реализации → к выплате от WB.

**Что создано.** Один additive-view `wb_mart.V_DASH_SETTLEMENT_DAILY` (грейн `finance_date`, 722 строки, одна строка на финансовые сутки). Объектов `wb_mart` стало 42. В `wb_raw.V_WB_FINANCE_SEMANTIC` добавлено поле `loyalty_points_rub` — разбор JSON живёт там один раз и потребителями не дублируется. Metabase читает только слой `wb_mart`; прямых обращений карточек к `wb_raw` нет.

**Формула** (знаки источника сохранены, ABS не применяется): `SUM(for_pay) − SUM(logistics_amount) − SUM(storage_fee) − SUM(deduction) − SUM(penalty) − SUM(additional_payment) − SUM(acceptance) − SUM(loyalty_points_rub)`. Базис даты — `_rr_date`, тождественный `FACT_FINANCE.finance_date` (0 расхождений на всех строках). Universe включает оба типа еженедельного отчёта. 🔴 `rebill_logistics` в формулу НЕ входит: проверено на всех четырёх закрытых неделях, включение «Возмещения издержек по перевозке» ломает сверку (110 101,96 → 116 730,70). Единственная осознанная инверсия знака — `post_realization_deductions_rub` публикуется отрицательным, чтобы мост читался сложением.

🔴 **Гейт закрытости.** Денежные поля публикуются только на сутках `finance_covered AND finance_is_final` — гейты заимствованы у действующего `V_DASH_KPI_DAILY`, своего определения покрытия слой не вводит. Открытая неделя WB ещё не рассчитана площадкой и кэшем не является; вне гейта поля NULL, а не ноль. Счётчики `settlement_eligible_day` / `settlement_open_day` делают усечение выбранного периода доказуемым.

**Проверено — 14/14 ASSERT PASS.** Грейн без дублей и совпадение универсума с canonical-слоем; мост сходится на каждой строке; удержания равны сумме компонентов со знаками источника; денежные поля существуют ровно там, где сутки закрыты; вне гейта NULL; гейт заимствован у KPI-слоя; оба типа отчёта присутствуют и разложение строк полно; слой не ссылается на COGS, рекламу, seller-base выручку и marketplace_fee; ratio-колонок нет; имена колонок не заявляют больше, чем есть в данных; состав датасетов и грейн управленческих слоёв не изменились. Два ASSERT сработали при первом прогоне и поймали реальные дефекты — `SUM()` по отсутствующей статье обнулял целые сутки, а счётчик типов отчёта не учитывал исторические строки без `reportType`; оба исправлены до приёмки.

**Контроль 27.07–23.08.2026:** к перечислению за товар **198 475,40** · удержания после реализации **−88 373,44** · к выплате от WB **110 101,96**, остаток моста **0,00**. Понедельно: 40 077,71 / 14 138,58 / 27 845,16 / 28 040,51 — все четыре недели delta 0,00. По типам отчёта: основной 101 160,31 + «по выкупам» 8 941,65. Eligible 28 суток из 28, открытых 0.

🔴 **Это settlement, а не управленческий результат и не прибыль.** Здесь нет себестоимости товара, расходов фулфилмента, OPEX и налога, нет attributed-рекламы и seller-base выручки. И это **расчёт по отчётам WB, а не подтверждённое поступление на банковский счёт**: транзакции банка в систему не заведены, поэтому формулировки «получено», «деньги на счёте» и «cash flow» к показателю неприменимы. Управленческие числа этапом не затронуты: 93 150,86 / 119 334,00 / −26 183,14 совпадают со Stage 3.1F.

**Metabase.** Новый раздел «Расчёты с Wildberries» между «Результат периода» и «Динамика». Карточка **49** переиспользована с сохранением id: «К перечислению по SKU*, ₽» → «К перечислению за товар», SQL переключён на слой расчётов, карточка перенесена из блока KPI в новый раздел — дубликата сознательно не создано. Созданы **75** «Удержания после реализации» и **76** «К выплате от WB». Карточки 47 и 48 расширены с 8 до 12 grid-единиц, чтобы строка KPI не осталась с пустотой после ухода карточки 49. Высота дашборда 47 → 52, каждая строка ровно 24 единицы. Существующие dashcard IDs сохранены, фильтр периода и все `parameter_mappings` не менялись. Карточки 44/45/46/51/53/54/72/73/74, dashboard 3 и SKU Performance не тронуты.

**Чего этап не делает.** Не меняет `FACT_FINANCE`, `MART_SKU_DAILY`, `REF_COST_MAP`, объекты Product COGS, классификатор удержаний Stage 3.1F, `V_DASH_KPI_DAILY`, `V_DASH_FINANCE_CORRECTED_DAILY`, `V_DASH_EXECUTIVE_ECONOMICS_DAILY` и SKU Performance. Не начинает fulfilment и Stage 3B.

**Откат.** `tools/stage3_1g_settlement_rollback.sh [--dry-run]` — `DROP VIEW` созданного слоя плюс восстановление `V_WB_FINANCE_SEMANTIC` из снимка `~/.claude/evetis-rollback/stage3_1g/`. Порядок: сначала карточки Metabase, затем BigQuery.

**Файлы.** `sql/finance/v_wb_finance_semantic.sql`, `sql/dash/pr_dash_settlement_v1.sql`, `sql/dash/pr_dash_settlement_validation.sql`, `tools/stage3_1g_settlement_rollback.sh`, `docs/STAGE3_1G_WB_SETTLEMENT_EXECUTIVE_2026-08-28.md`, снимок Metabase (cards 49/75/76, dashboard 2, manifest).

### 2026-08-28 — Stage 3.1F: классификация удержаний WB по прямым основаниям платежа

**Зачем.** Stage 3.1E сверил production с восемью закрытыми еженедельными финотчётами WB за 27.07–23.08.2026. Денежная часть сошлась точно — выплата 110 101,96 ₽, все четыре недели до копейки, разбивка «основные / по выкупам» 101 160,31 / 8 941,65. Но классификатор Stage 3.1C PR1 относил к рекламному биллингу три операции, рекламой не являющиеся: две добровольные выплаты за пострадавший от форс-мажора товар (2026-07-22 −49 479,72 ₽ и 2026-07-30 −20 000,00 ₽) и утилизацию товара (2026-08-10 +38,00 ₽). Правило `HEX40_STRONG_RECONSTRUCTION` срабатывало на ФОРМЕ `srid`, а не на смысле операции — ровно тот режим отказа, о котором предупреждал контракт PR1.

**Что изменилось в источнике.** Профилирование установило: WB с **2026-07-19** передаёт человекочитаемое основание платежа в `bonusTypeName`. Покрытие: 0 % за 2024 и 2025 (21 месяц подряд), 57,1 % в июле 2026, **100 % с августа 2026**. Где поле есть, оно раскладывает корпус в шесть категорий без остатка — `UNKNOWN_SEMANTIC` = 0. Точность старой эвристики на размеченной выборке: precision 60,9 % по сумме при recall 100 % — высокорекольное сито, но не основание классификации.

**Что изменено.** Четыре view переопределены, новых объектов не создано (`wb_mart` 41, `wb_raw` 56, `evetis_ref` 4). `V_WB_FINANCE_SEMANTIC` получил поле `bonus_type_name` — разбор JSON живёт там один раз и потребителями не дублируется. `V_WB_DEDUCTIONS_CLASSIFIED` переведён на приоритет прямой метки, добавлено поле `deduction_class_source`. `V_ADVERTISING_RECONCILIATION_DAILY` получил суточные суммы новых категорий. `V_DASH_FINANCE_CORRECTED_DAILY` пересобран под OPTION B. `V_DASH_EXECUTIVE_ECONOMICS_DAILY` не изменён — числа сдвинулись следом автоматически.

🔴 **DESIGN A (owner ACK).** Прямое свидетельство имеет приоритет над эвристикой формы: непустая распознанная метка → семантический класс; непустая **не**распознанная → `UNKNOWN_SEMANTIC` и **никогда** откат к форме `srid`; пустая → прежняя эвристика как fallback. Второе правило — ядро контракта: именно откат к форме при наличии прямого основания породил все три ошибки. Классы: `AD_BILLING`, `TRANSIT_DEDUCTION`, `FORCE_MAJEURE_PAYMENT`, `REVIEW_POINTS_ADVANCE_REFUND`, `MINIMUM_PAYMENT_ADJUSTMENT`, `UTILIZATION`, `UNKNOWN_SEMANTIC` плюс legacy. Проверка полноты словаря (ASSERT F-9) живёт в приёмке выката, а не во вью: новая формулировка WB останавливает деплой, но не роняет дашборд.

🔴 **OPTION B (owner ACK) — форс-мажор вне операционного результата.** Добровольные выплаты за пострадавший товар остаются в сыром settlement и в реконструкции выплаты, но НЕ уменьшают операционные расходы уровня кабинета и НЕ улучшают ни `period_result_pre_cogs_corrected_rub`, ни результат после себестоимости. Формула: `account_level_total_corrected_rub = account_level_total_rub − ad_billing_reconstructed_rub − force_majeure_rub`. Знак инвертируется РОВНО ОДИН РАЗ и только в этом слое: `exceptional_compensation_rub = −force_majeure_rub` (положительная = выгода продавца). Утилизация, возврат аванса «Баллы за отзывы» и корректировка минимального платежа остаются операционными.

**Проверено — 20/20 ASSERT PASS.** Приоритет прямой метки над формой и запрет обратного направления; нераспознанная метка никогда не становится рекламой; история не переклассифицирована; uuid36-популяция 2025 нетронута; словарь полон; части удержаний равны итогу операции WB на каждых сутках; контракт OPTION B воспроизводится символ в символ; знак инвертирован один раз; дельта корректировки равна ровно рекламе плюс форс-мажору; числитель и знаменатель на одной маске; классификатор не касается полей выплаты.

**Контроль 27.07–23.08.2026:** billed advertising **52 838,00** · исключительная компенсация **+20 000,00** · операционный результат до себестоимости **93 150,86 ₽** (25,65 %) · Product COGS 119 334,00 · после себестоимости **−26 183,14 ₽** (−7,21 %). **01–26.08:** 52 837,00 · 90 306,47 · 117 031,00 · −26 724,53. **01–25.08:** 52 837,00 · 87 433,25 · 114 012,00 · −26 578,75.

🔴 **Выплата WB не изменилась: 110 101,96 ₽, все четыре недели EXACT_MATCH.** Она считается из сырых полей и от классификации не зависит — ни до, ни после.

🔴 **История не переписана.** До 2026-07-19 `bonusTypeName` пуст на 100 % строк, поэтому 2024 (19 строк / 517 516,00) и 2025 (78 / 2 062 858,81 + 128 / 794 732,04) классифицированы как раньше. uuid36-популяция 2025 года остаётся `UNCLASSIFIED_DEDUCTION`: новое поле её не объясняет, природа устанавливается только детализацией кабинета WB.

**Metabase.** Карточка **51** «Структура затрат за период» переписана на прямые категории (транзит, утилизация, возврат аванса «Баллы за отзывы», остаток по минимальному платежу) с отдельной нижней группой «Рекламный биллинг WB (контроль, уже учтён)» и «Компенсация форс-мажор (вне операционного результата)». Карточка **44** переименована: «Выручка, ₽» → «Выручка по цене продавца, ₽» — прежнее имя создавало ложную сопоставимость с «Вайлдберриз реализовал Товар» (363 159 против 287 114). Карточки 53/54/72/73/74 не изменялись, раскладка dashboard 2 и все `parameter_mappings` сохранены, SKU Performance не тронут.

🔴 **Superseded benchmarks.** Прежние контрольные величины Stage 3.1C/3.1D помечены в своих документах как замещённые, а не переписаны задним числом: billed advertising 01–26.08 52 875,00 → **52 837,00**; результат до себестоимости 01–26.08 90 344,47 → **90 306,47**, 01–25.08 87 471,25 → **87 433,25**; после себестоимости −26 686,53 → **−26 724,53** и −26 540,75 → **−26 578,75**. Причина ровно одна и мала по деньгам, но реальна: **38 ₽ утилизации товара классифицировались как рекламный биллинг** и потому исключались из операционных расходов.

**Чего этап не делает.** Не создаёт блок «Расчёты с Wildberries» — это следующий отдельный шаг. Не трогает Product COGS reference/consumer слои, `REF_COST_MAP`, `FACT_FINANCE`, `MART_SKU_DAILY`, SKU Performance. Не начинает Stage 3B и fulfilment. Не переоткрывает uuid36-популяцию 2025 года.

**Откат.** `tools/stage3_1f_direct_labels_rollback.sh [--dry-run]` восстанавливает четыре прежних определения из снимка `~/.claude/evetis-rollback/stage3_1f/`. Stage 3.1F новых объектов не создал, поэтому откат — восстановление, а не DROP. Порядок: сначала карточка 51, затем BigQuery.

**Файлы.** `sql/finance/v_wb_finance_semantic.sql`, `sql/mart/pr_deductions_direct_labels_v1.sql`, `sql/mart/pr_deductions_direct_labels_validation.sql`, `tools/stage3_1f_direct_labels_rollback.sh`, `docs/STAGE3_1F_DEDUCTION_DIRECT_LABELS_2026-08-28.md`, снимок Metabase (cards 44/51, dashboard 2, manifest).

### 2026-08-28 — Stage 3.1D: подключение Product COGS к управленческой экономике Executive (`V_DASH_EXECUTIVE_ECONOMICS_DAILY`)

**Зачем.** Stage 3.1A дал marketplace-independent reference-слой себестоимости, Stage 3.1B — consumer-слой, но к Executive себестоимость подключена не была: экран заканчивался на результате ДО себестоимости товара. Этот этап добавляет следующую ступень лестницы: выручка → contribution pre-COGS → corrected result pre-COGS → Product COGS → result after Product COGS.

**Что создано.** Один additive-view в `wb_mart`: `V_DASH_EXECUTIVE_ECONOMICS_DAILY` — overlay 1:1 к `V_DASH_FINANCE_CORRECTED_DAILY` (грейн `day`, 723 строки). Объектов `wb_mart` стало 41. Ни один существующий объект не изменён: `V_DASH_FINANCE_CORRECTED_DAILY`, `V_FACT_FINANCE_COGS`, `V_MART_SKU_DAILY_COGS`, `evetis_ref`, `FACT_FINANCE`, `MART_SKU_DAILY`, `REF_COST_MAP` и остальные `V_DASH_*` — без правок.

**Формула.** `period_result_after_product_cogs_rub = period_result_pre_cogs_corrected_rub − product_cogs_rub`, только на `after_product_cogs_eligible = period_result_eligible AND product_cogs_covered`. Знаменатель `revenue_base_after_product_cogs_rub` гейтится той же маской. Ratio-колонок в слое нет: процент считает потребитель как `SAFE_DIVIDE(SUM(numerator), SUM(denominator))`.

🔴 **Выбор consumer — OPERATIONAL, а не SETTLEMENT (owner ACK).** Числитель и знаменатель Executive построены на базе выкупов (`contribution_pre_cogs_rub = SUM(hybrid_day_contribution_pre_cogs)`, `sales_revenue_seller_base_rub = SUM(buyouts_rub)`), поэтому себестоимость обязана относиться к тем же реализованным единицам. SETTLEMENT-серия (события `FACT_FINANCE`, история с 2024-09-07) остаётся control/reconciliation и статьёй расхода Executive не является: подстановка её под buyouts-выручку воспроизвела бы дефект рассогласования числителя и знаменателя, который чинил Stage 3.1C PR2. Масштаб различия: lifetime operational 936 990,50 ₽ против settlement 8 689 493 ₽, расхождение на 586 из 722 суток; на контрольном окне обе серии совпадают посуточно, поэтому выбор не подгоняет числа. Product COGS агрегируется до грейна `day` ДО join — прямой join `day × nm_id` к суточному слою размножил бы строки.

🔴 **Fail-closed COGS coverage: unknown != zero.** Суточная величина выдаётся только если все строки витрины этих суток разрешены (`RESOLVED`/`NOT_APPLICABLE`); одной неразрешённой достаточно, чтобы сутки стали NULL. Ноль допустим единственным способом — как доказуемое отсутствие COGS-требующих событий, и он доказуем счётчиками `product_cogs_units`/`cogs_rows`. `IFNULL(...,0)` для маскировки неизвестного COGS в слое отсутствует. Статусы `UNMAPPED_SKU`, `UNKNOWN_NO_INTERVAL`, `RETURN_LINK_*`, `CONTRACT_VIOLATION_MULTI` снимают покрытие суток. Фактически: 136 eligible-суток, 0 непокрытых.

**Проверено — 15/15 ASSERT PASS.** Грейн 1:1 и уникальность `day`; pass-through pre-COGS полей идентичен источнику на всех 723 строках; суточный COGS равен независимому агрегату по SKU; `after = pre − COGS` на каждой eligible-строке; числитель и знаменатель на одной маске; непокрытое не превращается в ноль; ноль невозможен при ненулевых единицах выкупа; original-sale reversal Stage 3.1B не изменён (11 возвратов, 9 с пересечением дат, все берут себестоимость исходной продажи); bundle COGS приходит только через `evetis_ref.V_PRODUCT_COGS_EFFECTIVE`; состав датасетов `evetis_ref` = 4 / `wb_mart` = 41; ratio-колонок нет; запрещённой терминологии прибыли в именах колонок нет.

**Контрольный бенчмарк 01–26.08.2026.** Выручка 335 526,88 · результат до себестоимости 90 344,47 · Product COGS 117 031,00 · **результат после себестоимости −26 686,53 ₽, рентабельность −7,95 %** · eligible 26/26 · покрытие COGS 100 % · 496 единиц выкупа, 0 возвратов. Regression 01–25.08.2026: 87 471,25 · 114 012,00 · −26 540,75 ₽ · −8,19 %. Август убыточен после себестоимости товара — расчёт корректен и подтверждён на двух окнах; за все 136 покрытых суток результат положительный: +295 189,38 ₽, +8,44 %.

**Owner confirmation 2026-08-28.** `EVT-HC-HAND-300` = 240 ₽, `EVT-FC-ACNE-50` = 145 ₽. Значение 214,50 ₽ относится к закрытому интервалу `COGS-002` (26.01–09.03.2025, единицы из разборки 1600 импортных наборов, 429/2), а не к действующему `COGS-003` (партия PB-002, 10 000 ед., контракт RU01, с 2025-03-10). Reference layer признан корректным и не изменялся.

**Metabase.** Executive dashboard id 2: сохранены карточки 53 «Результат периода до себестоимости» и 54 «Рентабельность до себестоимости»; созданы **72** «Себестоимость товара», **73** «Результат периода после себестоимости товара», **74** «Рентабельность после себестоимости товара»; карточка **51** «Структура затрат за период» получила отдельную статью «Себестоимость товара», а её description фиксирует cross-base природу диаграммы. Раскладка: строка абсолютных величин 8/8/8, строка процентов 12/12; высота дашборда 45 → 48 без пустот, существующие dashcard IDs (d37–d58) сохранены, фильтр периода и `parameter_mappings` не менялись. Контроль двойного счёта: 90 344,469672135 − 117 031 = −26 686,530327865 — ровно значение карточки 73, себестоимость учтена один раз.

**Чего этап не делает.** Не изменяет SKU Performance: dashboard 3 и карточки 56–71 не тронуты, карточка 63 сохраняет свой coverage-перекос знаменателя. Не начинает Stage 3B. Не подключает fulfilment/FF, OPEX, ЗП, банковские расходы и налог — результат после Product COGS **не является чистой прибылью**, и слова «чистая прибыль», «net profit», «валовая маржа», «EBITDA» к нему неприменимы (запрет закреплён ASSERT на именах колонок).

**Tech note, не блокер.** API-key пользователь Metabase не является администратором, поэтому `mb db sync-schema` недоступен и новый слой не зарегистрирован как таблица Metabase. Карточки 72–74 используют `V_DASH_FINANCE_CORRECTED_DAILY.day` как драйвер field filter и присоединяют экономический слой по `day`. Семантика корректна; цена — ≈11,7 с против ≈4,7 с у pre-COGS карточек. После синхронизации схемы администратором запросы можно упростить.

**Откат.** BigQuery — `tools/stage3_1d_executive_economics_rollback.sh [--dry-run]`, один `DROP VIEW`. Metabase — снимки в `~/.claude/evetis-rollback/stage3_1d/`: `dashboard update 2`, `card update 51`, `card archive 72/73/74`.

**Файлы.** `sql/dash/pr_dash_executive_economics_v1.sql`, `sql/dash/pr_dash_executive_economics_validation.sql`, `tools/stage3_1d_executive_economics_rollback.sh`, `docs/STAGE3_1D_PRODUCT_COGS_EXECUTIVE_INTEGRATION_2026-08-28.md`, снимок Metabase (cards 51/72/73/74, dashboard 2, manifest).

### 2026-08-28 — Stage 3.1C PR3: переключение финансовых карточек Executive на исправленный слой (Metabase)

**Зачем.** Stage 3.1C PR2 создал `wb_mart.V_DASH_FINANCE_CORRECTED_DAILY`, но никем его не читал: Executive продолжал показывать результат с двойным вычетом рекламы (34–37 тыс. ₽ вместо 87–90 тыс. ₽) и рентабельность на рассогласованном знаменателе. Этот шаг подключает уже принятую семантику к экрану. **BigQuery не изменён**, новых финансовых формул не введено.

**Что изменено.** Три карточки Metabase, card IDs сохранены, дубликаты не создавались: **51** «Структура затрат за период», **53** «Результат периода до себестоимости», **54** «Рентабельность до себестоимости». Карточка 53 читает `period_result_pre_cogs_corrected_rub`; карточка 54 считает `SAFE_DIVIDE(SUM(period_result_pre_cogs_corrected_rub), SUM(revenue_base_period_result_rub))` — только ratio-of-sums, никаких `AVG` посуточных долей; карточка 51 раскладывает операцию WB «Удержание» на транзит поставок, прочие и неопознанные удержания, конфликт классификации и рекламный биллинг. Field filter `{{day}}` перенаправлен с поля Metabase 909 (`V_DASH_KPI_DAILY.day`) на 2622 (`V_DASH_FINANCE_CORRECTED_DAILY.day`): иначе Metabase подставил бы в `WHERE` имя таблицы, которой в запросе нет. `id`, `name` и `widget-type` тега не менялись, поэтому dashboard-маппинги остались валидными.

🔴 **Рекламный биллинг 52 875 ₽ — reconciliation/control, а НЕ вторая статья расхода.** Реклама уже вычтена как attributed внутри `contribution_pre_cogs_rub`; в расчёте результата биллинг не участвует и показан отдельной подписанной строкой. Различение зафиксировано в подписях и описаниях карточек: `ad_spend_attributed_rub` — статья расхода, `ad_spend_billed_rub` — контроль, `ad_spend_unallocated_rub` (+14 013,76 ₽) — разрыв сверки. Транзит (2 596,45 ₽) и unclassified (1 714,74 ₽) остаются расходами. Полная операция удержаний проверяема: 52 875,00 + 2 596,45 + 1 714,74 + 0,00 = 57 186,19 ₽.

**Проверено.** AC-1…AC-12 — PASS. Основной acceptance 01–26.08.2026: результат периода 37 469,47 → **90 344,47 ₽**, рентабельность 11,17 % → **26,93 %**. Дельта равна ровно 52 875,000000 ₽ — рекламному биллингу, ни копейкой больше: реклама не вычитается дважды. Regression control 01–25.08.2026: **87 471,25 ₽** и **26,98 %** — совпадает со снимком PR2 знак в знак. Разница между окнами — штатный data drift (сутки 26.08 получили финансовое покрытие после 27.08, eligible 25 → 26), а не изменение финансовой логики. Карточки 44/45/46/49/50 дали идентичные значения до и после; card 63 и dashboard 3 (SKU Performance) не изменены; `parameters` дашборда 2 и все 16 `parameter_mappings` идентичны; ни один dashcard не тронут.

🔴 **D-1 — `UNPIVOT` вместо 12 × `UNION ALL` в карточке 51.** Спроектированная форма запроса выполнялась **~114 с** против ~8 с у прежней карточки, BigQuery предупреждал `Number of stages in query is high`. Замена на один `UNPIVOT` дала **~7,4 с** при побайтно идентичном выводе. Источник, набор полей, гейты покрытия, подписи категорий и порядок строк — те же.

**D-2.** Первая попытка записи отклонена валидатором (`template-tags` на чтении массив, на запись MBQL 5 требует объект), частичной записи не произошло.

**Чего PR не делает.** Не изменяет BigQuery и семантические объекты Stage 3.1A / 3.1B / 3.1C. Не подключает Product COGS: результат остаётся **до** себестоимости товара, fulfillment, OPEX и налога и прибылью не называется. Не трогает SKU Performance и карточку 63 с её однотипным coverage-перекосом. Не начинает Stage 3B. Уменьшить размер крупных цифр KPI невозможно — в Metabase OSS у `scalar` нет настройки размера шрифта.

**Снимок репозитория.** Каталог `metabase/` обновлён штатным способом: переэкспортированы только `card-51`, `card-53`, `card-54`; в `manifest.json` обновлены их `sha256`, `export_timestamp` и `baseline_commit`. Формат экспорта проверен на неизменной карточке 40 — воспроизводится байт в байт. Контрольные суммы всех 37 файлов снимка сверены с диском.

**Откат.** Снимки сняты до записи и лежат вне репозитория: `~/.claude/evetis-rollback/stage3_1c_pr3/rollback_card_{51,53,54}_BEFORE.json`. `mb card update <id> --file <снимок>` возвращает прежний SQL, прежние visualization settings и прежний field filter при тех же card IDs. Dashboard 2 откатывать нечего — он не менялся.

**Файлы.** `docs/STAGE3_1C_PR3_METABASE_EXECUTIVE_INTEGRATION_2026-08-28.md`, `metabase/cards/card-51-struktura-zatrat-za-period.json`, `metabase/cards/card-53-rezultat-perioda-do-sebestoimosti.json`, `metabase/cards/card-54-rentabelnost-do-sebestoimosti.json`, `metabase/manifest.json`.

**Следующий шаг.** Подключение Product COGS к управленческой экономике и к Executive — отдельным design / read-only gate.

### 2026-08-27 — Stage 3.1C PR2: исправление финансовой семантики Executive (`V_DASH_FINANCE_CORRECTED_DAILY`)

**Зачем.** Рекламный расход вычитался из результата дважды: как attributed advertising внутри `contribution_pre_cogs_rub` и повторно — внутри `account_level_total_rub`, потому что 92,5 % account-level операции WB «Удержание» является рекламным биллингом (доказано Stage 3.1C PR1). Второй, независимый дефект: процент считался на разных множествах суток — числитель по 25 покрытым, знаменатель по 26, поэтому рентабельность занижалась механически.

**Что создано.** Одна вью в `wb_mart`: `V_DASH_FINANCE_CORRECTED_DAILY` — overlay 1:1 к суточному грейну `V_DASH_KPI_DAILY` (722 строки), публикующий BEFORE и AFTER рядом. Объектов `wb_mart` стало 40. Ни один существующий объект не изменён: `V_DASH_KPI_DAILY`, `V_DASH_SKU_DAILY`, `V_DASH_COVERAGE_DAILY`, `FACT_*`, `MART_SKU_DAILY`, `REF_COST_MAP`, `evetis_ref`, объекты Stage 3.1B и Stage 3.1C PR1 — без правок.

**Формула.** `account_level_total_corrected_rub = account_level_total_rub − ad_billing_reconstructed_rub`; `period_result_pre_cogs_corrected_rub = contribution_pre_cogs_rub − account_level_total_corrected_rub`. Из account-level исключается ТОЛЬКО класс `AD_BILLING_RECONSTRUCTED`. `TRANSIT_DEDUCTION`, `UNCLASSIFIED_DEDUCTION` и `CLASSIFICATION_CONFLICT` остаются расходом; uuid36-популяция 2025 года (794 732 ₽) не переклассифицирована и не исключена. `deduction_rub` с экрана не исчезает — операция WB продолжает публиковаться целиком, исключение работает только в расчёте.

🔴 **D-1 — предикатная коррекция, а не пересборка перечислением.** Действующий контракт (`dashboard_contract_v2.sql`, CORRECTION-2) намеренно определяет уровень счёта предикатом `NOT is_sku_row`: перечисление категорий молча потеряло бы новую статью WB и легко ломается на знаке компенсаций (`reimbursement_account_rub` приходит отрицательным). Эквивалентность двух форм доказана ASSERT C-6 — 0 расхождений на всех 722 сутках.

🔴 **O-1 — ratio-полей в слое нет.** Хранятся только согласованные numerator и denominator (`revenue_base_period_result_rub`, `revenue_base_contribution_rub`, счётчики eligible-суток); процент считает потребитель как ratio-of-sums. Посуточный процент суммировать нельзя, `AVG(ratio)` — другая величина.

**Реклама.** `attributed` не подменяется `billed`. Рядом публикуются `ad_spend_attributed_rub`, `ad_spend_billed_rub` и `ad_spend_unallocated_rub`; последний — разрыв сверки, а не статья затрат: из `period_result` он не вычитается ни при каких условиях, знак не скрывается (`ABS` и `GREATEST(...,0)` отсутствуют), вне окна покрытия атрибуции равен NULL, а не нулю. Проверено, что attributed из KPI-слоя и из reconciliation-слоя совпадают на всех сутках без исключений.

**Проверено.** C-1…C-17 — PASS. BEFORE воспроизводится с `V_DASH_KPI_DAILY` без единого расхождения на 722 сутках. Разложение удержаний складывается в итог на всех сутках; NULL-маска разложения совпадает с маской итога (UNKNOWN ≠ 0). Дельта AFTER−BEFORE равна ровно исключённому биллингу — реклама не вычитается ни дважды, ни трижды. Снимок 01–26.08.2026: `account_level_total` 70 392,82 → 17 517,82 ₽; `period_result_pre_cogs` 34 596,25 → 87 471,25 ₽; знаменатель 335 526,88 (26 сут.) → 324 257,88 ₽ (25 сут.); рентабельность 10,31 % → 26,98 %; contribution-маржа 31,29 % → 32,38 %; billed 52 875,00 / attributed 38 861,24 / unallocated +14 013,76 ₽. Числа снимка в ASSERT не зашиты — валидация проверяет отношения, а не значения.

**Чего PR не делает.** Не переключает Metabase (карточки 51/53/54 продолжают читать `V_DASH_KPI_DAILY` — требуется отдельный ACK). Не подключает Product COGS. Не начинает Stage 3B. Не трогает SKU Performance, где карточка 63 имеет однотипный coverage-перекос. Результат по-прежнему НЕ называется прибылью: это результат до себестоимости товара, FF, OPEX и налога.

**Откат.** `tools/stage3_1c_pr2_finance_corrected_rollback.sh [--dry-run]` — ровно один `DROP VIEW`. Structural baseline скриптом не возвращается: откат репозитория — только `git revert` этого коммита.

### 2026-08-27 — Stage 3.1C PR1: слой классификации рекламного биллинга (`V_WB_DEDUCTIONS_CLASSIFIED`, `V_ADVERTISING_RECONCILIATION_DAILY`)

**Зачем.** Forensic Stage 3.1B/3.1C установил, что account-level операция WB «Удержание» — не одна экономическая сущность, а минимум три, и её основная часть является рекламным биллингом, который в Executive вычитается ВТОРОЙ раз поверх атрибутированной рекламы. За 01–26.08.2026 это 52 875 ₽ из 57 186 ₽ статьи. Прежде чем править финансовую формулу, система обязана уметь эти сущности различать, измерять и не терять их из виду молча. Этот PR только классифицирует и измеряет.

**Что создано.** Две вью в `wb_mart`: `V_WB_DEDUCTIONS_CLASSIFIED` (грейн `finance_row_key`, только `supplier_oper_name='Удержание'`, 372 строки) и `V_ADVERTISING_RECONCILIATION_DAILY` (грейн `day`, 690 строк). Объектов `wb_mart` стало 39.

**Классы.** `TRANSIT_DEDUCTION` (`CONFIRMED_SYSTEM_PATTERN` — признак самоописывающий, `supply_id` резолвится в реальные поставки), `AD_BILLING_RECONSTRUCTED` (`STRONG_RECONSTRUCTION`), `UNCLASSIFIED_DEDUCTION` (`UNKNOWN`), `CLASSIFICATION_CONFLICT` (`CONFLICT`).

🔴 **Реклама — реконструкция, а не документ.** WB не передаёт в операции «Удержание» ни одного описательного атрибута: у всех 388 строк RAW пусты `doc_type_name`, `bonus_type`, `sa_name`, `office_name`, `subject_name`, `barcode`, а `nm_id = 0`. Основания реконструкции: 100 % рекламы в `V_ADV_COSTS` имеет `paymentType = «Баланс»`, то есть оплачивается с баланса счёта, который закрывается финотчётом; недельная корреляция биллинга и атрибуции на CORE-окне 0,9922; отношение billed/attributed 0,9904; медианное расхождение 3,01 %; 17/17 недель в пределах ±20 %; гипотезы «комиссия / логистика / хранение / штрафы / приёмка / транзит» отвергнуты — каждая является отдельной операцией того же отчёта. Формулировка `CONFIRMED_AD_BILLING` в слое запрещена.

**Fail-closed.** Правило не имеет вида «hex40 → реклама, иначе прочее»: форма `srid` контрактом WB не закреплена. Любой неизвестный формат остаётся `UNCLASSIFIED_DEDUCTION`, увеличивает unknown-долю и виден в мониторинге. Признаки правил вычисляются независимо, поэтому одновременное срабатывание обнаруживается как `CLASSIFICATION_CONFLICT`, а не поглощается порядком `CASE`; конфликт в `classified_deduction_rub` не входит. `nm_id` в слое отсутствует полностью — удержание уровня счёта не является затратой SKU.

**Покрытие атрибуции.** Атрибуция существует с 13.04.2026, удержания — с 10.2024. Вне окна покрытия `ad_spend_attributed_rub` и `ad_spend_unallocated_rub` = NULL, а не 0, плюс явный флаг `ads_attribution_covered`. Иначе разрыв «billed − 0» показал бы миллионы рублей несуществующего unallocated. Проверено: 175 суток вне покрытия, из них 115 с ненулевым биллингом — утечек нет. Знак `unallocated` не скрывается: ни `ABS`, ни `GREATEST(...,0)` — это разница сверки, а не статья затрат.

**Проверено.** A1–A8, A12, A13 — PASS. Сумма классифицированного равна каноническому итогу до копейки: 4 626 705,02 ₽. `CLASSIFICATION_CONFLICT` = 0. Контроль 01–26.08.2026 воспроизведён точно: 57 186,19 = 52 875,00 реклама + 2 596,45 транзит + 1 714,74 не классифицировано. Мониторинг: A9 корреляция 0,9922 (OK), A10 ratio 0,9904 (OK). Окно сравнения задано правилом (неделя со сторно `billed <= 0` и следующая за ней, плюс незакрытая хвостовая), а не списком дат — хардкод конкретных недель был бы подгонкой.

🔴 **Мониторинг выявил историческую дыру.** Unknown-доля: 2024 — 0,0 %, **2025 — 27,8 % (794 732 ₽)**, 2026 — 0,9 %, lifetime — 17,41 % (`DEGRADED`). Превышение порога 10 % целиком обусловлено 2025 годом: популяция удержаний с `uuid36`-формой `srid` (207 строк) — повторяющаяся ровная величина 33 236 ₽ в марте–мае и мелкие кратные тарифы 57,60 / 117,12 / 576 ₽ поздней осенью. Природа не установлена и не додумывается. Установить её можно только по детализации удержаний в кабинете WB; в API финотчёта признака нет. До решения владельца эти суммы остаются `UNCLASSIFIED_DEDUCTION` и в Stage 3.1C PR2 исключены из account-level удержаний быть не могут.

**Non-regression.** Из 37 существовавших объектов `wb_mart` не изменился ни один (`last_modified_time` и `row_count` совпали), дельта датасета — ровно две новые `VIEW`. Контрольные KPI 01–26.08 без изменений: contribution 104 989,07 · deduction 57 186,19 · period_result 34 596,25 · `MART_SKU_DAILY` 7 477 · `V_DASH_SKU_DAILY` 7 477 · `V_FACT_FINANCE_COGS` 39 481 · `V_MART_SKU_DAILY_COGS` 7 477 · `evetis_ref` 4 объекта · `wb_raw` 56.

**Чего PR не делает.** Не изменяет `V_DASH_*`, Executive, SKU Performance, Metabase, `FACT_*`, `MART_SKU_DAILY`, `REF_COST_MAP`, `evetis_ref`, объекты Stage 3.1B. Не исключает рекламу из `deduction_rub`. Не распределяет billed-рекламу по SKU и не подменяет ею attributed. Не подключает Product COGS. Не начинает Stage 3B. Числа на живых экранах не изменились.

**Structural baseline.** Константа `wb_mart` в `sql/ref/pr_ref_cogs_validation.sql` обновлена 37 → 39 одновременно с созданием объектов; экономические ASSERT Stage 3.1A не изменены.

**Откат.** `bash tools/stage3_1c_ad_billing_rollback.sh [--dry-run]` — два `DROP VIEW` в порядке зависимости и ничего больше; `--dry-run` работает без `bq`, exit 0. Structural baseline скрипт не возвращает: константа принадлежит конкретному checkpoint, откат репозитория — только `git revert`.

**Файлы.** `sql/mart/pr_ad_billing_classification_v1.sql`, `sql/mart/pr_ad_billing_classification_validation.sql`, `tools/stage3_1c_ad_billing_rollback.sh`, `docs/STAGE3_1C_AD_BILLING_CLASSIFICATION_2026-08-27.md`.

**Следующий шаг.** Stage 3.1C PR2 — Executive Financial Semantics Correction.

### 2026-08-27 — Stage 3.1B PR1: consumer-слой Product COGS (`V_FACT_FINANCE_COGS`, `V_MART_SKU_DAILY_COGS`)

**Зачем.** Stage 3.1A вынес себестоимость в `evetis_ref`, но к слою не был подключён ни один потребитель. Read-only аудит 27.08 показал главное: разрешать Product COGS на грейне витрины нельзя. `MART_SKU_DAILY` считает выкупы из `FACT_SALES`, а источник `RAW_WB_SALES_RETURNS` физически начинается 2026-03-30, тогда как финансовые события идут с 2024-09-07. На грейне витрины видно 933 849,50 ₽ себестоимости против 8 686 474,00 ₽ на событиях финансов — около 11 % единиц жизненного цикла. Поэтому COGS разрешается в event-слое, а витрина остаётся потребителем агрегата.

**Что создано.** Два `VIEW` в `wb_mart`: `V_FACT_FINANCE_COGS` (грейн `finance_row_key`, универсум — `FACT_FINANCE` «Продажа»/«Возврат») и `V_MART_SKU_DAILY_COGS` (грейн `day × nm_id`, overlay 1:1 с витриной, соединяется по `(day, nm_id)`). Объектов `wb_mart` стало 37.

**Что НЕ изменено.** `FACT_FINANCE`, `FACT_SALES`, `MART_SKU_DAILY`, все `V_DASH_*`, `sp_bootstrap_facts`, `sp_build_mart_sku_daily`, `REF_COST_MAP`, `evetis_ref`, загрузчики, Scheduler, Google Sheets, Apps Script. Metabase не подключён: карточки 40–71 читают только `V_DASH_*` и новых вью не видят. Stage 3B не начат. Stage 3.0.3 / 3.0.3B / 3.1A не переоткрывались.

**Owner decisions.** OD-1 = B: возврат сторнирует Product COGS **исходной продажи**, найденной по `srid`; при отсутствии или неоднозначности связки — NULL, никогда 0 и никогда «COGS на дату возврата». OD-2 = C: две явно разделённые серии, operational (выкупы `FACT_SALES`) и settlement (события `FACT_FINANCE`), не смешиваются между собой. OD-3 = B: отдельное COGS-покрытие `cogs_covered` / `settlement_cogs_covered`. OD-4 = A: `contribution_after_product_cogs_rub` и `settlement_contribution_after_product_cogs_rub`; `gross_margin_*`, `profit`, `unit_profit` и любые `*_pct` запрещены — до Product COGS уже вычтены сбор маркетплейса, логистика SKU и атрибутированная реклама, поэтому валовой маржой это не является.

🔴 **Маршрут R3 вместо проноса `srid` в FACT.** Публикация `sql/mart/pr_mart1_facts.sql` ради одной колонки создала бы объекты Stage 3B: файл в репозитории содержит §1.7, которого нет в развёрнутой `sp_bootstrap_facts` (проверено по `INFORMATION_SCHEMA.ROUTINES`). Поэтому `srid` берётся из canonical-слоя на consumer-границе. Расхождение зарегистрировано как technical debt — `docs/TECHDEBT_FACT_DEPLOY_DRIFT_2026-08-27.md`; переход на `FACT.srid` после его снятия — замена источника в одном CTE.

**Mapping.** Только `JOIN` к актуальному `wb_raw.REF_SKU_MASTER` по `nm_id`. Сохранённые `FACT_*.internal_sku` / `sku_match_status` не используются: аудит нашёл 8 строк `FACT_SALES` (`nm_id 1083392113`) с пустым `internal_sku` при живом маппинге. На выкате `unmapped_events = 0`.

**Проверено.** `srid` непуст у 100 % строк «Продажа»/«Возврат» и уникален среди продаж (39 483 на 39 483) — связка детерминирована, а не «случайно 1:1». Все 11 возвратов связаны ровно с одной продажей. `quantity ≡ 1` во всех 40 110 COGS-требующих строках RAW. Multi-match = 0 на обоих грейнах, статус нигде не NULL, неизвестное нигде не превращается в 0. Обе суммы сошлись с независимым пересчётом на том же снимке: settlement 8 686 474,00 ₽, operational нетто 933 849,50 ₽.

**Эффект OD-1 = B — 4,50 ₽.** Аудит по семантике A давал 8 686 478,50 ₽, реализованная семантика B даёт 8 686 474,00 ₽. Разница — единственный возврат за всю историю, пересекающий границу партии: 2025-01-29, `EVT-HC-HAND-300`, граница T1. Под A он сторнировал 214,50 ₽, под B сторнирует 219,00 ₽ — себестоимость партии, из которой единица была продана 2025-01-22. Это подтверждение работы контракта, а не расхождение.

**Non-regression.** Все существующие KPI совпали побайтно: `MART_SKU_DAILY` 7 477 строк / 721 дата / 25 nm / 60 колонок; `buyouts_rub` 3 497 248,80; `marketplace_fee_rub` 7 990 858,46; `hybrid` −7 749 903,65; `settlement` 18 383 480,64; `V_DASH_KPI_DAILY` contribution 1 343 046,23 на 135 покрытых сутках, settled revenue 26 869 456,07; `evetis_ref` 17 / 33 / 21 / 38. Из 35 существовавших объектов `wb_mart` не изменился ни один: `last_modified_time` и `row_count` совпали у всех, дельта датасета — ровно два новых `VIEW`. Суточная дельта источников (70 финансовых, 8 продажных, 12 заказных строк) искусственно не поглощалась: её заберёт штатный прогон `wb-mart-prod`.

**Structural baseline.** Константа `wb_mart` в `sql/ref/pr_ref_cogs_validation.sql` обновлена 35 → 37 одновременно с созданием объектов. Это обслуживание структурного baseline, а не переоткрытие Stage 3.1A: экономические инварианты не изменены ни одним символом, AC-10/AC-11 = PASS.

**Откат.** `bash tools/stage3_1b_cogs_consumer_rollback.sh [--dry-run]` — ровно два `DROP VIEW` и ничего больше. Structural baseline скрипт сознательно не возвращает: константа принадлежит конкретному checkpoint, безусловное «37 → 35» затёрло бы последующие легитимные изменения. Откат репозитория — только `git revert` коммита Stage 3.1B PR1.

**Файлы.** `sql/mart/pr_cogs_consumer_v1.sql` (сборка двух вью), `sql/mart/pr_cogs_consumer_validation.sql` (динамические ASSERT S-0…S-11 + диагностика покрытия), `tools/stage3_1b_cogs_consumer_rollback.sh` (откат), `docs/STAGE3_1B_COGS_CONSUMER_2026-08-27.md` (контракт и acceptance snapshot), `docs/TECHDEBT_FACT_DEPLOY_DRIFT_2026-08-27.md` (зарегистрированный долг).

**Следующий шаг.** Подключение after-COGS к презентационному слою — отдельный PR с новыми `V_DASH_*` и новыми карточками Metabase. До него числа на живых экранах не меняются.

### 2026-08-27 — Stage 3.1A: справочный слой Product COGS `evetis_ref`

**Зачем.** Себестоимость жила только в листе Google Sheets и в BigQuery отсутствовала: `REF_COGS` не существовал, историчность (`cogs_valid_from`) не была заполнена ни у одного из 25 SKU. Историческую unit economics честно посчитать было нельзя. Stage 3.0.1–3.0.3B восстановили контракт форензикой; Stage 3.1A вынес его в BigQuery отдельным независимым слоем.

**Что создано.** Датасет `evetis_ref` (location EU), четыре объекта: `REF_SKU_COGS_HISTORY` (17 строк: 14 `PURCHASE_BATCH` + 2 `INVENTORY_TRANSFORMATION` + 1 `IMPORTED_FINISHED_SET`), `REF_BUNDLE_COMPONENTS` (33 строки состава, 14 наборов, без стоимостных полей), `V_BUNDLE_COGS_DERIVED` (21 производный интервал), `V_PRODUCT_COGS_EFFECTIVE` (unified resolver, 38 интервалов).

**Что это НЕ.** Слой **не подключён** к `MART_SKU_DAILY`, `V_DASH_*`, `FACT_*` и Metabase. Ни одного изменения в `wb_raw`, `wb_mart`, `REF_COST_MAP`, Google Sheets, Apps Script. Stage 3B не начат. Подключение COGS к дашбордам — отдельный этап с отдельным ACK: оно меняет числа на живых экранах.

**Семантика.** Product COGS = закупка + расходы в Китае + таможня + доставка **до** фулфилмента. НЕ входят: хранение ФФ, сборка, разборка, маркировка, отгрузка ФФ, доставка ФФ → склад маркетплейса, расходы кабинета WB, ЗП, аренда, банк, налог. Себестоимость ФФ-собранного набора **выводится** как сумма компонентов на дату; стоимость сборки в неё не входит. Импортный готовый набор «руки+тело» до 2025-05-01 — самостоятельная неделимая единица 429 ₽ и суммой компонентов не заменяется.

**Marketplace-independent.** Master key — `internal_sku`. Идентификаторов канала в слое нет (проверяется ASSERT B-5). `V_PRODUCT_COGS_EFFECTIVE` зависит только от объектов внутри `evetis_ref`. Проверка покрытия событий WB-специфична и вынесена в `sql/ref/pr_ref_cogs_validation.sql`, а не во вью. Зафиксировано ограничение: реконструкция оптимизирована под WB-контур; движения через Ozon, Л'Этуаль и другие каналы в этот этап не восстанавливались.

**Fail-closed.** Непрерывное календарное покрытие сознательно **не требуется**: `UNKNOWN COGS ≠ 0`. Если на событие не приходится ровно один интервал — `cogs_rub = NULL` и все производные after-COGS метрики грейна NULL, никогда 0. Спроектированный разрыв один: `EVT-HC-BODY-300` и следом производный `EVT-SET-HAND-BODY` не имеют интервала после 2026-04-26 — SKU выбыл, физического остатка нет. Решение владельца: интервалы не открывать, будущая партия получит собственный интервал со своей себестоимостью и датой.

**Проверено.** 33 исполняемых ASSERT (A/B/C/D/R4/R5/E-4) — PASS. Event coverage через unified resolver: **40 110 событий 2024-09-07…2026-08-26, 100 % с ровно одним разрешением**, ноль с нулём совпадений, ноль с двумя. Baseline соседних слоёв не изменился: `wb_raw` 56 объектов, `wb_mart` 35, `MART_SKU_DAILY` 7 477 строк, `REF_COST_MAP` 19 правил. Датасетов в проекте 3 → 4.

**Boundary lineage.** Одна forensic-граница раскладывается на два конца смежных интервалов четырьмя window-полями плюс `effective_from_transition_id` / `effective_to_transition_id`. Флаги реконструированности разделены по концам, потому что **величина** может быть подтверждена владельцем, а **дата** — нет (COGS-006: 429 ₽ owner-confirmed, дата окончания импортного режима реконструирована). Шесть границ: T1 2025-01-26, T2 2025-03-10, T3 2025-11-01, T4 2025-05-01, T5 2026-03-01, T6 2026-08-01.

🔴 **T6 (сыворотка АКНЕ, 165 → 138) — `MANAGEMENT_RECONSTRUCTED_BOUNDARY`, а не физическая дата перехода партии.** Форензика доказала одновременное существование старой и новой партии после 2026-08-01. Модель v1 сознательно аппроксимирует mixed-batch consumption; полный текст оговорки — в поле `notes` строк COGS-011 и COGS-012.

**Финансовая чувствительность.** Полный разброс исторической Product COGS между краями всех реконструированных окон — 57 822…70 122 ₽ на 8 839 646 ₽, то есть 0,65–0,79 %; 0,30–0,37 п.п. валовой величины. Ни один управленческий вывод от этого не меняется.

**Откат.** ⛔ **RETIRED — DO NOT EXECUTE** (R2D-3a, 2026-09-18): скрипт выведен из эксплуатации и ничего не выполняет — `evetis_ref` стал общим stateful production-датасетом, удалять его как откат нельзя. Исторически: `bash tools/stage3_1a_cogs_rollback.sh [--dry-run]`. `--dry-run` работает без Google Cloud SDK: печатает план, предусловия, точный destructive SQL и постусловия, ничего не выполняет, exit 0. Реальный откат требует `bq`, проверяет baseline и отсутствие внешних зависимостей и останавливается при любом несоответствии. `DROP SCHEMA evetis_ref CASCADE` снимает все четыре объекта; на слой не ссылается ни один объект `wb_raw`/`wb_mart`, поэтому откат полный и production не затрагивает.

**Файлы.** `sql/ref/pr_ref_cogs_history.sql` (сборка + ASSERT, идемпотентен), `sql/ref/pr_ref_cogs_validation.sql` (read-only acceptance), `docs/STAGE3_1A_COGS_REFERENCE_LAYER_2026-08-27.md` (контракт, инварианты, runbook), `tools/stage3_1a_cogs_rollback.sh` (откат).

### 2026-08-27 — Чекпоинт состояния проекта: docs/CURRENT_PROJECT_STATE.md

**Зачем.** Состояние системы было размазано по CHANGELOG, десятку stage-документов, SQL-заголовкам и памяти сессий. Новая сессия не могла восстановить контекст без пересказа. Добавлен единый человекочитаемый чекпоинт, достаточный для перезапуска работы с нуля.

**Что это НЕ.** Не Stage 3, не разработка, не изменение контрактов. Документ только фиксирует уже проверенное состояние; ни один объект BigQuery, Metabase, Apps Script или pipeline не затрагивался.

**Проверено против production 2026-08-27, а не восстановлено по памяти.** Git: `HEAD == origin/main == e902183`, ahead 0, behind 0, дерево чистое. BigQuery: три датасета, `wb_mart` — 17 таблиц, 18 view, 2 процедуры; `MART_SKU_DAILY` 7 477 строк до 2026-08-26; `REF_COST_MAP` 19 правил; `REF_SKU_MASTER` 25 SKU, из них 14 наборов; `V_DASH_KPI_DAILY` 76 колонок, `V_DASH_SKU_DAILY` 60. Metabase v0.63.15.1 OSS: дашборды 2 и 3, карточки 40–71 все 32, коллекции 5/6/7. Все SHA в документе проверены `git cat-file`, все имена production-объектов — `bq show`.

**Stage 3B подтверждён как невыполненный:** `wb_raw.V_ADV_COSTS` указывает на `V_ADV_COSTS_UNION_PREBOOTSTRAP`, таблиц `FACT_ADS_SPEND_ALLOC_DAILY` и `FACT_ADS_SPEND_UNALLOC_DAILY` не существует ни в одном датасете, fail-closed гейт в `sql/mart/pr_mart1_facts.sql:78` закрыт.

**COGS подтверждён как отсутствующий в BigQuery:** объектов с COGS ноль, `REF_COGS` не создан. Источник себестоимости живёт в слое Google Sheets — поля `current_cogs` и `cogs_valid_from` присутствуют в `apps-script/Sheetsschema`, `AuditAndNotes`, `Protections`, работа с наборами в `CostManagement`. Историческая модель к production не готова; ориентировочные значения остаются provisional и фактом не называются.

**Устранённый ранее пробел.** Отставание метаданных Metabase по `V_DASH_SKU_DAILY` (59 полей против 60) пересинхронизировалось при рестарте контейнера 27.08 — сейчас 60 = 60. В известные пробелы внесено как закрытое.

**Зафиксированы правила, ранее жившие только в переписке:** GitHub не синхронизируется автоматически, commit без push остаётся локально, push не выполняется до acceptance владельца; внутренняя память сессии не авторитетна и её перенос между сессиями не гарантирован; репозиторий обязан быть достаточен для восстановления проекта при полной потере этой памяти.

**Ветка `rescue/stash-20260826` описана как исторический снимок, а не кандидат на merge:** её база `b018cb3` не содержит ни одного из коммитов Stage 1.5/1.8/1.9/1.10B/Stage 2, поэтому merge откатил бы работу. Отдельно перечислено, что из неё переносить нельзя (`dashboard_contract_v2.sql`, `.gitignore`) и что уже перенесено (`STAGE4A_PR1_ROLLOUT`, коммит `05e0303`).

Изменены ровно два файла: новый `docs/CURRENT_PROJECT_STATE.md` и эта запись.

### 2026-08-27 — SKU Performance: второй управленческий экран — ЗАВЕРШЁН (Stage 2 + 2.0.1 + 2.0.2)

**Коррекция Stage 2.0.1 (в составе того же изменения).** После визуального аудита собранного экрана исправлены три семантических дефекта — числа при этом не менялись ни в одной метрике.

🔴 *Смешанная база дат на графике.* График «Заказы и выкупы по дням» показывал `orders_gross_qty` (дата заказа) и `buyouts_qty` (дата выкупа) двумя линиями в одних осях. Формулы конверсии в нём не было, но сама форма подачи читается как воронка и противоречит контракту Stage 1.10B. График разделён на card 65 «Заказы и отмены по дням» (обе серии по дате заказа) и новую card 70 «Выкупы по дням» (только дата выкупа). База дат вынесена в описание, подпись оси X и заголовок карточки.

🔴 *Выбранный период не равен фактически доступному.* Добавлена card 71 «Период и покрытие данных SKU» в самом верху экрана: выбранный период, фактические сутки SKU-слоя и покрытие по пяти источникам со знаком ⚠ на неполных слоях. Замер на `past30days` (27.08.2026): выбрано 28.07–26.08 (30 сут), SKU-данные 30 сут, заказы 30/30, продажи 30/30, реклама 30/30, финансы 29/30 ⚠, экономика 29/30 ⚠. Край диапазона проверен отдельно: период по сегодня даёт 31 выбранные сутки против 30 фактических и ⚠ на всех пяти слоях.

🔴 *Сравнение периодов без доказанной сопоставимости.* Раньше Δ и Δ% выводились для всех девяти строк независимо от покрытия окон, из-за чего 29 покрытых суток против 30 давали «−14,1 %» как чистую бизнес-динамику. Теперь для каждой метрики отдельно считается число фактически покрытых суток в каждом окне по её собственному гейту (`orders_covered` для заказов и отмен, `sales_covered` для выкупов и выручки, `ads_covered` для рекламы, `ads AND sales` для ДРР, `contribution_covered` для экономики). Добавлены колонки «База дат» и «Покрытие тек./пред.». Если покрытие окон не совпадает, Δ и Δ% не выводятся — вместо них «н/с». Скрытого приведения 29 суток к 30 не выполняется ни в каком виде. Замер на `past30days`: семь строк 30/30 → Δ выводится, две экономические 29/30 → «не сопоставимо».

Прочее в 2.0.1: в рейтинге подтверждена сортировка `SUM(contribution_pre_cogs_rub) DESC`, ratio переведены на `NULLIF` в знаменателе, скрыты строки SKU с одновременно известными и нулевыми заказами, выкупами, выручкой и рекламой (22 строки вместо 25 на окне A) — неизвестное (NULL) не скрывается никогда, а при явном выборе такого SKU таблица пуста вместо ложной строки нулей. Блок «Требуют внимания» приведён к трём жёстким условиям без порогов: отрицательный доход при выручке > 0; реклама > 0 при нулевой выручке; все заказы периода отменены. Несколько причин для одного SKU дают одну строку с перечислением через «; » — денежные суммы не размножаются (проверено на трёх окнах, дублей SKU 0). Card 67 упрощена до календарных границ двух окон. Описания всех карточек дополнены явной базой дат и оговоркой «Себестоимость товара не вычитается. Показатель не является прибылью.». Фильтр «Товар» получил явное `isMultiSelect: true`; мультивыбор проверен как SUM по выбранным `nm_id`, а не AVG: два SKU — 12 + 176 = 188 заказов и 4 318,00 + 62 218,28 = 66 536,28 ₽ выручки, три SKU — 225 заказов.

Найдена и обойдена ловушка BigQuery: в `HAVING` алиас SELECT затеняет имя колонки, из-за чего `SUM(orders_gross_qty)` резолвится в агрегат от агрегата и запрос падает с `Aggregations of aggregations are not allowed`. Фильтр неактивных SKU вынесен в `WHERE` поверх CTE.

Regex-поиск `buyouts / orders` по SQL всех 18 карточек дашборда — 0 совпадений.

**Stage 2.0.2 — диагностика загрузки и вертикальная плотность.** Карточка «Отменено, шт» на скриншотах показывала серый skeleton вместо значения. Дефекта нет: 5 запусков подряд с параметрами дашборда дают `52` во всех пяти, латентность 3,8–6,2 с, ошибок нет; структурно карточка 57 совпадает с соседними 56 и 58 во всём, кроме имени агрегируемой колонки. Причина — общая латентность дашборда: при одновременном запуске всех восьми KPI разброс внутри круга ~1,4 с, и самая медленная карточка меняется от круга к кругу (первый круг — 57 за 7,20 с, второй — 56 за 5,66 с), а на «холодном» запуске карточки 56 зафиксирован таймаут 30 с — той самой, которая на скриншоте отрисовалась нормально. Skeleton видит та карточка, которая на момент снимка ещё не вернула результат. Изменений не вносилось; кэш результатов сознательно не включался — это изменение поведения, а не исправление дефекта.

Вертикальная плотность: `size_y` карточки 71 и 67 уменьшены с 4 до 3, карточки 69 — с 6 до 4. Карточки 40 и 41 оставлены на 3 (уже минимум для таблицы в одну строку), карточка 68 — на 11: при `h=7` видно 6 строк из 9, при `h=11` — все 9, то есть 11 и есть минимум, а уменьшение вернуло бы обрезку. `h=2` для таблицы в одну строку исключён: в первом круге при нём обрезались и карточка 71 с семью колонками, и карточка 67 с двумя короткими — дело не в переносе заголовков, а в самой высоте. Высота дашборда 58 → 54 строки сетки, строки нижележащих карточек пересчитаны: перекрытий 0, пустых строк 0. Определения карточек 56–71 (SQL, visualization_settings, описания) в Stage 2.0.2 не менялись — только раскладка дашборда.

**Правки по результатам визуального QA.** Первый круг скриншотов выявил три дефекта отрисовки при верных данных. Карточки 71 «Период и покрытие данных SKU» и 67 «Сравниваемые периоды» при `size_y = 2` показывали только шапку — строка значений уходила под нижнюю границу; высота увеличена до 4. Карточка 68 при `size_y = 7` показывала 6 строк из 9, и две экономические строки с пометкой «не сопоставимо» — ровно те, ради которых делалась коррекция — оказывались ниже сгиба; высота увеличена до 11. Рейтинг (11 колонок) и «Требуют внимания» (9 колонок) не помещались в `width: fixed` (~1280 px): колонка «Доход до себестоимости», по которой таблица отсортирована, уходила за правый край, и владелец видел рейтинг, не видя основания сортировки. Дашборду 3 выставлено `width: full`; состав колонок не сокращался. Executive (dashboard 2) остаётся `fixed` и не затронут. Строки раскладки пересчитаны — наложений и разрывов нет.

**Фоновый прирост данных между сборкой и коррекцией.** Отработал штатный планировщик: `FACT_ORDERS` 4 410 → 4 426, `FACT_SALES` 4 090 → 4 103, `FACT_FINANCE` 205 381 → 205 457, `FACT_ADS_SKU_DAILY` 5 752 → 5 767, `MART_SKU_DAILY` 7 452 → 7 477 (`max_day` 2026-08-25 → 2026-08-26). sha256 обеих процедур, `REF_COST_MAP` (19) и число вью (18) не изменились — это приход новых суток, а не изменение пайплайна. Контрольные окна A и B приростом не затронуты: все 12 значений совпали до копейки.


**Что сделано.** Создан дашборд 3 «EVETIS · WB SKU Performance» в новой коллекции 7 «02 SKU Performance» (под существующей «EVETIS Analytics»), 16 новых карточек 56–71 (14 в Stage 2 + 2 в коррекции Stage 2.0.1). Источник — `wb_mart.V_DASH_SKU_DAILY`. Полный дизайн, SQL всех карточек и раскладка — `docs/STAGE2_SKU_PERFORMANCE_2026-08-27.md`.

**BigQuery не изменялся ни одним объектом.** `sql/dash/dashboard_contract_v2.sql` не правился: всё необходимое уже было в `V_DASH_SKU_DAILY` (60 колонок, грейн `day × nm_id`). Executive (dashboard 2, cards 40–55) не изменён ни в одном поле — сверка 16 карточек и дашборда до/после дала 0 изменённых полей. Cards 40 и 41 переиспользованы как dashcards на новом экране; сами карточки не менялись.

**Структура экрана.** Два фильтра — «Период» (`date/all-options`, default `past30days`) и «Товар» (`string/=`, мультивыбор, 25 значений). Пять блоков: актуальность данных → 8 KPI → сравнение с предыдущим периодом → рейтинг товаров → динамика → «Требуют внимания».

🔴 **Конверсия выкупа не считается и на экране отсутствует.** Правило Stage 1.10B получило прямое арифметическое доказательство на поартикульном грейне: окно 01.08–22.08 даёт «Крем УВЛ» 22 брутто-заказа при 28 выкупах (127 %) и «Набор тоник+сыворотка АКНЕ» 5 при 6 (120 %). Числитель считается по дате выкупа, знаменатель — по дате заказа; отношение ломается не только методологически, но и арифметически. График «Заказы и выкупы по дням» несёт две независимые событийные серии с явным предупреждением в описании: расстояние между линиями конверсией не является.

**Доля отмен разрешена** как `SUM(canceled_qty) / SUM(orders_gross_qty)` — обе величины в базе даты заказа. Выведена колонкой в рейтинге и строкой в сравнении периодов.

**Сравнение с предыдущим периодом реализовано под общим date-фильтром.** Границы восстанавливаются из плотного календаря `V_DASH_KPI_DAILY` (2024-09-05 … сегодня, без разрывов): `MIN(day)`, `MAX(day)`, `COUNT(*)`. Проверено — `past30days` даёт ровно 30 суток, `2026-08-01~2026-08-22` даёт 22 суток и предыдущее окно `2026-07-10 … 2026-07-31`. Границы **нельзя** брать из `V_DASH_SKU_DAILY`: её последние сутки `2026-08-25` против календаря до сегодня, и длина окна молча уменьшилась бы. Отдельная карточка 67 показывает оба окна и покрытие каждого: периоды могут быть покрыты неодинаково, и это видно до чтения дельт. Ratio (доля отмен, ДРР, доходность) считаются ratio-of-sums отдельно в каждом периоде и затем вычитаются — результат в процентных пунктах; относительное изменение для них не выводится как бессмысленное.

🔴 **Ограничение Metabase, найденное экспериментально.** Field-фильтр разворачивается в полностью квалифицированное имя колонки (`` `wb_mart.V_DASH_SKU_DAILY`.product_name_short ``): при алиасе таблицы запрос падает с `Unrecognized name`. Во всех карточках витрина указывается без алиаса. Карточка сравнения сканирует витрину один раз — вариант с двумя CTE и скалярными подзапросами на метрику давал 51 с и предупреждение `Number of stages in query is high`, текущий — 6 с.

**Именование.** Использованы «Доход до себестоимости, ₽» и «Доходность до себестоимости, %» — те же названия, что у card 45 и колонок card 52. Вариант «Результат до себестоимости» отклонён: на Executive уже есть card 53 «Результат периода до себестоимости» с другой формулой (`contribution − account_level_total`). Одна формула — одно имя во всей системе.

**«Требуют внимания» построен только на объективных условиях**, порогов не содержит: доход до себестоимости < 0; расход на рекламу > 0 при нулевой выручке. `NULL` под условие не подпадает — неизвестно ≠ проблема. На окне 01.08–22.08 срабатывает ровно один SKU: «Крем Амбра», доход −675,76 ₽ при ДРР 52,8 %. Пороговые правила (ДРР > X, доля отмен > Y) владельцем не заданы и сознательно не придуманы; замеренное распределение за 01.07–25.08 зафиксировано в docs для будущего ACK — ДРР p50 16,1 % / p75 27,8 % / p90 46,9 %, доля отмен p50 11,1 % / p75 19,0 % / p90 22,9 %.

**Фильтр товара** привязан к `product_name_short`, технический ключ `nm_id` сохранён: все карточки группируют по `nm_id` и выводят его колонкой «Артикул WB». Аудит подтвердил биекцию — 25 `nm_id` ↔ 25 имён, коллизий 0 в обе стороны, орфанов 0, `ref_rows_for_nm_id > 1` — 0. При будущей коллизии имён рейтинг покажет две строки, а не сольёт их молча.

**Приёмка.** Грейн `day × nm_id`: 7 452 строки = 7 452 уникальных ключа, дублей 0. SKU-слой = KPI-слой: Δ = 0 по 12 аддитивным метрикам на обоих контрольных окнах. Окно A — заказы 499, отменено 38, нетто 461, выкупы 443. Окно B — 497 / 46 / 451 / 402, выручка 292 302,67, реклама 48 579,56, контрибуция 81 629,92. NULL-семантика: 0 утечек внутрь покрытия, 0 значений вне покрытия, 0 ложных нулей. Рейтинг: 25 строк, Σ заказов 499, Σ дохода 92 628,00 — сходится с KPI. Динамика: 22 точки, Σ 499 / 443 и 290 284,24 / 92 628,00. SKU без активности даёт измеренный ноль по счётчикам и `NULL` по ДРР и доходности — деления на ноль нет.

**Регресс отсутствует.** Cards 42 = 497, 55 = 46, 43 = 402, 44 = 292 302,67, 45 = 81 629,92, 46 = 48 579,56, 49 = 159 814,70, 51 = 33 312,68, 53 = 33 734,41, 54 = 11,54 % на окне B.

**Pipeline не тронут.** sha256 `sp_bootstrap_facts` и `sp_build_mart_sku_daily`, `FACT_ORDERS` (4 410), `FACT_SALES` (4 090), `FACT_FINANCE` (205 381), `FACT_ADS_SKU_DAILY` (5 752), `MART_SKU_DAILY` (7 452, `max_day` 2026-08-25), `REF_COST_MAP` (19), число вью `wb_mart` (18) — идентичны baseline, снятому до изменений. Stage 3B не затронут: `V_ADV_COSTS → V_ADV_COSTS_UNION_PREBOOTSTRAP`, `FACT_ADS_SPEND%` = 0. COGS отсутствует: 0 объектов в `wb_mart`, `wb_raw`, `evetis_communications` и 0 следов в репозитории.

**Реклама остаётся атрибуцией, не биллингом.** На окне 01.08–22.08 атрибуция 33 534,38 ₽ против биллинга `V_ADV_COSTS` 33 536,00 ₽ — расхождение 1,62 ₽ (0,005 %). Ограничение зафиксировано в описаниях карточек.

**Stage 2 закрыт.** Server acceptance — PASS: контрольные окна A и B сошлись до копейки, грейн `day × nm_id` 7 477 = 7 477 уникальных ключей, SKU-слой = KPI-слой Δ = 0 по 12 аддитивным метрикам, 0 ложных нулей и 0 утечек NULL, конверсия выкупа отсутствует (regex-поиск по SQL всех карточек дашборда — 0 совпадений), Executive regression 12/12 при нуле изменённых полей в картах 40–55 и dashboard 2, пайплайн и Stage 3B/COGS не тронуты. Visual acceptance — APPROVED владельцем 2026-08-27 по третьему кругу скриншотов: покрытие, сравнение с пометкой «не сопоставимо», рейтинг по ширине, три графика с разделёнными базами дат и блок «Требуют внимания» подтверждены визуально; текущая минимальная высота карточки 68 принята, косметическая правка footer/table settings по решению владельца не выполняется.

Итог: **dashboard 3 «EVETIS · WB SKU Performance»** в коллекции 7 «02 SKU Performance», 16 карточек 56–71, две переиспользованные карточки Executive (40, 41), 24 dashcard, высота 54 строки сетки, ширина `full`. Объектов BigQuery не создавалось и не изменялось.

**Откат.** `tools/stage2_sku_performance_rollback.sh` (проверен `--dry-run`): архивирует dashboard 3, карточки 56–69 и коллекцию 7, предварительно убедившись, что Executive не затронут. Объектов BigQuery не создавалось.

### 2026-08-26 — Executive: «Заказы» переведены на брутто-семантику + KPI «Отменено» (Stage 1.10 / 1.10A / 1.10B)

**Инцидент.** На окне 2026-08-01 … 2026-08-22 дашборд показывал 461 заказ против 505 в двух официальных выгрузках WB. Выкупы при этом сходились идеально (443 = 443), что и локализовало проблему в orders-контуре.

**Root cause — две независимые причины, ни одна не является дефектом трансформации.**

| Причина | Величина | Суть |
| --- | --- | --- |
| A | **38** | `MART_SKU_DAILY.orders_qty = COUNTIF(NOT is_cancel)` — нетто отмен. WB «Заказали товаров, шт» — брутто. Доказано контрактом самой WB: в выгрузке воронки рядом стоит отдельная колонка «Отменили, шт» = 30. |
| B | **6** | Именованное **WB Funnel vs Statistics Orders API net source discrepancy = −1,19 %**. Двунаправленное: на грейне день×SKU из 540 ячеек расходятся 28, `+18 / −12`. В пайплайне **не корректируется**. |

Полное разложение без остатка: `505 − 6 = 499 (RAW = FACT_ORDERS) − 38 = 461`. Данные полные — `canceled_qty` присутствовала в витрине всё это время, на дашборд просто выводилась нетто-величина под ярлыком «Заказы».

Замечательная регулярность, подтверждающая, что причина B — систематическое смещение между двумя витринами WB, а не потеря: доля −1,19 % совпадает до сотой на двух разных окнах (503→497 и 505→499).

**Что сделано (аддитивно).** В `V_DASH_KPI_DAILY` и `V_DASH_SKU_DAILY` добавлена колонка `orders_gross_qty = orders_qty + canceled_qty`. `orders_qty` и `canceled_qty` **не переопределены** — обратная совместимость сохранена. Грейн не изменился: 721 сутки в KPI-слое, 7 452 строки в SKU-слое.

`IFNULL` намеренно **не применяется**: обе компоненты обращаются в NULL строго одновременно (замер: 0 расхождений гейта), поэтому NULL-пропагация суммы — корректное fail-closed поведение. `IFNULL(...,0)` создал бы ложный ноль на 585 сутках без покрытия заказов.

**Доказательства.** Тождество `orders_gross_qty = orders_qty + canceled_qty = COUNT(FACT_ORDERS)`: 7 452 ячейки день×nm_id, **0 расхождений** по обоим равенствам; 4 407 = 4 407 внутри горизонта витрины (`order_date ≤ build_as_of`). SKU-слой = KPI-слой на всех **721** сутках по всем трём величинам, 0 расхождений. NULL-семантика: 0 утечек, 0 пропусков, **0 ложных нулей**, 585 суток корректно NULL.

**Metabase.** Card 42 → «Заказы, шт» = `SUM(orders_gross_qty)`. Новая card 55 «Отменено, шт» = `SUM(canceled_qty)`. Card 52 «SKU за период»: колонка заказов переведена на брутто, добавлена «Отменено, шт» (8 → 9 колонок). Отдельная карточка «Заказы без отмен» на Executive **не создавалась** — показатель остаётся в контракте, визуально избыточен. KPI-блок перестроен в сетку 3×3, чтобы «Отменено» встало рядом с «Заказы»; исходный порядок карточек сохранён.

**Контрольные значения.**

| Окно | Заказы (брутто) | Отменено | `orders_qty` (нетто) | Выкупы | WB benchmark | discrepancy |
| --- | --- | --- | --- | --- | --- | --- |
| 01.08–22.08 | **499** | **38** | 461 | 443 | 505 | −6 / −1,19 % |
| 27.07–16.08 | **497** | **46** | 451 | 402 | 503 | −6 / −1,19 % |

**Регресс отсутствует.** Card 41 «21/21», 44 = 292 302,67, 45 = 81 629,92, 46 = 48 579,56, 47 = 16,6196 %, 48 = 0, 49 = 159 814,70, 51 «Удержания WB» = 33 312,68, Stage 1.9 cards 53/54 = 33 734,41 / 11,54 %. Card 52: Σ брутто 499 = Σ отменено 38 + Σ нетто 461, сходится с KPI-слоем.

**Pipeline не тронут.** `RAW`, `FACT_ORDERS` (4 410), `FACT_SALES` (4 090), `MART_SKU_DAILY` (7 452, `max_day` 2026-08-25), `REF_COST_MAP` (19 правил), sha256 обеих процедур совпадают с baseline. COGS-колонок 0, Stage 3B не затронут (`FACT_ADS_SPEND%` = 0, Phase B = false).

🔴 **Жёсткое правило для Stage 2, зафиксировано в шапке `dashboard_contract_v2.sql`.** Выкупы существуют в двух несовместимых базах дат: **410** — WB Funnel, когорта по дате заказа; **443** — WB report и наш контур, событие по `sale_date`. Строить конверсию `buyouts / orders`, смешивая базы, **запрещено**: числитель и знаменатель описывают разные множества событий. Корректная конверсия требует явного cohort-контракта — выкупов, привязанных к дате исходного заказа. Такой связки в пайплайне сейчас нет: `FACT_SALES` не несёт `order_date`. Это отдельная проектная задача.

### 2026-08-26 — Executive KPI: «Результат периода до себестоимости» (Stage 1.9)

**Что добавлено.** В публичный контракт `wb_mart.V_DASH_KPI_DAILY` добавлена одна колонка `period_result_pre_cogs_rub` (NUMERIC) и две карточки на дашборде 2 «EVETIS · WB Executive»: **«Результат периода до себестоимости»** (card 53, ₽) и **«Рентабельность до себестоимости»** (card 54, %). Грейн витрины не изменился — 721 строка на 721 сутки, одна строка в сутки.

**Зачем.** Существующая card 45 «Доход до себестоимости» показывает `contribution_pre_cogs_rub` — выручку продавца за вычетом сбора маркетплейса, логистики SKU и атрибутированной рекламы. Расходы уровня аккаунта (хранение, удержания, приёмка, штрафы, компенсации) в неё по контракту не входят, и владелец видел на одном экране 81 629,92 ₽ «дохода» рядом со структурой затрат на 258 568,26 ₽, построенной на другом наборе статей. Новая метрика замыкает этот разрыв.

**Формула.**
```
period_result_pre_cogs_rub =
  IF(contribution_covered AND finance_covered,
     contribution_pre_cogs_rub − account_level_total_rub,
     NULL)
```
`account_level_total_rub` определяется предикатом `NOT is_sku_row`, а не перечислением категорий: новая категория WB попадёт в него автоматически. Проверено на всех 721 сутках — шесть именованных компонентов (`storage`, `deduction`, `acceptance`, `penalty_account`, `reimbursement_account`, `other_account`) разбивают его точно, расхождений 0. `reimbursement_account_rub` сохраняет знак кредита: отрицателен на 705 сутках из 705 ненулевых.

**Двойной гейт — осознанный.** Слагаемые берутся из разных условий покрытия: `contribution_covered` = sales ∧ ads ∧ фактическое наличие финансовых строк; `finance_covered` = сутки внутри финансового интервала. Нужны оба: на 585 сутках с `finance_covered = TRUE` и `contribution_covered = FALSE` метрика с одним гейтом молча превратилась бы в «минус расходы уровня счёта» без выручки. Замер: 2 суток оба FALSE → NULL, 585 суток → NULL, 134 суток оба TRUE → значение. Ложных нулей 0, утечек 0.

**Ratio-колонки не добавлялись** — по действующему правилу контракта («Ratio-колонок нет… AVG(ratio) — другая величина; замер 20.08: ratio-of-sums 15,37 % против AVG 15,77 %»). Процент считается потребителем как `SAFE_DIVIDE(SUM(period_result_pre_cogs_rub), SUM(sales_revenue_seller_base_rub))`, то есть ratio-of-sums, ровно как ДРР в card 47.

**Двойной счёт исключён и доказан.** Сверка за контрольный период: `finance_long_total` 124 915,91 = account-level 47 895,51 + SKU-level 77 020,40, где SKU-блок = логистика 29 605,33 + wb_reward 42 584,09 + эквайринг 8 989,79 + SKU-возмещения −4 158,80. В метрику входят только логистика (через контрибуцию) и весь account-блок. `wb_reward`, эквайринг и SKU-возмещения на 47 415,08 ₽ повторно **не** вычитаются: по контракту PR-B2 они уже внутри спреда `marketplace_fee_rub` = 132 487,86 ₽.

**Контрольные цифры 2026-07-27 — 2026-08-16.** Выручка 292 302,67 − сбор маркетплейса 132 487,86 − логистика 29 605,33 − реклама 48 579,56 = контрибуция 81 629,92; минус расходы уровня счёта 47 895,51 (хранение 8 905,24 + удержания 33 312,68 + приёмка 0,00 + штрафы 6 320,00 + компенсации −642,41 + прочее 0,00) = **33 734,41 ₽**, рентабельность **11,54 %**. Проверено также на одних сутках (16.08: −8 085,18 ₽), на всём диапазоне (771 323,48 ₽ по 134 покрытым суткам) и на непокрытых сутках (NULL, без деления на ноль).

**Это НЕ прибыль.** Себестоимость товара (Stage 1.3 не закрыт — `REF_COGS` в BigQuery отсутствует) и налоги в метрику не входят. Формулировки «прибыль», «чистая прибыль», «операционная прибыль», «EBITDA» в названиях и описаниях сознательно не используются.

**Регресс отсутствует.** 13 метрик витрины и 11 карточек дашборда сохранили значения до копейки: заказы 451, выкупы 402, выручка 292 302,67, сбор 132 487,86, логистика 29 605,33, реклама 48 579,56, контрибуция 81 629,92, к перечислению 159 814,70, удержания 33 312,68, хранение 8 905,24, штрафы 6 320,00, wb_reward 42 584,09. Card 45 не менялась. Знаковая семантика Stage 1.5 не затронута.

**Pipeline не тронут.** `RAW`, `FACT_*`, `MART_SKU_DAILY` (7452 строки, `max_day` 2026-08-25), `REF_COST_MAP` (19 правил), `sp_bootstrap_facts` и `sp_build_mart_sku_daily` — sha256 совпадают с baseline. Stage 3B не затронут: `V_ADV_COSTS` не переключён, таблиц `FACT_ADS_SPEND%` — 0.

### 2026-08-26 — Fix: знаковая нормализация REF_COST_MAP + возврат MART-процедуры на production-совместимую линию (Stage 1.5 / 1.6)

**Что обнаружено (Stage 1.4, acceptance-аудит 27.07–16.08).** Сверка официальных еженедельных финотчётов WB против витрины выявила два расхождения при том, что остальные 8 категорий затрат сходились до копейки. `deduction_rub` в `V_DASH` и на карточке 51 показывал **79 168,68 ₽** против **33 312,68 ₽** по документам WB; `wb_reward_rub` — **47 452,07 ₽** против **42 584,09 ₽**.

**Причина.** `V_WB_FINANCE_AMOUNTS_LONG_MAPPED` применяет `ABS()` **построчно** к записям, помеченным в `REF_COST_MAP` как `COST`. Для однознакового поля это безвредно, для знакопеременного — уничтожает знак: кредит превращается в расход, а итог растёт на `2 × |сумма противознака|`. Семантика подтверждена самим документом WB: у отрицательных «Удержаний» в поле `Виды логистики, штрафов и корректировок ВВ` записано «Возврат неиспользованного остатка аванса за услугу "Баллы за отзывы"» (−2 928,00) и «Добровольная выплата за товары, пострадавшие в результате обстоятельств непреодолимой силы» (−20 000,00) — это деньги в пользу продавца. У отрицательных строк `Продажа/commission_amount` отрицателен и сам процент `Итоговый кВВ без НДС, %`, то есть это штатное отрицательное вознаграждение по конкретной продаже.

**Полный знаковый аудит истории** выявил **4** знакопеременные пары в ABS-ветках, а не заявленные две. Все переведены в уже существующую ветку `ADJUSTMENT` (`x * field_normalization_sign`), которая знак сохраняет — ту же, на которой корректно работала «Коррекция хранения». Формула `LONG_MAPPED` не менялась.

| op_key / amount_field | было | стало | искажение за историю |
| --- | --- | --- | --- |
| Продажа / commission_amount | `COST`, sign `-1` | `ADJUSTMENT`, sign `+1` | 2 231 127,66 ₽ |
| Удержание / deduction | `COST`, sign `1` | `ADJUSTMENT`, sign `1` | 307 917,84 ₽ |
| Пересчет платной приемки / acceptance | `COST`, sign `1` | `ADJUSTMENT`, sign `1` | 4 000,00 ₽ |
| Штраф / penalty | `COST`, sign `1` | `ADJUSTMENT`, sign `1` | 548,00 ₽ |

Остальные 15 правил проверены и не тронуты: `logistics`, `storage`, `reimbursements`, `acquiring`, `loyalty` — либо однознаковые, либо уже в `ADJUSTMENT`.

**Fail-closed guard (`fix #5` в `sp_build_mart_sku_daily`).** Запрещает знакопеременную пару в ветке `COST`/`CREDIT`. Негативный тест на эмуляции дофиксовой карты: ASSERT падает и называет все 4 пары. На текущей карте — 0 нарушений.

**Затронуто.** `wb_mart.REF_COST_MAP` (UPDATE 4 строк), `sp_build_mart_sku_daily` (+ASSERT), пересборка `MART_SKU_DAILY` тем же `build_as_of = 2026-08-25`. `FACT_FINANCE`, `FACT_SALES`, `FACT_ORDERS` и RAW **не трогались** — сырые знаковые значения сохранены. Структура колонок витрины **не менялась**. SQL карточек Metabase не редактировался: карточка 51 исправилась сама как pass-through.

**Контрольные цифры после фикса (27.07–16.08).** Цепочка WB XLSX → `FACT_FINANCE` → `LONG_MAPPED` → `V_DASH` → Metabase даёт delta 0,00 для обеих метрик: удержания **33 312,68**, wb_reward **42 584,09**. Не изменились: заказы 451, выкупы 402, выручка 292 302,67, сбор маркетплейса 132 487,86, логистика 29 605,33, хранение 8 905,24, штрафы 6 320,00, к перечислению 159 814,70, реклама 48 579,56, **контрибуция 81 629,92** (формула PR-B2 не содержит ни `deduction`, ни `wb_reward`). Производные сдвинулись согласованно: `account_level_total` 93 751,51 → 47 895,51, `finance_long_total` 175 639,90 → 124 915,91, `mart_carried` 77 057,40 → 72 189,42. SKU↔KPI: 13 метрик, все Δ 0,00; грейн 525 = 21 × 25, сирот 0.

⚠️ **Историческое последствие, согласованное с владельцем.** `wb_reward` за всю историю меняет знак: +1 400 787,96 → −830 339,71 ₽. Это верно по WB (знак смешан в каждом месяце с 2024-09), метрика не выводится на дашборде 2 и не входит в формулу контрибуции.

---

**Stage 1.6 — deployment drift.** При выкате guard'а обнаружено, что репозиторий и production разошлись: развёрнутая `sp_build_mart_sku_daily` соответствовала линии `8290672` (PR-B2), тогда как HEAD содержал `e30f668` «feat(ads): prepare billed spend allocation contract (#116)». HEAD потребляет `wb_mart.FACT_ADS_SPEND_ALLOC_DAILY`, которой в production **нет**; сам commit-message #116 объявляет change-set «prepared but remains blocked from production deployment until Stage 3B.1 Phase B cutover». Опасность в том, что процедура при этом **создаётся успешно и падает только на `CALL`** — то есть тихо подменяет рабочую витрину неработоспособной.

**Решение.** `sql/mart/pr_mart2b_sku_daily.sql` возвращён на production-совместимую линию `8290672` + guard `fix #5`. Развёрнутое тело процедуры и файл теперь совпадают побайтово (24 570 симв.). Работа Stage 3B **не удалена и не потеряна** — в шапке файла зафиксированы точки восстановления: `git show e30f668`, `docs/ADS_SPEND_STAGE3B_2026-08-20.md`, `sql/mart/pr_mart1_facts.sql §1.7` (производитель таблицы), `ads_spend_reconciliation_v1.sql`, `ads_spend_stage3b_validation.sql`, плюс порядок возврата после Phase B cutover.

**Остаточный дрейф, требующий решения владельца.** `sql/mart/pr_mart1_facts.sql` на HEAD также содержит неразвёрнутую часть #116 (создание `FACT_ADS_SPEND_ALLOC_DAILY` и `FACT_ADS_SPEND_UNALLOC_DAILY`); развёрнутая `sp_bootstrap_facts` от 17.08 их не содержит. Файл самодостаточен и деплоится, но остаётся сознательно gated до Phase B — в этом стейдже не трогался.

**Гигиена.** `.playwright-mcp/` добавлен в `.gitignore` (артефакты браузера вне Git).

### 2026-08-17 — Fix: грейн FACT_STOCKS_SNAPSHOT переведён на `warehouse_key` (ветка fix/mart-stocks-warehouse-key)

**Инцидент.** 17.08 два последовательных прогона `wb-mart-prod` (`wb-mart-prod-b4jdd` 06:00 и `wb-mart-prod-t487f` 08:00) прошли `freshness_gate` = OK и упали внутри `sp_bootstrap_facts` за 31 с с одинаковой ошибкой `FACT_STOCKS_SNAPSHOT: NULL grain/partition`. Витрина стоит на `target_date = 2026-08-15`.

**Причина — не дефект, а несогласованная смена контракта.** 16.08 WB обезличил склад отгрузки, и T6 стал отдавать `warehouseId = -999999`. Правка лоадера от 16.08 (`WbStocksSnapshot.gs`, `wbStocksWarehouse_()`) сознательно трактует это как **сентинел «склад не раскрываем», а не как идентификатор**: сырое значение уходит в новую колонку `warehouse_code STRING`, а `warehouse_id INT64` остаётся **NULL** — чтобы `-999999` не притворялся настоящим id склада. Решение правильное, но producer при этом переехал на новый ключ грейна, не объявив этого, а consumer `sp_bootstrap_facts` (деплой 13.08) остался на `warehouse_id`. Итог: 46 строк (23 за 16.08 + 23 за 17.08) с NULL в грейне, и fail-closed ASSERT завалил сборку.

**Замер источника (read-only, вся история 30 суток):**

| snapshot_date | строк | `warehouse_id IS NULL` | `warehouse_code` пуст | складов |
|---|---|---|---|---|
| 2026-08-17 | 23 | 23 | 0 | 0 |
| 2026-08-16 | 23 | 23 | 0 | 0 |
| 2026-08-15 | 241 | 0 | 241 | 39 |
| ≤ 2026-08-14 | ~240/сут | 0 | все | 30–37 |

**Правка — на стороне consumer-а.** Грейн `FACT_STOCKS_SNAPSHOT`: `snapshot_date × nm_id × warehouse_id (INT64)` → `snapshot_date × nm_id × warehouse_key (STRING)`, где

```sql
warehouse_key = COALESCE(NULLIF(warehouse_code, ''), CAST(warehouse_id AS STRING))
```

Ключ покрывает обе эпохи: до 15.08 включительно — числовой id при пустом `code`, с 16.08 — наоборот. Тип STRING выбран потому, что WB уже прислал непрозрачное значение и может прислать нечисловое; возврат `-999999` в `warehouse_id` через COALESCE был отклонён — он вписал бы выдуманный склад в факт-таблицу навсегда.

**Изменение структуры колонок FACT.** Добавлена `warehouse_key STRING` (позиция 3). `warehouse_id INT64` **остаётся** в таблице как справочная колонка (NULL с 16.08) — на ней построена вся история до 15.08, включая расчёт сгоревших остатков. `CLUSTER BY nm_id, warehouse_key` в BUILD и в publish. Физика (1 partition + 2 cluster) не изменилась, ASSERT через `INFORMATION_SCHEMA` не трогали. Потребителям разреза по складу брать `warehouse_key`.

⚠️ **Сигнатура ошибки изменилась** вместе с типом грейна: `'FACT_STOCKS_SNAPSHOT: NULL grain/partition'` → `'FACT_STOCKS_SNAPSHOT: NULL/empty grain or NULL partition'` (как у FACT_ORDERS/FACT_SALES, где грейн строковый) и `'…(snapshot_date,nm_id,warehouse_id) not unique'` → `'…(snapshot_date,nm_id,warehouse_key) not unique'`. Мониторинг и алерты по тексту ошибки надо перечитать.

**Доказательства до выката (read-only на проде):**

- новый ключ на всей истории: **5 637 строк = 5 637 distinct, 0 NULL** — уникален и не-NULL на обеих эпохах;
- **регрессия истории: 0 расхождений.** FULL JOIN нового BUILD с опубликованной `FACT_STOCKS_SNAPSHOT` по `(snapshot_date, nm_id, warehouse_key)` на партициях ≤ 15.08: 5 591 против 5 591, ни одной строки с расхождением `quantity` / `in_way_to_client` / `in_way_from_client`. Правка добавляет два недостающих дня и **не переписывает историю**;
- все четыре ASSERT блока 1.3 прогнаны на реальных данных и проходят.

**Усиление по итогам аудита (ред. 2, 17.08).** Две правки, добавленные до PR:

1. **`ANY_VALUE` перестал быть предположением.** Однозначность `warehouse_id` внутри `warehouse_key` НЕ следует из построения ключа — несколько RAW-строк теоретически могут нести один `warehouse_code` и разные `warehouse_id`, и `ANY_VALUE` молча станет недетерминированным. Добавлены два ASSERT **на RAW до агрегации** (в BUILD нарушение уже неразличимо): `'FACT_STOCKS_SNAPSHOT: multiple warehouse_id per warehouse_key'` и `'…: multiple descriptive values per warehouse_key (name/region/sku)'` — второй покрывает остальные `ANY_VALUE`-колонки (`warehouse_name`, `region_name`, `internal_sku`, `sku_match_status`). ⚠️ Внутри обязателен `FORMAT('%t', x)`: голый `COUNT(DISTINCT)` игнорирует NULL, и группа `{NULL, 5}` прошла бы как однозначная — а это ровно тот случай, который ловим. Замер на всей истории: **0 нарушений по всем пяти колонкам**; попутно выяснилось, что `max` RAW-строк на группу = **1**, то есть сегодня `GROUP BY` не схлопывает ничего (у наших SKU один `chrt_id`) — агрегация заработает по-настоящему, когда появится размерный ряд.
2. **Проверка 4a стала настоящим гейтом.** Была диагностическим `SELECT` с комментарием «должен быть 0» — то есть описывала себя как защиту, не будучи ею. Теперь `ASSERT … = 0 AS 'STOCKS: warehouse_id and warehouse_code both empty'`. Диагностическая разбивка по датам оставлена рядом, добавлена **4b** — разбивка нарушений по колонкам, чтобы при срабатывании ASSERT сразу видеть виновника. Проверено, что гейт безопасен на полном объёме RAW: 5 907 строк, 36 снапшотов, **все COMPLETE** (fail-closed лоадера держит — частичных записей от упавших снимков в RAW нет), `both_empty = 0`.

⏭️ **Принято, но сознательно отложено: namespace ключа** вида `id:123456` / `code:-999999`. `warehouse_id` и `warehouse_code` — разные пространства идентификаторов, и голая строка теоретически допускает коллизию числового id со строковым code. Сегодня коллизий нет (5 637 = 5 637 distinct), а префикс означает переписывание ключа во всей истории — цена выше пользы, пока WB отдаёт один непрозрачный код. Вернуться, если появится второй. Зафиксировано комментарием в блоке 1.3, чтобы вопрос не потерялся.

**Данные не пострадали.** Fail-closed отработал как задумано: BUILD упал до publish, опубликованная `FACT_STOCKS_SNAPSHOT` осталась целой на 15.08 (5 591 строка, 0 NULL в `warehouse_id`). Откат не требуется. Радиус поражения проверен: единственный потребитель `FACT_STOCKS_SNAPSHOT` вне самой процедуры — `sql/mart/dashboard_layer_v1.sql`, и он берёт только `MAX(snapshot_date)` и `MAX(built_at)`; на `warehouse_id` не завязан никто. `WB_STOCKS_SNAPSHOTS_BAK_20260816` для диагноза не понадобился — это бэкап манифеста (6 строк), схема совпадает с текущей байт в байт, структурное отличие сидит в `RAW_WB_STOCKS`.

Отдельный ПЕРЕ-bootstrap не нужен: FACT-таблицы собираются `CREATE OR REPLACE`, штатный прогон `wb-mart-prod` пересоздаст таблицу с новой схемой.

Файлы: `sql/mart/pr_mart1_facts.sql` (блок 1.3, publish, шапка), `sql/mart/pr_mart1_validation.sql` (проверка 4 переведена на новый ключ + новая проверка 4a: `warehouse_id` и `warehouse_code` не должны быть пустыми одновременно НИКОГДА).

🔴 **Урок метода: смена ключа грейна на стороне producer-а — это изменение публичного контракта, даже если новая колонка добавлена аддитивно.** Лоадер 16.08 добавил `warehouse_code` и обнулил `warehouse_id`, ничего не сломав у себя — все его собственные проверки прошли (23/23/23). Сломался потребитель через сутки, и поймал это не producer, а ASSERT витрины. Правило: при смене ключа грейна в RAW обязательно проходить по списку потребителей грейна до выката, а не после.

### 2026-08-11 — PR-Mart3b-3: Cloud Scheduler витрины `wb-mart-prod` (ветка feat/mart3b-3-scheduler)

Последний недостающий элемент облачной цепочки витрины. `wb-mart-prod` проходил зелёным с 10.08 (`MART_RUNS` COMPLETE, target_date 2026-08-09, mart_rows 7012, `lease_only_no_mart=FALSE`, `exit(0)`), но запускался **вручную** — то есть `MART_SKU_DAILY` была свежа ровно до дня последнего ручного запуска.

`scheduler.tf`: `google_cloud_scheduler_job "wb_mart_prod"` — OAuth от `sa-scheduler-prod`, POST на Run Admin API `…/jobs/wb-mart-prod:run`. **Имя обязано быть `wb-mart-prod`**: `scheduler-control.yml` собирает имя как `"<loader>-<environment>"`. Создаётся `paused = true` + `ignore_changes = [paused]` — конфиг принадлежит Terraform, состояние pause/resume принадлежит `scheduler-control.yml`, иначе очередной apply мог бы остановить рабочий загрузчик.

**Расписание `0 7,9,12,16 * * *` Europe/Moscow выбрано по данным, а не по интуиции.** Новый `sql/mart3/pr_mart3b3_freshness_readiness.sql` прогоняет freshness-gate (LATEST-ATTEMPT) по `V_INGEST_HEARTBEAT` для каждого часа МСК за 7 полных суток 03–09.08.2026. Результат опроверг исходное предположение «источники подтягиваются позже»: источники готовы уже к **~05:11 МСК** (лимитирует ads: старт 05:07 → COMPLETE 05:11), часы 06:00–10:00 и 12:00–23:00 зелёные 7/7, а **11:00 — единственный красный час в сутках, 0/7**. Причина: hourly-loader sales стартует в 10:22 и падал **7 раз из 7** с WB HTTP 429 «Limited by global limiter, per seller»; семантика LATEST-ATTEMPT превращает это в ровно часовое окно красноты 10:2x→11:2x (следующая успешная попытка — 11:22). Поэтому 10:00/11:00 исключены, а окна разнесены по обе стороны отказа: 07:00 основное (с зазором от Apps Script-окна триггера ads `atHour(5)`, который может сработать в любой момент 05:00–06:00), 09:00 резерв до отказа sales, 12:00 первый безопасный час после восстановления, 16:00 глубокий фолбэк.

**Границы доказательства зафиксированы в дизайн-документе:** история `INGEST_RUNS` начинается 02.08 (PR#82), поэтому окно наблюдения — 7 суток, а не запрошенные аудитом 14–30; **ads делает ровно одну попытку в сутки** (hourly-ретраев нет), поэтому при падении ads ни одно окно дня витрину не спасёт — это задача алертов (PR-Mart3b-5) и ретрая ads-триггера, а не расписания; эффект PR #87 в проде **не подтверждён** — отказ sales 10:22 воспроизводился и 10.08, контроль — запрос Q4 в новом SQL.

`retry_config.retry_count=1` безопасен и НЕ дублирует `max_retries=0` у Job'а: вызов `:run` асинхронный (200 = execution создан, исход прогона Scheduler не видит), поэтому retry Scheduler повторяет только неудавшийся *вызов API*; дубль-execution отсекается lease по свежему STARTED. `max_retries` Job'а остаётся 0: task-retry повторяет task в ТОМ ЖЕ execution → тот же `run_id` → `MART_RUNS_CONFLICT`.

`iam.tf`: `roles/run.invoker` для `sa-scheduler-prod` на Job `wb-mart-prod` — поресурсно. Без этого биндинга Scheduler молча падал бы по 403. Новых проектных ролей не выдаётся: `roles/cloudscheduler.admin` у `sa-terraform-apply` уже есть.

`scheduler-control.yml`: входы переведены в `type: choice`; добавлен **fail-fast первым шагом** — комбинация `loader=wb-mart` + `environment != prod` отвергается ДО WIF-аутентификации. `mart` помечен `prodOnly` в реестре, Terraform создаёт только `wb-mart-prod`, поэтому `wb-mart-shadow` не существует никогда; без проверки оператор получал невнятный `NOT_FOUND` от gcloud уже после того, как workflow взял привилегированный `sa-terraform-apply`.

В приёмку добавлен конкурентный тест lease: параллельный `gcloud run jobs execute` без `--wait` обязан дать `guard_skip reason=ALREADY_RUNNING`, а повтор после завершения — `reason=COMPLETE`. Снятие паузы — PR-Mart3b-4; алерты ERROR/SLA — PR-Mart3b-5. Дизайн и критерии приёмки — `docs/MART_PR3B3_SCHEDULER_2026-08-11.md`.

### 2026-07-16 — Фаза E: production-загрузчик остатков (ветка phase-e-stocks-loader)

Первый шаг операционной видимости. Источник — **T6** `stocks-report/wb-warehouses` (плоский снимок, grain `snapshot × nmId × chrtId × warehouseId`); **T5** `warehouse_remains` — НЕблокирующий контроль суммы физ. остатков. Период — `today..today` Europe/Moscow (B2 доказал: `currentPeriod` не влияет на снимок). Ключ доказан probe: 155 строк = 155 distinct = 0 дублей; Σфиз T6=T5=4565.

Новый `WbStocksBigQuery.gs` (BQ-слой): `RAW_WB_STOCKS` (append-only, партиция `_snapshot_date`, кластер `nm_id/warehouse_id`; **без** `processed_status/error_message` — ошибка снимка живёт в manifest) + manifest `WB_STOCKS_SNAPSHOTS` (источник истины: STARTED/COMPLETE/ERROR + метрики) + `V_WB_STOCKS_CURRENT` (строки RAW только последнего **COMPLETE** снимка `ORDER BY completed_at DESC, snapshot_id DESC`). Нативные типы (TIMESTAMP UTC ISO, DATE бизнес-дня МСК, `unmatched_nm_ids` JSON-строкой). **C3:** свой детерминированный load-wrapper `wbStocksBqLoadDeterministic_` — batch jobId `STOCK_<snapshot_id>_BATCH_<n>`; при дубликате jobId не вставляет заново, а ждёт DONE. Дополнительно (аудит PR#62): при ЛЮБОЙ ошибке `Jobs.insert` (timeout/сетевая неопределённость) перед retry/throw проверяем существование job по детерминированному jobId (`wbStocksBqJobExists_` → `Jobs.get`): job есть → не дублируем; точно not-found → повтор; проверить не смогли → fail closed. Это критично и для `MANIFEST_START` (иначе STARTED-строка могла записаться, а `_manifestStarted` остаться false → никогда не финализируется). **C2:** DML-хелпер `wbStocksBqDml_` — сперва дожидается `jobComplete=true` (`getQueryResults` по jobId) и проверяет `errorResult` (`Jobs.get`), и только потом читает `numDmlAffectedRows` (Jobs.query может вернуть `jobComplete=false`); финал `wbStocksBqManifestFinalize_` — `UPDATE ... WHERE snapshot_id=? AND status='STARTED'` с обязательной проверкой `==1`. Общие `bqLoadRows_/bqQuery_` НЕ трогали. `wbStocksBqInitC0()` — smoke без WB API (sink+таблицы+вью, fail-closed rollback).

Новый `WbStocksSnapshot.gs` (оркестрация): `runWbStocksSnapshot()`+ядро по порядку **C1–C2**: общий `ScriptLock` (в одном Apps Script проекте другого нет; суточный каденс это допускает) → sink ON? (**OFF → runtime ERROR без manifest**) → ensure RAW+manifest → `snapshot_id=STOCK_SNAP_yyyyMMdd_HHmmss_<uuid8>`+`started_at` → **manifest STARTED (до fetch)** → T6 fetch (429→пауза 21с) → **валидация всего пакета до записи** (типы nmId>0/chrtId/warehouseId≥0/quantity·inWay≥0 целые; ключ уникален; **пустой T6 = ERROR**) → нормализация + SKU-привязка по nmId (unmatched → пустой `internal_sku`, список в manifest) → T5-контроль (не блокирует: `OK`/`MISMATCH`+delta/`T5_UNAVAILABLE`) → RAW append → **пост-COUNT** (`COUNT(*)==expected` И `COUNT(DISTINCT nm|chrt|wh)==expected` И `COUNTIF(snapshot_id NULL/'')==0`) → manifest COMPLETE/ERROR. Статусы `OK`/`SKIPPED_LOCKED`/`ERROR`; частичная запись → manifest НЕ COMPLETE → VIEW остаётся на прошлом снимке. Дневной триггер `wbStocksInstallDailyTrigger()` `everyDays(1).atHour(6).nearMinute(30)` (~06:30 МСК, разнесён от hourly), идемпотентно `0→1/1→1/2+→1`. Sheet `IMPORT_LOG_STOCKS` — только best-effort (книга у лимита; VIEW/monitor от него не зависят).

Легаси листовой `WbStocksLoader` НЕ трогали (BQ-first, отдельные файлы). Продажи/заказы/финансы/рекламу и их RAW/вью — не затрагивали. `node --check` пройден. Apps Script/триггер — после ручной приёмки: `wbStocksBqInitC0()` → `runWbStocksSnapshot()` (R1) → повтор (R2) → fail-closed (R4 T6/R5 T5/R6 mismatch) → `wbStocksInstallDailyTrigger()`.

### 2026-07-16 — B2: проверка семантики периода T6 в probe (ветка test/stocks-t6-period-semantics)

Аудит плана загрузчика остатков принял направление (канон T6, контроль T5), но выставил блокер B2: до production нельзя фиксировать `currentPeriod` T6 на тестовых датах мая — совпадение Σфиз с текущим T5 (4565) само по себе не доказывает семантику. `WbStocksProbe`: добавлен Drive-независимый `probeWbStocksT6Periods()` — гоняет T6 три раза (A `2026-05-18..24`, B сегодня, C последние 7 дней) и сравнивает rows · distinctKey · Σquantity(all/физ) · Σв пути · uniqueNmId. Вердикт в лог: идентичны → период не влияет (берём безопасное окно); различаются → период влияет (выбрать окно под текущие остатки, сверить Σфиз с T5); не-200 на «сегодня» → окно ограничено. Хелперы `stocksProbeT6Metrics_`/`stocksProbeT6Fetch_`; Σфиз считается без агрегатного склада `warehouseId=0/«Остальные»`. Токен не логируется, harness не тронут. Меню дополнено пунктом «T6 период-семантика (B2)». `node --check` пройден. Также фиксируется блокер B1 (manifest-таблица `WB_STOCKS_SNAPSHOTS` + VIEW по последнему COMPLETE) — сворачивается в финальный план перед кодом загрузчика.

### 2026-07-16 — Fail-open console-probe остатков (ветка fix/stocks-probe-drive-failopen)

Диагностика источника остатков (T5 `warehouse_remains` / T6 `stocks-report/wb-warehouses`) блокировалась ещё ДО WB API: `probeWbStocksTestOnly()` идёт через `wbApiTestPrepare_()`, который при недоступной Drive-папке (`Permission denied while enabling APIs: drive`) возвращает `BLOCKED` и не доходит до T5/T6. Для диагностики Drive не нужен.

`WbStocksProbe`: добавлен **Drive-независимый** `probeWbStocksConsole(opts)` — обращается к WB напрямую и всё выводит в `console.log`: endpoint, HTTP, тип ответа, число строк, ключи первой строки, 1–3 примера (без токена), уникальные nmId/barcode/склад, `SUM(quantity)`, физ. и псевдо-склады («всего»/«в пути»), ошибки API. Сохранение полного JSON в Drive — ОПЦИОНАЛЬНО (`{saveJson:true}`) и НЕ блокирует: недоступный Drive → только WARNING. Ошибка самого WB API по-прежнему даёт ERROR/PARTIAL. Токен/заголовки не логируются. Переиспользует Drive-free хелперы `WbApiTest*` (токен/HTTP/task/парсинг) — harness `WbApiTestRunner/Utils/Config` НЕ изменён. Точка повторного запуска: `probeWbStocksConsole()` (без аргументов — Drive не трогается). Меню `addWbStocksProbeMenu` дополнено пунктом console-probe. Старый `probeWbStocksTestOnly()` не тронут. `node --check` пройден.

**Живой прогон 16.07:** оба источника OK, физ-остаток сошёлся T5=T6=4565, uniqueNmId=23, unmatched=1. T5 warehouse_remains — 23 строки со вложенным `warehouses[]` (нужно разворачивать); T6 stocks-report/wb-warehouses — 155 плоских строк `nmId·chrtId·warehouseId·warehouseName·regionName·quantity·inWayToClient·inWayFromClient`. **Решение: канон — T6 (плоский, есть стабильный warehouseId + регион), T5 — контроль общей суммы.** Добавлена диагностика ключа T6: distinct `nmId|chrtId|warehouseId`, дубли ключа, quantity>0/=0, спец-склад `warehouseId=0/«Остальные»` (строк+Σ), список unmatched nmId (по T5 и T6). Прогнать перед RAW-загрузчиком: ожидаем distinct key=155, duplicate=0.

### 2026-07-14 — Фаза D2c: Sales Night Reconciliation + общий rate-limit guard (ветка phase-d2c-sales-night-reconcile)

Ночная пересверка продаж/возвратов — закрывает eventual-consistency Sales API (строка может всплыть позже с `lastChangeDate < watermark`, hourly её не увидит) и пропуски от сбоев/429. Это правильное место для **range-wide дедупа** (в hourly он сознательно НЕ делается). watermark пересверка **не двигает** — им владеет hourly.

**Эмпирика ключа дедупа (BigQuery-коннектор, 14.07):** RAW `WB_API_SALES` = 3421 строк → distinct `sale_id` **3345** = distinct `sale_id|TO_HEX(MD5(raw_json))` **3345** (76 физических дублей — точные повторы состояния, идемпотентность). Окно 7 дней (`last_change_date >= 2026-07-07T00:00:00`): 253 строки → **177** уникальных state-ключей (тривиально в память). `last_change_date` — фикс-ISO с `T` → лексикографическое `>=` хронологически корректно (как watermark). Вывод: range-wide ключ состояния `sale_id|md5(raw_json)` доказан; пересверка дописывает только отсутствующие состояния и точные повторы не плодит.

**Обязательное дополнение по аудиту (ChatGPT) — общий 65-сек API cooldown для ОБОИХ путей.** Один `ScriptLock` защищает от одновременности, но НЕ от двух последовательных запросов Sales API в пределах минуты (доказанный runtime 429: hourly завершился и через ~15 сек стартовал nightly — снова вызвал API). Решение: Script Property `WB_SALES_API_LAST_REQUEST_AT_MS` + `wbSalesApiAcquireRequestSlot_()` (`WbSalesReconcile.gs`), вызывается ОБОИМИ путями под уже удерживаемым общим ScriptLock, непосредственно перед `fetchSalesApiData_`: если с прошлой **попытки** < 65 000 мс → `SKIPPED_RATE_LIMIT` без HTTP; иначе timestamp пишется **ДО** fetch (даже 429/500 = попытка к API, участвует в лимите) и выполняется ровно один запрос.

Новый файл `WbSalesReconcile.gs`:
- `runWbSalesNightReconcile()` + ядро `wbSalesNightReconcileCore_()` — под тем же общим `ScriptLock`, что hourly (`tryLock`→`finally releaseLock`); параллельный запуск = **SKIPPED_LOCKED**. Требует `WB_SALES_BQ_SINK=ON` (иначе ERROR, RAW неизменен).
- Окно: `WB_SALES_RECONCILE_DAYS` (Script Property, дефолт **7**, валидируется 1..90); `wbSalesReconcileFromLcd_()` = полночь МСК `(сегодня − N)` в формате `YYYY-MM-DDT00:00:00` (МСК фиксирован UTC+3 без DST). Одна строка — и API `dateFrom`, и `fromLcd` для BQ-набора; проходит ту же строгую `salesValidWatermark_` ДО SQL.
- Один fail-closed запрос, `noWindow`; та же **валидация ВСЕХ сырых API-строк ДО нормализации** (`saleID/date/lastChangeDate`) + страховка `rows.length===data.length`.
- **Внутрипакетный дедуп по STATE-ключу `sale_id|md5(raw_json)` — оставляем ВСЕ различные состояния** (в ОТЛИЧИЕ от hourly last-wins по `sale_id`: цель пересверки — залатать каждое отсутствующее состояние). Одинаковый state-ключ в пакете → одна строка. **Только после этого** сравнение с BQ-набором.
- Range-wide набор существующих состояний за окно — новый `wbSalesBqStateKeysSince_(fromLcd)`; append **только** тех `sale_id|state`, которых в RAW нет → `gaps_filled`. `rows_written == gaps_filled`. Каноничность — во `V_WB_SALES_RETURNS` (last-wins по `sale_id`), поэтому даже если пересверка дольёт старое состояние — вью остаётся distinct `sale_id`.
- Статусы: `OK` / `OK_NO_GAPS` / `SKIPPED_LOCKED` / `SKIPPED_RATE_LIMIT` / `ERROR`.
- Лог в `IMPORT_LOG_SALES_RETURNS` (тот же расширенный контракт `IMPORT_LOG_SALES_HEADERS_`): `load_id` префикс `SALE_RECON_`, `period_from/period_to` = окно, `rows_imported == rows_written`, **`watermark_before == watermark_after`** (авто-доказательство, что пересверка watermark не двигает). **`gaps_filled` (отсутствующие состояния) фиксируется ДО append, а `rows_written` подтверждается ТОЛЬКО после успешного `appendSalesRows_`** — при падении append: `status=ERROR, gaps_filled=N, rows_written=0` (запись не подтверждена); при успехе `gaps_filled == rows_written`. ⚠️ **Оговорка по семантике:** поле `rows_after_boundary_dedup` в контексте reconcile означает «строк после range-wide state-dedup» (в hourly — после граничного дедупа); контракт колонок не меняли ради совместимости журнала.
- `wbSalesReconcileStatus()` — окно/fromLcd, watermark hourly, sink, размер набора состояний, last Sales API attempt.
- Идемпотентная установка ночного триггера `wbSalesReconcileInstallNightlyTrigger()` — `everyDays(1).atHour(4).nearMinute(20)` (≈ **04:20 МСК**: снижает шанс близости к hourly; сам guard дополнительно страхует от 429); `0→создать 1; 1→ничего; 2+→дедуп до 1`. `wbSalesReconcileRemoveNightlyTrigger()`. Трогают ТОЛЬКО обработчик `runWbSalesNightReconcile` (hourly/Orders/Finance/Ads не затрагиваются). Требует часовой пояс проекта Apps Script = `Europe/Moscow`. Триггер ставит владелец после ручной приёмки.

`WbSalesReturnsBigQuery.gs`: добавлен `wbSalesBqStateKeysSince_(fromLcd)` — DISTINCT `sale_id, TO_HEX(MD5(raw_json))` где `last_change_date >= fromLcd` (fail-safe фильтры `source_api`/`sale_id`/`raw_json`, экранирование литерала). Отличие от `wbSalesBqBoundaryStateKeys_`: диапазон `>=` за окно, а не равенство границе.

`WbSalesIncremental.gs` (минимальная врезка в принятый D2c): перед `fetchSalesApiData_` добавлен вызов общего `wbSalesApiAcquireRequestSlot_()`; при отказе — `SKIPPED_RATE_LIMIT`, watermark не тронут (следующий час догонит). Доп-статус отражён в шапке файла.

НЕ трогалось: RAW-схема/`V_WB_SALES_RETURNS`, consumer adapter (D2b), Finance, Ads, PNL. `node --check` пройден. Apps Script/триггер — после PR/merge и ручной приёмки (acceptance R1–R6: первый прогон → `OK_NO_GAPS`/малый `gaps_filled`, `watermark_before==after`; повтор после 65 сек → `OK_NO_GAPS`, RAW не растёт; guard <65 сек → `SKIPPED_RATE_LIMIT` без HTTP; sink OFF → ERROR; общий lock → `SKIPPED_LOCKED`; установщик триггера 0→1/1→1/2+→1).

### 2026-07-13 — Фаза D2c: watermark-инкремент продаж + hourly-триггер (ветка phase-d2c-sales-watermark)

Автоматизация уже принятого D2a: продажи/возвраты дособираются ежечасно по образцу боевого D1.2 (заказы). Bootstrap-якорь (контрольная цифра, не хардкод): `MAX(last_change_date)` в RAW = `2026-07-12T20:14:45` (сверено коннектором: 3395 API-строк, 0 пустых, 0 вне формата, min `2026-04-13T07:03:54`). Sales хранит `last_change_date` уже с `T` → на границе сравниваем напрямую (без замены пробела, в отличие от Orders).

Новый файл `WbSalesIncremental.gs`:
- `WB_SALES_LAST_CHANGE_WATERMARK` (Script Property); `salesValidWatermark_` (строгий `YYYY-MM-DDThh:mm:ss[.frac]` + календарная корректность).
- `wbSalesIncrementalBootstrap()` — из `MAX(last_change_date)` RAW под ScriptLock; **не перезаписывает** существующее, пустой RAW/битый формат → ERROR (без fallback).
- `runWbSalesIncremental()` + ядро `wbSalesIncrementalCore_()` — весь цикл под одним `ScriptLock` (`tryLock`→`finally releaseLock`); параллельный запуск = **SKIPPED_LOCKED** (не ошибка данных, watermark не трогается). Требует `WB_SALES_BQ_SINK=ON` и валидный watermark. Один fail-closed запрос `fetchSalesApiData_(token, dateFrom=watermark)` (1 req/min, без пагинации/retry); `noWindow` (без фильтра `sale_dt`).
- Порядок безопасности (правки по 2-му статическому аудиту): (1) **валидация ВСЕХ сырых API-строк ДО нормализации** — `saleID` непустой, `date` валидна, `lastChangeDate` валиден; хоть одна плохая строка → ERROR с её номером, пакет отклонён (нормализатор молча роняет строки без даты `if(!day)continue` — валидация после него пропустила бы дефект и сдвинула watermark); страховка `rows.length === data.length` после нормализации. (2) `candidate` = max `lastChangeDate` пакета, строго валиден и `≥ watermark_before` (иначе ERROR). (3) **STATE-ключ вместо `row_hash`:** граница/дедуп по `sale_id | md5(raw_json)` (полное состояние). `row_hash` считается лишь из `srid/nmId/sale_dt/sale_id/operation_type` и НЕ меняется при изменении цены/склада/скидки → давал бы ложный дубль. MD5 согласован (Apps Script `salesMd5_` lowercase hex ↔ BQ `TO_HEX(MD5(raw_json))` над тем же `raw_json`). (4) **внутрипакетный last-wins по `sale_id`** (max `lastChangeDate`, tie-break по state-hash) вместо слабого `seen[row_hash]`, который схлопывал разные состояния и оставлял первое. Граница: дописываются строки `> watermark` и граничные (`== watermark`) с новым `sale_id|state`, которого ещё нет в RAW. Append → `rows_written`; watermark двигаем **только** если `candidate > watermark_before` и только после успешного append.
- **Контракт гарантий (точный at-least-once) — две РАЗНЫЕ гарантии:**
  - *Граница watermark:* строки `last_change_date == watermark` защищены state-ключом `sale_id|md5(raw_json)` — уже сохранённое состояние повторно не пишется, новое состояние с тем же timestamp не теряется. Здесь state-key даёт физическую идемпотентность.
  - *Ошибка после append:* при сбое после успешного append (напр. `setProperty` упал) RAW уже дополнен, watermark прежний. На повторе строки СТРОГО новее watermark (`> wm`) будут append-нуты СНОВА (в append-only RAW дубли допустимы). Каноническая идемпотентность — во `V_WB_SALES_RETURNS` (last-wins по `sale_id`); успешный повтор двигает watermark. Range-wide дедуп RAW сознательно НЕ делаем (вью уже канонична). Неверная формулировка «те же строки отсекутся по state-key» убрана — state-key отсекает только граничные (`== watermark`).
- **VIEW tie-break (C2):** в `ROW_NUMBER() OVER(PARTITION BY sale_id ORDER BY …)` добавлен финальный `TO_HEX(MD5(raw_json)) DESC` — при равных `last_change_date/loaded_at/load_id` выбор состояния детерминирован и согласован с внутрипакетным last-wins.
- **Boundary query самодостаточен (C3):** `wbSalesBqBoundaryStateKeys_` фильтрует `sale_id IS NOT NULL AND TRIM(sale_id)<>'' AND raw_json IS NOT NULL` (fail-safe к старым/ручным строкам).
- Статусы: `OK` / `OK_NO_CHANGES` / `SKIPPED_LOCKED` / `ERROR` (искусственный PARTIAL не вводим; упор в лимит строк ответа → ERROR, ничего не пишем).
- `wbSalesIncrementalStatus()` — watermark, sink, RAW `MAX(last_change_date)`, `V_WB_SALES_RETURNS` count.
- Идемпотентная установка триггера `wbSalesIncrementalInstallHourlyTrigger()` (0→создать 1; 1→ничего; 2+→удалить дубли, оставить 1) и `wbSalesIncrementalRemoveTrigger()` — трогают ТОЛЬКО обработчик `runWbSalesIncremental` (Orders/Finance/Ads не затрагиваются). Триггер ставит владелец после ручной приёмки.

`WbSalesReturnsBigQuery.gs`: добавлены `wbSalesBqMaxLastChange_()` (MAX last_change_date среди API-строк) и `wbSalesBqBoundaryStateKeys_(watermark)` (`sale_id|TO_HEX(MD5(raw_json))` на границе). `WbSalesReturnsLoader`: `IMPORT_LOG_SALES_HEADERS_` расширен (аддитивно) полями `watermark_before/after`, `api_rows_received`, `rows_after_boundary_dedup`, `rows_written`, `duration_ms`. RAW-схема НЕ менялась (state-hash считается на лету из существующего `raw_json`).

Ключ дедупа состояния — `sale_id | md5(raw_json)`; финальное состояние — во `V_WB_SALES_RETURNS` (last-wins по `sale_id`). Вью получила лишь **финальный детерминированный tie-break** (C2, поведение при неравных ключах не меняется) — нужно один раз пересоздать `wbSalesBqCreateViews()`. НЕ трогалось: consumer adapter (D2b), RAW-схема, Finance, Ads, PNL. `node --check` трёх файлов пройден. Триггер и Apps Script — после PR/merge и ручной приёмки: пересоздать вью → `wbSalesIncrementalBootstrap()` → прогон1 → прогон2 → fail-closed → `wbSalesIncrementalInstallHourlyTrigger()`.

### 2026-07-13 — Read-only аудит ёмкости книги (ветка diag/workbook-cell-audit)

D2b принят: parity зелёный (SHEET 2813 = BQ 2813, keys=933, все нули), флаг `BIGQUERY`, `buildCleanWbDaily()` собран из `V_WB_SALES_RETURNS` (3319 продаж, 0 ошибок). `buildDashboardWb()` упал с `dashRender_:247 — количество ячеек в книге превысит 10 000 000` — это **лимит Google Sheets**, не дефект D2b (произошло уже ПОСЛЕ успешного чтения из BQ). Google Drive-коннектор: книга 13.8 МБ, но `read_file_content` для книги такого размера возвращает пусто и не видит аллокацию сетки (пустые ячейки), которая и упирается в лимит.

Добавлен новый файл `WbWorkbookAudit.gs` — read-only `wbWorkbookCellAudit()` (ничего не пишет/не удаляет): по каждому листу logs сетку `maxRows×maxColumns`, использованный `lastRow×lastCol` и «пустой резерв» (сетка−использовано), сортировка по сетке; итог по книге в % от 10 млн и остаток.

**Результат аудита (41 лист):** книга на **100%** — сетка 9 997 687 / 10 000 000, свободно 2 313 ячеек (потому и упал дашборд). Крупнейший потребитель — `RAW_WB_FINANCE` 6 676 946 (67%, 90228×74, заполнен целиком → структурно уходит только в Фазе E после подтверждения, что PNL читает BQ). **Пустой резерв по книге = 1 628 512 ячеек** (сетка−заполнено) — убирается без потери данных. Отдельный кандидат на удаление — лист-бэкап `BACKUP_PR12_RAW_WB_FINANCE_20260617_163216` (564 916). Вывод: освобождение ячеек — предпосылка и для UNIT/PNL (PNL_TOTAL сейчас пуст, книга у потолка), не только для дашборда.

Добавлена guarded `wbWorkbookTrimEmptyReserve_(opts)` — срезает пустой резерв (строки ниже lastRow / столбцы правее lastCol, запас `margin=2`), в данные не заходит, per-sheet `try/catch`, **по умолчанию dry-run** (только лог). Реальное применение — `{dryRun:false}`; опция `skip:[...]`. Порядок: (1) удалить лист-бэкап + `wbWorkbookTrimEmptyReserve_({dryRun:false})` → ~2.1 млн ячеек (книга ~78%); (2) прогнать UNIT/PNL на BIGQUERY; (3) `buildDashboardWb()`. Долгосрочно Dashboard → D5 (web-app на MART), финансовый RAW из Sheets → Фаза E.

### 2026-07-13 — D2b: parity ограничен честной базой (source_api + boundary) (ветка fix/d2b-diag-date-normalization)

Архитектурное решение владельца: **legacy-import ранних продаж не делаем**. Оперативная история Sales API начинается с **2026-04-13** (нижний край сплошного покрытия BQ), полная финансовая история — в модуле Finance (с 2024-09-05, 201 211 строк). 522 API-строки листа за 01–12.04 — случайный неполный хвост (нет января/февраля/марта/2025/2024), их перенос не делает историю полной и не нужен. 10 строк `source_api=TEST` — не реальные события WB API. 90-дн. лимит — только на ПОЛУЧЕНИЕ из WB; уже сохранённое в BQ не исчезает, история накапливается вперёд через watermark+перехлёст+append+дедуп во VIEW (D2c).

`wbSalesParityAggregate_` теперь считает **честную общую базу**: пропускает `source_api !== 'WB_API_SALES'` (тест/legacy) и строки `sale_dt < WB_SALES_BQ_BOUNDARY_` (2026-04-13); `is_duplicate`-пропуск и авторитетный `is_return` сохранены; добавлен счётчик `rows`. `wbSalesConsumerParityTest_` вызывает агрегат с boundary и логирует фильтр (`source_api=WB_API_SALES AND sale_dt >= 2026-04-13`), печатает `SHEET/BQ API rows>=boundary`. Константа `WB_SALES_BQ_BOUNDARY_` вынесена к остальным константам вверху файла. Меняется только `wbSalesConsumerSource.gs` (функции parity), reader-контракт и потребители не тронуты.

Ожидание acceptance: SHEET API rows>=boundary = 2813, BQ = 2813, `quantity/money/missing = 0`. Сверено коннектором: `V_WB_SALES_RETURNS` в `[2026-04-13, 2026-06-23]` = **2813 строк, 21 SKU, 0 возвратов**. После зелёного parity → cutover (`wbSalesConsumerUseBigQuery()` → `buildCleanWbDaily()`/`buildDashboardWb()` → UNIT/PNL) → D2c.

### 2026-07-13 — D2b диагностика hotfix: нормализация дат (ветка fix/d2b-diag-date-normalization)

Первый прогон `wbSalesConsumerSourceClassification()` дал ложный `missing unique=0` и пустые бакеты: `getValues()` отдаёт `sale_dt` из листа как JS `Date`, а `String(date).substring(0,10)` = «Sat May 23», что не проходит `^\d{4}-\d{2}-\d{2}$` → все 3345 строк пропускались (дамп `EVT-HC-BODY-300` работал, т.к. без фильтра по дате). Бизнес-факт при этом получен: BODY-300 — `source_api=TEST`, `sale_id` пустой, `last_change_date` пустой, `operation_type=Продажа`, `quantity=2` → сценарий C подтверждён (тестовый/legacy-хвост, не запись WB Sales API).

Фикс только в `wbSalesConsumerSourceClassification()`/`wbSalesDiagDumpRow_`: `sale_dt` и `last_change_date` нормализуются через существующий `wbSalesDateStr_()` (Date → `yyyy-MM-ddTHH:mm:ss`), день = первые 10 символов. Дамп теперь печатает нормализованные даты. Production-reader/parity/flag не тронуты, поведение адаптера не менялось. `WB_SALES_CONSUMER_SOURCE=SHEET`, cutover запрещён. После фикса повторный запуск `wbSalesConsumerSourceClassification()` даст реальные бакеты Период×source_api и долю ранних API-строк vs non-API хвоста.

### 2026-07-13 — D2b диагностика: классификация источников листа (read-only, ветка diag/d2b-sales-source-classification)

Первый runtime-parity после legacy-hotfix показал: гипотеза дублей НЕ подтвердилась (`duplicate rows total=0`), расхождение имеет иную природу. Доказано по BigQuery-коннектору (read-only): BQ RAW = **100% `source_api=WB_API_SALES`** (3395 строк); сплошное покрытие начинается с **2026-04-13** (03-30 = 1 строка `noWindow`-артефакт, 31.03–12.04 = 0); `EVT-HC-BODY-300`/`nmId=252442341` отсутствует в BQ полностью. Лист (3345 строк, 01.04–23.06) содержит раннюю историю (01–12.04, вне backfill и уже вне 90-дн. retention WB API) и строки вида `operation_type=Продажа`/`quantity=2` — вероятные legacy/не-API записи. Корневой разрыв: вью фильтрует `source_api='WB_API_SALES'`, а SHEET-reader/parity — нет (старый `DashboardWb` не-API строки отбрасывал).

Добавлена **только read-only** функция `wbSalesConsumerSourceClassification()` (production-reader/parity/flag НЕ трогает; читает сырой лист напрямую — нужен `sale_id`, которого нет в каноническом контракте). Выводит в лог: бакеты Период(до/с `2026-04-13`) × source_api(`WB_API_SALES`/пусто/иной) с rows/uniq keys/qty/amountKop/мин-макс `sale_dt`/`last_change_date`; агрегаты missing-ключей (до/с boundary, с API/empty/other-строкой); построчный дамп missing (предел 300) и все строки `EVT-HC-BODY-300` с полями `sale_id/source_api/last_change_date/vendor/barcode/oper/qty/fin`. Цель — расклассифицировать 141 missing-ключ для выбора: (1) одноразовый legacy-import подтверждённых API-строк в BQ (`RAW_WB_SALES_RETURNS_LEGACY`), (2) правила для не-API строк, (3) canonical view с provenance (`record_origin`), (4) финальный parity и cutover. Production-cutover запрещён, `WB_SALES_CONSUMER_SOURCE=SHEET`, historical boundary пока не внедряется.

### 2026-07-13 — D2b hotfix: legacy-семантика продаж в parity (ветка fix/d2b-sales-parity-legacy-semantics)

Follow-up после первого runtime-parity: он корректно провалился и остановил cutover. Диагноз подтверждён по BigQuery (`RAW_WB_SALES_RETURNS`/`V_WB_SALES_RETURNS`): по спорным ключам `raw_rows = uniq_sale_id = view`, `missing_key=0` — вью НЕ теряет валидных продаж и не схлопывает их. Лишние строки — на стороне замороженного листа: у него есть колонка `is_duplicate` (loader D2a её сохранял), которой во вью нет концептуально. Прежний SHEET-reader безусловно ставил `is_duplicate=false`/`quantity=1`, из-за чего legacy-дубли (их старый `DashboardWb` исключал по `is_duplicate`) считались продажами → лист давал больше строк на более коротком периоде (SHEET 3345 строк 2026-04-01…06-23 vs BQ 3319 строк 2026-03-30…07-12; примеры: HAND-300 05-23 лист 9 / BQ 8, CHERRY-300 05-23 лист 3 / BQ 2).

Scope только D2b (loader/RAW/VIEW/watermark/триггеры не трогаются). Меняется только `WbSalesConsumerSource.gs`; `DashboardWb.gs`/`Cleanwbdaily` — без изменений. `node --check` пройден.

- **SHEET-reader — реальная legacy-семантика:** `wbSalesReadSheetCanonical_` ищет колонки `quantity`(`quantity`/`qty`) и `is_duplicate`(`is_duplicate`/`isduplicate`) и подставляет их нормализованные значения; синтез `1`/`false` — только при отсутствии колонки. BQ-reader без изменений (во вью полей нет → `quantity=1`, `is_duplicate=false` корректны для дедуп last-state).
- **parity исправлен содержательно:** `wbSalesParityAggregate_` пропускает строки `is_duplicate === true` (сравнение «лист без дублей» vs BQ; на BQ-стороне фильтр безвреден), `qty = Math.abs(quantity) || 1`, возврат — по авторитетному каноническому `is_return` (без повторной деривации из `operation_type`).
- **публичные обёртки (репозиторий = Apps Script):** `wbSalesConsumerParityTest()` → `wbSalesConsumerParityTest_()`; диагностика публична без завершающего `_`.
- **read-only диагностика `wbSalesConsumerParityDiagnostics()`** (флаг/данные не трогает, только console.log): наличие колонок `is_duplicate`/`quantity`, всего дублей и дублей в overlap, non-dup строки, BQ-строки; missing/qty/money **до и после** исключения дублей; до 20 спорных ключей с разбивкой листа raw/dup/non-dup vs BQ; явный дамп исходных строк `EVT-HC-BODY-300` в overlap (для проверки, все ли они дубли).

Acceptance hotfix (флаг остаётся `SHEET`): `wbSalesConsumerParityDiagnostics()` → анализ BODY-300 → `wbSalesConsumerParityTest()`. Ожидание после фикса: `keys>0`, `quantity mismatch=0`, `money mismatch=0`, `missing keys=0`. Если после исключения дублей остаётся только BODY-300 — разобрать его строки: если все дубли → ок; если нет — отдельно выяснить пробел в BQ, cutover не выполнять до объяснения каждой разницы. `WB_SALES_CONSUMER_SOURCE=BIGQUERY` не включаем до зелёного parity.

### 2026-07-13 — Фаза D2b: cutover потребителей продаж на BigQuery (вариант B, код до acceptance)

Снятие полу-переключённого состояния D2a: `WB_SALES_BQ_SINK=ON` пишет в BigQuery, но `DashboardWb`/`Cleanwbdaily` читали замороженный лист `RAW_WB_SALES_RETURNS`. Выбран **вариант B** — прямой cutover потребителей на вью через ЕДИНЫЙ адаптер с feature-flag и мгновенным откатом. Мост BQ→лист (A) и dual-write (C) отклонены. Ветка `phase-d2b-sales-consumer-cutover`; `node --check` трёх файлов пройден; commit/push — за владельцем. Флаг по умолчанию `SHEET` до parity и ручной приёмки.

Границы D2b (НЕ трогалось): loader D2a, watermark, триггеры, RAW-схема, SQL вью `V_WB_SALES_RETURNS`, finance, ads, MART, PNL-формулы, общий `bqQuery_`.

Новый файл `WbSalesConsumerSource.gs`:
- feature-flag `WB_SALES_CONSUMER_SOURCE = SHEET | BIGQUERY` (Script Property, **default SHEET**). Функции `wbSalesConsumerUseBigQuery()`/`wbSalesConsumerUseSheet()`/`wbSalesConsumerSourceStatus()`.
- `readCanonicalSalesRows_({fromDate,toDate,allowEmpty})` — единственный слой чтения. Возвращает 2D `[header, ...rows]` (форма `getValues()`), потребители используют именные пикеры без изменений.
- **Единый нормализованный 12-колоночный контракт для ОБОИХ источников** (одинаковые логические типы): `sale_dt`/`last_change_date` string `yyyy-MM-ddTHH:mm:ss`; `internal_sku`/`wb_nm_id`/`wb_vendor_code`/`barcode`/`operation_type`/`source_api` string (**`wb_nm_id` — строка**, INT64 может выходить за Number); `finished_price`/`quantity` number; `is_return`/`is_duplicate` boolean. `quantity=1` и `is_duplicate=false` синтезируются централизованно в обоих режимах (в вью/листе их нет).
- **BIGQUERY:** явный SELECT только нужных полей в каноническом порядке + `1 AS quantity`, `FALSE AS is_duplicate`; обязательный partition-filter `WHERE _sale_date >= DATE '<from>'`; детерминированный `ORDER BY sale_dt, sale_id`. Дата — **валидированный литерал** (regex `^\d{4}-\d{2}-\d{2}$`), НЕ query-параметр (`bqQuery_` не расширялся).
- **Нижняя граница истории — постоянная стартовая дата** `WB_SALES_CONSUMER_FROM` (Script Property, fallback константа `2024-09-01`), НЕ скользящее окно — ранняя история не исчезает из пересчитываемых витрин.
- **FAIL-CLOSED:** в BIGQUERY-режиме ошибка запроса ИЛИ пустой результат при `allowEmpty=false` → исключение с явным префиксом `[SALES ADAPTER]`. Молчаливого отката на SHEET НЕТ. Чтение у потребителей идёт ДО очистки витрин → исключение прерывает сборку, данные целы. `allowEmpty=true` — только для parity/узких проверок.
- `salesHeaderMapFromRow_()` — карта {имя→индекс} из канонической шапки для `Cleanwbdaily` (совместима с общим `findCol_`).
- `wbSalesConsumerParityTest_()` — read-only сверка SHEET vs BIGQUERY по date×SKU на **точной границе пересечения** `[max(min), min(max)]` (печатает `SHEET rows/min/max`, `BQ rows/min/max`, `comparison from/to`). Деньги — целые копейки `Math.round(x*100)`. Критерии приёмки: `quantity mismatch=0`, `money mismatch (копейки)=0`, `missing keys=0`.

Правки потребителей (минимальные, только блок чтения; downstream-логика без изменений):
- `DashboardWb.gs` (`dashBuildSpine_`): вместо `getSheetByName(DASH_SRC_SALES_)`+`getRange().getValues()` → `var sv = readCanonicalSalesRows_({allowEmpty:false})`.
- `Cleanwbdaily` (секция 3): вместо прямого листа+`getHeaderMap_(srSheet)`+`readSheetData_(srSheet)` → `readCanonicalSalesRows_({allowEmpty:false})`, шапка через `salesHeaderMapFromRow_(srValues[0])`, данные `srValues.slice(1)`.

Сверено коннектором на момент правок: `V_WB_SALES_RETURNS` = 3319 строк = 3319 уник. `sale_id`, возвратов 0, SKU 21, диапазон 2026-03-30…2026-07-12; `sale_dt`/`last_change_date` уже в формате `yyyy-MM-ddTHH:mm:ss`.

**Правки по статическому ревью (2026-07-13):**
- **feature flag fail-closed:** `wbSalesConsumerSource_()` возвращает SHEET только при отсутствии/пустом свойстве; любое иное значение (опечатка/повреждение) → исключение, а не молчаливый SHEET (иначе после cutover — внешне корректная устаревшая отчётность).
- **единый контракт fromDate/toDate:** SHEET-режим теперь тоже применяет границы (по первым 10 символам `sale_dt`, симметрично BQ); `from` по умолчанию = `2024-09-01`, не «вся история». Публичный контракт адаптера больше не источник-зависимый.
- **проверка формы ответа BQ:** перед маппингом каждой строки — контроль `Array.isArray(f) && f.length === 12`, иначе контролируемый `[SALES ADAPTER] Invalid BigQuery row shape` (вместо технического TypeError).
- **`Cleanwbdaily`:** каноническое `is_return` — первый источник истины при детекции возврата; `operation_type` и знак — fallback.

**Правки по 2-му раунду ревью (2026-07-13):**
- **`allowEmpty:false` симметричен и в SHEET:** пустой лист/отсутствие листа И пустой результат после фильтрации → исключение `[SALES ADAPTER] empty Sheet …` (раньше SHEET молча возвращал пустое → опасный rollback: `DashboardWb` перестроил бы витрину без продаж). Теперь единый контракт: production-чтение с `allowEmpty=false` не отдаёт пустые продажи ни в одном режиме.
- **`is_return` действительно авторитетно:** в `Cleanwbdaily` при наличии канонической колонки её значение решает полностью (явный `false` не переопределяется `operation_type`/знаком); fallback — только при отсутствии поля (легаси-лист без `is_return`).

Acceptance (порядок, флаг остаётся SHEET): `wbSalesConsumerSourceStatus()` → `wbSalesConsumerParityTest_()` зелёный (проверить ненулевое число comparison keys) → `wbSalesConsumerUseBigQuery()` → `buildCleanWbDaily()` → `buildDashboardWb()` → сверка UNIT/PNL → тест неправильного флага (ожидать исключение) → откат `wbSalesConsumerUseSheet()`. Флаг держать ≥1–2 недели. Отдельно: hotfix D2a `fix/d2a-bq-type-aliases` коммитится независимо.

### 2026-07-12 — Фаза D2a: продажи/возвраты в BigQuery (RAW+view, код до acceptance)

Порт `WbSalesReturnsLoader` в BigQuery по образцу заказов (Фаза D1). Флаг `WB_SALES_BQ_SINK` по умолчанию ВЫКЛ; листовое поведение при выключенном sink сохранено. Триггер, watermark-инкремент и cutover потребителей (DashboardWb/Cleanwbdaily/UNIT/PNL) в этот PR НЕ входят (D2b/D2c). `node --check` обоих файлов пройден в окружении ассистента (на машине владельца node не установлен — синтаксис перепроверяется отдельно).

**Эмпирика (2 read-only probe живого Sales API, 2026-05-28 и 2026-04-13):** 3319 строк/90д, `distinct saleID = distinct srid = raw_rows`, пустых `saleID/srid/lastChangeDate`=0, дублей `saleID`=0, конфликтов `saleID↔srid/nmId/date`=0, cap 80000 не достигнут, префиксы `S=3319/R=0`, `orderType` отсутствует, min `date` (2026-03-30) < `dateFrom` (2026-04-13) → фильтрация по потоку изменений. **Доказано: event_key = `saleID`** (заполнен 100%, уникален, стабилен, без версий). Возвраты у EVETIS ≈0 (в финотчёте 16 за ~22 мес) — return-ветка остаётся валидируемой на входе (постконтроль при первом реальном `R`).

Новый файл `WbSalesReturnsBigQuery.gs`:
- флаг `WB_SALES_BQ_SINK`; `wbSalesBqInitC0()` (C0 fail-closed: preflight→таблица→вью→счётчики, при ошибке sink гасится), `wbSalesBqEnable()/Disable()`, `wbSalesBqStats()` (RAW / MISSING_EVENT_KEY / уник. sale_id во вью), `wbSalesBqValidateViews()`.
- таблица `RAW_WB_SALES_RETURNS` — **типизированная** схема (STRING по умолчанию + `INT64`: raw_row_number/income_id/wb_nm_id; `NUMERIC`: total_price/discount_percent/spp/payment_sale_amount/price_with_disc/finished_price/for_pay; `BOOL`: is_supply/is_realization/is_return) + служебная `_sale_date DATE`. Партиция по `_sale_date`, кластер `sale_id, srid, wb_nm_id`. Аудит схемы типо-чувствительный (несовместимый тип → обрыв), строгая проверка партиции по `_sale_date`; `raw_json` (STRING) хранит оригинал ответа.
- `wbSalesBqAppendRows_` — приведение значений к типам колонки (пустые опускаются → NULL), `_sale_date` из `sale_dt[0:10]`, батч 2000.
- вью `V_WB_SALES_RETURNS` — дедуп **last-wins по `sale_id`**: `PARTITION BY sale_id ORDER BY SAFE_CAST(REPLACE(last_change_date,'T',' ') AS TIMESTAMP) DESC, loaded_at DESC, load_id DESC`; `WHERE source_api='WB_API_SALES' AND TRIM(sale_id)<>'' AND processed_status<>'MISSING_EVENT_KEY'`. Продажа и потенциальный возврат одного `srid` НЕ схлопываются (у них разные `sale_id`); `row_hash` в ключе НЕ используется.
- **Хотфикс (C0 в облаке, canonicalization типов):** первый `wbSalesBqInitC0()` создал `RAW_WB_SALES_RETURNS` корректно, но аудит схемы упал — BigQuery API отдаёт **канонические** имена типов (`INTEGER`/`BOOLEAN`/`FLOAT`/`RECORD`), а сравнение шло с SQL-алиасами (`INT64`/`BOOL`/…): `raw_row_number тип INTEGER, ожидался INT64`. Это один тип. Добавлен `wbSalesBqCanonicalType_()`; в `wbSalesBqEnsureTable_` обе проверки типов (колонки + `_sale_date`) сравнивают канонические формы, текст ошибки показывает исходный тип и canonical. Self-test `wbSalesBqTypeAliasSelfTest()` (без BQ). Таблица была создана пустой, данные НЕ писались, sink fail-closed выключился — повторный `wbSalesBqInitC0()` теперь принимает существующую таблицу, создаёт вью и завершает C0. View SQL / loader / поведение sink не менялись.

Изменения в `WbSalesReturnsLoader` (аддитивно, под флагом):
- константа `SALES_RAW_HEADERS_` (40 колонок, каноническая для BQ; `_sale_date` служебная, добавляется в append) и `WB_SALES_API_ROWS_CAP_=80000`.
- `normalizeSalesApiRows_`: добавлены `g_number, income_id, warehouse_type, payment_sale_amount, price_with_disc, is_supply, is_realization, raw_json`; **раздельные** `region_name`(regionName) и `oblast_okrug_name`(oblastOkrugName) — не смешивать (урок Orders); `operation_type` → `SALE`/`RETURN`; `processed_status='MISSING_EVENT_KEY'` при пустом `saleID`. Листовые поля `order_dt/quantity/is_duplicate` сохранены (в BQ-схеме отсутствуют, при sink игнорируются). `orderType` не добавлен (в контракте нет).
- **`noWindow` (критично, найдено на ревью):** `normalizeSalesApiRows_` получил параметр `opts.noWindow`. Sales API — change-feed по `lastChangeDate`, поэтому поздно изменённая старая продажа приходит с `sale_dt < dateFrom` (probe: `date` 2026-03-30 при `dateFrom` 2026-04-13). При sink ON нормализация вызывается с `{noWindow:true}` — локальный фильтр `sale_dt ∈ [from,to]` снят, весь change-feed сохраняется; при sink OFF (legacy sheet) прежнее окно по `sale_dt` сохранено. Контрольные суммы при sink считаются тем же `noWindow:true` (`aggregateSalesRowArray_(...,{noWindow:true})`), чтобы поздние изменения попадали в диагностику. Будущий watermark (D2c) — тоже всегда noWindow.
- Mock-проверка `wbSalesNoWindowSelfTest()` (без API/листов/BQ): строка `sale_dt=2026-03-30`, `lastChangeDate=2026-04-13T07:03:54`, `dateFrom=2026-04-13` → sink ON нормализуется и в sums (1/1), sink OFF отбрасывается (0).
- `fetchSalesApiData_` переписан: **пагинация снята**, один fail-closed запрос (rate limit Sales API 1 req/min; при объёме EVETIS весь диапазон в одном ответе). HTTP≠200/битый JSON/не-массив → `ERROR`; `arr.length>=80000` → `PARTIAL` (граница обрезана, ничего не пишем); пустой `[]` → `ok` с 0 строк.
- **rate limit (найдено на ревью):** `salesHttpGet_` теперь = **ровно один `UrlFetchApp.fetch` без retry** (`wbFetchWithRetry_` убран — при 1 req/min повтор через 20 сек снова словил бы 429 и жёг лимит выполнения). Удалены неиспользуемые константы `WB_SALES_API_MAX_PAGES_/PAGE_PAUSE_/RETRY_429_/RETRY_PAUSE_MS_` (осталась `ROLLING_DAYS_` для rolling-14). 429/5xx → `ERROR`, повтор — вручную оператором ≥65 сек. Комментарии секции FETCH обновлены (не «пагинация/429-backoff»).
- ядро `importWbSalesReturnsFromApiInternal_`: при `!ok` статус `PARTIAL`/`ERROR` (fail-closed, строки не пишутся); контрольные суммы при sink — из памяти (`aggregateSalesRowArray_`).
- sink-ветки: `getRawSalesSheet_` (заглушка `_bqSink`, `wbSalesBqEnsureTable_`), `buildSalesRawHeaderMap_` (hMap из `SALES_RAW_HEADERS_`), `clearSalesOwnPeriod_` (no-op при sink — append-only), `appendSalesRows_` (массивы→объекты→`wbSalesBqAppendRows_`).

Не включено (следующие фазы): **D2b** — cutover `DashboardWb`/`Cleanwbdaily` на `V_WB_SALES_RETURNS`; **D2c** — `WB_SALES_LAST_CHANGE_WATERMARK`, инкремент (граница `sale_id+row_hash`), hourly-триггер. Флаг `WB_SALES_BQ_SINK` включать вручную только на приёмке.

### 2026-07-12 — Фаза D1.2: watermark-инкремент заказов (код, до acceptance-прогонов)

Отдельная операционная семантика поверх period/backfill. Триггер НЕ создаётся, `runWbDailyRefresh` не трогается. `node --check` обоих файлов — ОК.

Новое (`WbOrdersLoader`):
- `WB_ORDERS_LAST_CHANGE_WATERMARK` (Script Property) — полное `lastChangeDate` в формате WB (RFC3339 с `T`).
- `wbOrdersIncrementalBootstrap()` — берёт `MAX(last_change_date)` из RAW (`source_api='WB_API_ORDERS'`), строго проверяет формат, восстанавливает `T` вместо первого пробела, записывает свойство **только если его нет** (существующее молча не перезаписывает; контрольное значение не хардкодится).
- `runWbOrdersIncremental()` (+ ядро `wbOrdersIncrementalCore_`) — под `LockService.getScriptLock()` на весь цикл; требует `WB_ORDERS_BQ_SINK=1` и валидный watermark; запрос по точному watermark `flag=0`; **без фильтра `order_dt`**; строгая валидация `srid`(trim)/даты/`lastChangeDate` каждой строки И `cursor_end` ДО любой ветки; at-least-once — watermark двигается ТОЛЬКО после полного успешного append; при `PARTIAL`/`ERROR` ничего не пишет и watermark не двигает; overlap арифметически не уменьшается.
- **Безопасная граница watermark (защита от потери строк при секундной точности):** no-change определяется НЕ только по timestamp. Помимо строк `lastChangeDate > watermark`, дописываются граничные строки (`== watermark`), пары `srid+row_hash` которых ещё нет в RAW (helper `wbOrdersBqBoundaryKeys_`). Итог: новая `srid` на уже зафиксированной временной точке НЕ теряется; watermark продвигается только при наличии строк строго новее (`candidate > watermark_before`); при только-граничных новых строках — они пишутся, watermark остаётся (боевого размножения дублей нет, т.к. на след. прогоне пары уже в RAW). `candidate < watermark_before` или невалидный `candidate` → `ERROR`.
- `wbOrdersIncrementalStatus()` — текущий watermark, состояние sink, `RAW MAX(last_change_date)`, `V_WB_ORDERS COUNT` (`wbOrdersBqViewCount_`).
- `ordersValidWatermark_` — строгий формат `YYYY-MM-DDTHH:mm:ss[.fraction]` (дата без времени и пробел отклоняются) **+ календарная корректность** (год 0001–9999, месяц 1–12, день с учётом високосного года, часы 0–23, мин/сек 0–59): отсекает синтаксически похожий мусор вроде `2026-99-99T99:99:99` и `0000-01-01T00:00:00`. Применяется к watermark_before, cursor_end, bootstrap и `lastChangeDate` каждой строки.
- **Инвариант пустого `cursor_end`:** пустой кандидат допустим ТОЛЬКО при настоящем пустом ответе (`data.length===0` и `api_rows_received===0`) → `OK_NO_CHANGES`; непустой пакет без `cursor_end` → `ERROR` (иначе строки писались бы, а watermark стоял → бесконечный повтор диапазона).
- **Диагностика `watermark_after`:** сразу после чтения/валидации watermark ставится `watermark_after = watermark_before`, поэтому при `PARTIAL`/`ERROR` после чтения лог показывает `before == after` (checkpoint не сдвинут), а не пустое `after`; при успешном продвижении перезаписывается на `candidate`.
- `wbOrdersIncrementalBootstrap` — под ScriptLock, требует `WB_ORDERS_BQ_SINK=1`; существующий watermark строго валидируется (валидный → `OK_EXISTS`, битый → `ERROR`, авто-перезаписи нет); записываемое значение проверяется строгим форматом.
- `api_rows_received` = реальная сумма строк ответа API (`fetchOrdersApiData_` считает до дедупа по srid), а не `data.length` после схлопывания. `load_id` (`ORD_INC_yyyyMMdd_HHmmss`) **сквозной** — создаётся в самом начале `runWbOrdersIncremental` (до lock/sink/watermark/API), присутствует в result при всех статусах (`OK`/`OK_NO_CHANGES`/`PARTIAL`/`ERROR`); в лог пишется `r.load_id` без fallback-константы.
- Статусы: `OK` / `OK_NO_CHANGES` / `PARTIAL` / `ERROR`. Поля результата: status, mode, load_id, watermark_before, watermark_candidate, watermark_after, pages_fetched, api_rows_received, rows_appended, unique_srid, started_at, finished_at, duration_ms, error_message.
- В меню «📦 Заказы WB» +3 пункта (bootstrap / инкремент / статус) для ручной приёмки. Rolling-14 по-прежнему помечен ⚠️ и на триггер не ставится.

Изменено аддитивно (поведение period/backfill НЕ меняется):
- `fetchOrdersApiData_` возвращает доп. поля `cursor_start`, `cursor_end` (точное `lastChangeDate` последней строки, формат WB), `pages`, `partial`, `reached_end`, `api_rows_received` (реальная сумма строк ответа до дедупа). HTTP/JSON-ошибка после ≥1 успешной страницы теперь классифицируется `PARTIAL` (на 1-й странице — `ERROR`).
- **Признак завершения при неподвижной границе исправлен (критично для инкремента):** при включительном `>=` WB всегда отдаёт граничную строку с тем же `lastChangeDate`, поэтому `nextCursor === cursor` — норма, а не обрыв. Решение теперь по лимиту строк, НЕ по `progress`: ниже лимита → штатный дренаж (`reachedEnd`, `ok:true`); на лимите → `PARTIAL` (граница могла обрезаться); непустой ответ без `cursor_end` → `PARTIAL`. Раньше `progress>0` на границе (в начале прогона `byKey` пуст → все граничные srid локально «новые») ошибочно давал `PARTIAL`, из-за чего второй прогон не доходил до `OK_NO_CHANGES`, а новая srid на граничной секунде — до `wbOrdersBqBoundaryKeys_`. Проверено через сам `fetchOrdersApiData_`: одна граничная строка / A+B на секунде → `ok:true`; хвост без `lastChangeDate` и 80000 строк на границе → `PARTIAL`.
- `normalizeOrdersApiRows_` получил параметр `opts.noWindow` (пропуск фильтра `order_dt` для инкремента); строка без даты заказа пропускается.
- `IMPORT_LOG_ORDERS_HEADERS_` 14 → 19: аддитивно `mode, watermark_before, watermark_after, pages_fetched, api_rows_received`. Первые 14 колонок не переставлены; `ensureImportLogOrdersSheet_` дописывает новые колонки существующему листу, исторические строки не трогает.

Новое (`WbOrdersBigQuery.gs`): `wbOrdersBqMaxLastChangeDate_()` — `MAX(last_change_date)` из RAW для bootstrap; `wbOrdersBqBoundaryKeys_(lastChangeStorage)` — DISTINCT `srid,row_hash` на границе для безопасной обработки граничных строк; `wbOrdersBqViewCount_()` — COUNT из `V_WB_ORDERS` для статуса.

Ограничение (документируется): fetch хранит только последнее наблюдённое состояние `srid` за прогон — D1.2 даёт *latest observed state per srid*, полный event log — это D1.1 (`raw_json`, отказ от fetch-схлопывания). Переход `is_cancel=false→true` в рабочей RAW искусственно НЕ провоцируем: до триггера — изолированный SQL/CTE-тест без записи, после запуска — постконтроль на естественной отмене.

### 2026-07-12 — Фаза D1: прогон C0 → C1 → backfill выполнен и проверен в облаке (migration/backfill ПРИНЯТ)

Документальная фиксация фактического прогона (код не менялся). Проверки — через BigQuery-коннектор в `project-fa311fc0-4d87-4781-986.wb_raw`.

**C0 `wbOrdersBqInit()` — успешно.** Создана `RAW_WB_ORDERS` (партиция `_order_date`, кластер `wb_nm_id, srid`), создана и подтверждена вью `V_WB_ORDERS`. Начальные счётчики 0/0.

**C1 за 2026-07-10 — успешно.** Импортировано 21 строка, 21 уникальный `srid`, 12 `nmId`, 0 отмен, 1 `nmId` не найден в SKU_MASTER. В облаке: RAW=21, VIEW=21; `last_change_date` заполнен и парсится в TIMESTAMP (диапазон 2026-07-10…2026-07-11 — изменение может приходить позже `order_dt`); `_order_date` у всех = 2026-07-10.

**Повторный C1 за тот же день — эмпирическое подтверждение ключа.** RAW=42, VIEW осталось 21, все 21 `srid` встретились ровно по два раза (2 `load_id`). Это подтверждает append-only модель и ключ дедупликации `srid` (RAW растёт, VIEW стабильна). ⚠️ Выбор нового состояния при переходе `is_cancel=false → true` пока НЕ наблюдался (в тестовых прогонах состояние не менялось) — проверяется на watermark-инкременте (D1.2).

**Backfill `importWbOrdersFromApi('2026-04-13','2026-07-12')` — успешно.** Период = **91 календарный день включительно**. Импортировано **3500 уникальных строк по `srid`** (товарные строки / единицы заказа; это НЕ 3500 уникальных покупательских заказов — связка по `gNumber` не проверялась). Одна страница ответа (3552 получено, слив по пустому массиву `[]`). В облаке: RAW=3542 (с учётом двух тестовых прогонов, 3 `load_id`); `V_WB_ORDERS`=3500 = число уникальных `srid`; отмен в VIEW=285; покрытие **91/91 день без пропусков**; пустых `srid`=0; непарсимых `last_change_date`=0; уникальных `nmId`=22. Флаг `WB_ORDERS_BQ_SINK` остаётся включён.

**Статус.** D1 принята как **миграция и историческая загрузка**. Операционный ежедневный инкремент ещё НЕ реализован; `importWbOrdersFromApiRolling14Days` на триггер ставить нельзя (фильтрует по `order_dt` → теряет позднюю отмену старого заказа). Следующий технический этап — **D1.2 watermark-инкремент**. Отдельным бэклогом остаётся **D1.1** (`raw_json` + полная схема, `regionName` вместо `oblastOkrugName`, мск-таймзона для аналитики).

### 2026-07-12 — Фаза D1: fail-closed на ошибке ответа WB + PARTIAL в лог (3-й аудит)

3-й аудит подтвердил корректность контракта WB и поймал fail-open блокер целостности.

Блокер (`fetchOrdersApiData_`, `WbOrdersLoader`):
- `JSON.parse` в `catch` возвращал `arr = []`, а пустой массив = штатный конец → повреждённый/не-массивный ответ WB (битый JSON, HTML-ошибка с HTTP 200, объект вместо массива, обрезанный ответ) принимался за **полную** выгрузку с `ok:true`. Исправлено: ошибка разбора → `{ok:false, partial: pages>0}`; ответ не `Array` → `{ok:false}`. Штатным концом остаётся ТОЛЬКО настоящий пустой массив `[]`.

PARTIAL в результат/лог (`importWbOrdersFromApiInternal_`):
- при `!fetched.ok` статус теперь `PARTIAL` (упор в лимит/курсор/битый JSON) vs `ERROR` (жёсткая), в существующей колонке `status` лога `IMPORT_LOG_ORDERS`; в `error_message` добавлено число полученных страниц; в result — поля `partial`, `pages_fetched`. При любом `!ok` строки НЕ записываются (fail-closed). Теперь фраза «увидишь PARTIAL» соответствует интерфейсу.

Синхронизированы 3 устаревших комментария (backfill «окнами» → одним проходом; «lastChangeDate не сохраняется» → сохраняется; «партиция не проверяется» → строгая проверка). `node --check` обоих файлов — ОК.

Отложено в **D1.1** (после успешного C1, отдельным решением — не раздувать патч): RAW не полностью «сырой» — нет `raw_json` (страховка от расширения схемы, разбор спорных строк без повторного запроса), `totalPrice`, `finishedPrice`, `discountPercent`, `spp`, `warehouseType`, `incomeID`, `isSupply`, `isRealization`; `region_name` сейчас заполнен `oblastOkrugName` (федеральный округ), тогда как WB отдаёт отдельно `regionName` (регион) — для витрины продаж по регионам семантически неверно; `last_change_date` хранится как мск-время (UTC+3) без зоны, `SAFE_CAST(... AS TIMESTAMP)` в BQ трактует как UTC — для дедупа неважно (сдвиг одинаков), но для аналитики абсолютное время на 3 ч неверно, приводить через мск-зону.

### 2026-07-12 — Фаза D1: исправление семантики пагинации/backfill заказов (2-й аудит)

Повторный внешний аудит подтвердил предыдущий hardening и выявил архитектурный дефект пагинации. По документации WB (`/api/v1/supplier/orders`, `flag=0`): `dateFrom` = `lastChangeDate`, возвращаются записи с `lastChangeDate >= dateFrom` (лимит ответа ~80 000 строк); пагинация — **полным значением `lastChangeDate` последней строки**; конец — **пустой массив `[]`**; параметра `dateTo` у эндпоинта НЕТ.

`fetchOrdersApiData_` (`WbOrdersLoader`):
- курсор пагинации теперь = точное `lastChangeDate` **последней строки** ответа (было: `max()` по странице с `replace('T',' ').substring(0,19)` — обрезка мс/формата расширяла границу и вызывала повтор страниц).
- сравнение версий last-wins по srid — на сырых строках `lastChangeDate` (без обрезки).
- признаки завершения приведены к контракту: пустой массив → конец; страница без новых/обновлённых srid **и ниже лимита строк** → дренаж; курсор не двигается при непустом ответе **или** упор в лимит страниц → `{ok:false, partial:true}` (не «красивый» OK). Введена `WB_ORDERS_API_ROWS_CAP_ = 80000` для отличия дренажа от упора в лимит строк.

Backfill (инструкция, не код): 90 дней делать **одним проходом** `importWbOrdersFromApi('<начало 90д>','<сегодня>')` — окна по `dateTo` объём ответа WB не уменьшают (эндпоинт всё равно отдаёт всё от `dateFrom` до «сейчас»), только многократно перетягивают историю и повышают риск упора в лимит. Client-side фильтр по `order_dt` в `normalizeOrdersApiRows_` оставлен — он и вырезает целевое окно.

Ежедневный инкремент (помечено в коде, реализация — до включения триггера): `importWbOrdersFromApiRolling14Days` фильтрует по `order_dt` — для инкремента НЕВЕРНО (поздняя отмена заказа старше окна не обновит состояние). Заменить на watermark-режим: `dateFrom` = последний обработанный `lastChangeDate`, без фильтра изменений по `order_dt` (дедуп по srid во вью выберет последнее состояние).

Строгая проверка партиции (`WbOrdersBigQuery.gs`): `wbOrdersBqEnsureTable_` у существующей таблицы теперь падает, если она не партиционирована по `_order_date` (patch колонку добавляет, но партицию не создаёт). Синхронизирован устаревший комментарий шапки (`loaded_at DESC` → `last_change_date`). Оба файла прошли `node --check`.

### 2026-07-12 — Фаза D1: hardening заказов по внешнему аудиту (до C0/C1)

Правки перед первым прогоном. Финансы/реклама/CLEAN/UNIT/PNL не затронуты.

Структура колонок (`WbOrdersLoader`):
- `ORDERS_RAW_HEADERS_`: 28 → **29 колонок**, добавлена `last_change_date` **в конец** (время изменения заказа на стороне WB). Легаси-лист RAW_WB_ORDERS физически имеет 28 колонок — append в конец её игнорирует (в sheet-режиме `set('last_change_date')` = no-op); в BQ схема патчится аддитивно. Порядок первых 28 колонок не тронут.

Устойчивый last-wins (`WbOrdersLoader`):
- `fetchOrdersApiData_` переписан: внутрипакетный дедуп по srid был **first-wins** (`if (!seenSrid[key]) all.push(o)`) → теперь **last-wins** (для каждой srid держим версию с максимальной `lastChangeDate`). Раньше поздняя версия одной srid отбрасывалась ещё до RAW — вью не могла бы это исправить.
- нормализация сохраняет `last_change_date` (`T`→пробел для чистого `SAFE_CAST` в BQ).

Полнота backfill (`WbOrdersLoader`):
- упор в лимит `WB_ORDERS_API_MAX_PAGES_` (30) больше не возвращает `ok:true`. Введён флаг `reachedEnd`, отличающий штатное завершение (пустой ответ / нет прогресса / курсор не двигается) от обрыва по лимиту → `{ok:false, partial:true}` с сообщением «сузьте окно». Иначе обрезанный хвост давал «красивый» OK.

Валидация периода (`WbOrdersLoader`):
- добавлена проверка `dateFrom <= dateTo` в ядре и в промпте меню.

Дедуп-вью (`WbOrdersBigQuery.gs`):
- `V_WB_ORDERS`: первичный ключ сортировки `SAFE_CAST(last_change_date AS TIMESTAMP) DESC`, затем `loaded_at DESC, load_id DESC` (tie-break). NULL last_change_date уходит вниз (штатно для BigQuery DESC).
- `wbOrdersBqEnsureTable_`: у существующей таблицы теперь аудируется и служебная `_order_date` (должна быть DATE; если нет — добавляется аддитивно). Раньше проверялись только STRING-колонки из headers → таблица могла существовать без партиционной колонки, append падал бы.

Отложено в бэклог (не блокеры D1): контрольные суммы прогона считаются по пакету, не по дедуп-вью — для acceptance брать `COUNT(*)`/`COUNT(DISTINCT srid)` из `V_WB_ORDERS` в облаке; `IMPORT_LOG_ORDERS` временно в Sheets (диагностика); сопоставление SKU при загрузке через `SKU_MASTER` (стратегически — в SQL-вью, чтобы правка справочника пересчитывала старые RAW). Оба файла прошли `node --check`.

### 2026-07-12 — Фаза D1: Orders → BigQuery (порт)

Аудит `WbOrdersLoader` и порт заказов в BigQuery по образцу рекламы (BigQuery-first).

Новый файл `WbOrdersBigQuery.gs`:
- флаг `WB_ORDERS_BQ_SINK`; `wbOrdersBqEnable()` с preflight (self-test+ensure dataset, fail-closed); `wbOrdersBqDisable()`; `wbOrdersBqInit()` — C0 без WB API (флаг+таблица+вью+счётчики, rollback флага при ошибке).
- `wbOrdersBqEnsureTable_()` — 404-aware + аддитивное расширение схемы; таблица `RAW_WB_ORDERS` = STRING-колонки + `_order_date DATE` (партиция по ДАТЕ ЗАКАЗА, кластер wb_nm_id/srid).
- `wbOrdersBqAppendRows_()` — append-only, `_order_date` из order_dt; batch 2000; allowlist только RAW_WB_ORDERS.
- `wbOrdersBqCreateViews()` — `V_WB_ORDERS`: дедуп по **srid, last-wins** (`ORDER BY loaded_at DESC`), фильтр source_api='WB_API_ORDERS'. Заказы мутируют (заказ→отмена) → нужно последнее состояние; row_hash как ключ НЕ годится (включает is_cancel → задвоение).
- `wbOrdersBqStats()`, `wbOrdersBqAssertViews_()`.

Правки под флагом в `WbOrdersLoader` (тяга/нормализация НЕ тронуты):
- добавлена константа `ORDERS_RAW_HEADERS_` (канонический порядок 28 колонок — при sink листа нет).
- `getRawOrdersSheet_` → при sink возвращает заглушку (`_bqSink`, getName, getLastColumn) и гарантирует BQ-таблицу; `buildOrdersRawHeaderMap_` → из константы; `clearOrdersOwnPeriod_` → no-op (append-only, дедуп во вью); `appendOrdersRows_` → массивы→объекты→BQ; контрольные суммы при sink считаются из памяти (`aggregateOrdersRowArray_`).

Запуск: C0 `wbOrdersBqInit()` (редактор) → C1 `importWbOrdersFromApi` за 1 день (меню «Заказы WB → за период…») → `wbOrdersBqStats()` → проверка в облаке (в т.ч. эмпирическая проверка ключа srid: COUNT vs COUNT DISTINCT srid, srid с меняющимся is_cancel) → backfill 90 дней окнами. ⚠️ Глубина заказов = потолок API ~90 дней. Лист `RAW_WB_ORDERS` остаётся legacy. Финансы/реклама/CLEAN/UNIT/PNL не затронуты.

### 2026-07-11

BigQuery migration — Phase C (реклама), hardening по внешнему аудиту перед запуском.

Что изменено (`apps-script/WbAdsBigQuery.gs`):
- `wbAdvBqEnsureTable_()` переписан: отличает 404 от прочих ошибок (убран «пустой catch»), для существующей таблицы делает аудит схемы и АДДИТИВНОЕ расширение (недостающие колонки → STRING NULLABLE через `Tables.patch`), обрывает запуск при несовместимом типе; выделены `wbAdvBqCreateTable_()` / `wbAdvBqAuditAndExtendSchema_()`;
- `wbAdsBqCreateViews()` теперь создаёт дедуп-вью для ВСЕХ 5 таблиц (было 2): `V_ADV_CAMPAIGNS` (ключ advertId), `V_ADV_CAMPAIGN_STATS` (date+advertId+nmId+appType+source_level, только `processed_status='raw'`), `V_ADV_BOOSTER_STATS` (date+advertId+nmId), `V_ADV_SEARCH_CLUSTERS` (period+связка+norm_query), `V_ADV_COSTS` (updNum, при пустом — составной ключ). Сортировка дедупа: `SAFE_CAST(load_ts AS TIMESTAMP) DESC, run_id DESC`;
- `wbAdsBqEnable()` — preflight (fail-closed): `getBqConfig_` + `bqEnsureDataset_` + `bqSelfTest` ДО установки флага;
- добавлены allowlist `WB_ADS_BQ_TABLES_` и `wbAdsBqAssertTable_()` (вызываются в ensure/append);
- `WB_ADS_BQ_BATCH_` 10000 → 1000 (payload NDJSON с крупным raw_json);
- `wbAdsBqStats()` больше не прячет реальные ошибки под «(нет таблицы)».

Что изменено (`apps-script/WbAdsRawLoader.gs`):
- UI-сообщение оркестратора теперь показывает верное назначение (BigQuery vs листы) при включённом sink;
- `RAW_WB_ADV_SEARCH_CLUSTERS` явно задокументирован как SAMPLE (первые N связок, без ротации) — не источник полноты;
- в `loadWbAdsRawPeriod()` добавлено предупреждение при периоде > 31 дня (backfill — помесячно).

Замечания аудита, ОТЛОЖЕННЫЕ в бэклог (не блокеры первого прогона):
- уникальность `updNum` в `RAW_WB_ADV_COSTS` проверить фактическим запросом (в один день по кампании возможно несколько операций) до утверждения ключа `V_ADV_COSTS`;
- отдельная `V_ADV_CAMPAIGN_NO_STATS` при необходимости (сейчас маркеры остаются только в RAW);
- партиция ingestion-time во вью не используется — для витрин фильтровать по бизнес-дате/`_PARTITIONDATE`.

Порядок запуска (лестница): C0 `wbAdsBqEnable()` (preflight) → C1 один день + `wbAdsBqStats()` + `wbAdsBqCreateViews()` → C2 7 дней → backfill ПОМЕСЯЧНО. Откат: `wbAdsBqDisable()`. Финконтур (RAW_WB_FINANCE/V_WB_FINANCE), CLEAN/UNIT/PNL и daily refresh не затронуты.

Правки по ВТОРОМУ раунду аудита (тот же день):
- **Блокер C0:** `wbAdsBqCreateViews()` падал бы на отсутствующей RAW-таблице (таблицы создаются лениво загрузчиками; при отсутствии кампаний 7/9/11 или связок advertId+nmId часть таблиц не появляется). Добавлен `wbAdsBqEnsureAllTables_()` (гарантирует 5 пустых таблиц из констант заголовков) — вызывается в начале `wbAdsBqCreateViews()`. Добавлен `wbAdsBqInit()` — настоящий C0 БЕЗ WB API (enable+ensure+views+stats).
- **Блокер `V_ADV_CAMPAIGNS`:** свежая строка `count_only` (временный сбой /adverts) вытесняла полноценную `raw` (название/товары/даты). В `makeView()` добавлен параметр `orderPrefix`; для кампаний приоритет `raw` (0) над `count_only` (1) перед сортировкой по load_ts.
- **Backfill по источникам:** инструкция в заголовке и handoff переписана — историю грузить НЕ общим оркестратором (он тратит бюджет на паузы search clusters до fullstats), а по источникам: `loadWbAdsCampaignsRaw()` один раз, `loadWbAdsCostsRaw` помесячно, `loadWbAdsFullstatsRaw` малыми окнами, clusters отдельно.
- Исправлена неверная формулировка: `wbAdsSplitPeriod_()` даёт СМЕЖНЫЕ НЕперекрывающиеся окна; причина PARTIAL — тайм-бюджет и rate-limit, не перекрытие.
- `load_ts` подтверждён: `wbAdsNow_()` → `'yyyy-MM-dd HH:mm:ss'` — валидный timestamp-литерал BigQuery, `SAFE_CAST(load_ts AS TIMESTAMP)` парсит корректно (проверить и на реальных строках в C1).
- Комментарий аудита схемы сужен: проверяются только колонки/типы, партиция и clustering — нет (бэклог).

Утилиты backfill по источникам (для C1/истории, 2026-07-12):
- `WbAdsRawLoader.gs`: `loadWbAdsCostsBackfill90()` (расходы 2026-04-13…2026-07-11, 90 завершённых дней), prompt-обёртки `loadWbAdsCostsRawPeriodPrompt()` и `loadWbAdsFullstatsRawPeriodPrompt()` — вызывают напрямую BQ-совместимые загрузчики (без replace-slice по листам).
- `Menu v2`: в «Реклама WB» добавлены пункты «RAW: только расходы за период…» и «RAW: только fullstats за период…».
- Примечание: пункт «fullstats за месяц» тоже пишет в BQ (внутри зовёт loadWbAdsFullstatsRaw), но перед загрузкой делает лишний deleteRows по старым листам — для backfill предпочтительны новые prompt-пункты «за период».
- Backfill не требует пересоздания вью: V_ADV_* читают живой RAW; `wbAdsBqCreateViews()` нужен только при изменении SQL вью.

Backfill рекламы 90 дней ЗАВЕРШЁН и проверен (2026-07-12):
- fullstats: покрытие 13.04–11.07 полное, 90/90 дней, пропусков нет; расход по SKU ≈ 395 170 ₽, 24 SKU, 7995 строк во `V_ADV_CAMPAIGN_STATS`. Грузили 14-дневными окнами (~200 сек каждое, OK).
- costs (upd): `V_ADV_COSTS` ≈ 425 106 ₽ за период. Сходимость с fullstats: costs на ~7,5% больше (вся реклама с баланса vs привязанное к SKU) — ожидаемо, связывает рекламу с удержанием 4,56 млн из финотчёта.
- campaigns: 426 уникальных. Осталось (низкий приоритет): search clusters (sample) — не грузили.

Результат C1 (первый реальный прогон, проверено в облаке 2026-07-12):
- Все 5 RAW-таблиц и 5 вью созданы; sink работает. Прогон был 7-дневный оркестратором (2 запуска: первый отменён после campaigns+costs, второй прошёл до fullstats PARTIAL).
- Дедуп подтверждён: CAMPAIGNS 852→426 (2×426), CAMPAIGN_STATS фильтр `raw` 256 против 363 no_stats-маркеров.
- `load_ts` (`'yyyy-MM-dd HH:mm:ss'`): `SAFE_CAST(... AS TIMESTAMP)` = 0 NULL — сортировка дедупа корректна.
- **НАЙДЕН и ИСПРАВЛЕН дефект `V_ADV_COSTS`:** `updNum` НЕ уникален (2 различных значения на 272 строки — это номер документа, общий для многих кампаний), ключ на updNum схлопывал 272→2. Заменено на `TO_HEX(SHA256(COALESCE(raw_json,'')))` → 154 строки (честная гранулярность, расход upd ≈ 38 324 ₽ за неделю). Живая вью пересоздана; код синхронизирован. updNum как ключ НЕ использовать.
- **fullstats PARTIAL** (пропущено 26 advertId по тайм-бюджету) — подтверждает: историю грузить ПО ИСТОЧНИКАМ малыми окнами, не оркестратором.

Правки по ТРЕТЬЕМУ раунду аудита (тот же день):
- **C0 fail-closed:** `wbAdsBqInit()` обёрнут в try/catch — при ошибке на любом шаге ПОСЛЕ включения флага (частичное создание таблиц/вью) вызывается `wbAdsBqDisable()` (rollback), чтобы загрузчик не писал в недоинициализированный контур.
- **C0 проверка вью:** добавлен `wbAdsBqAssertViews_()` — подтверждает, что все 5 объектов существуют и являются VIEW (не просто «вызов не бросил исключение»).
- **`V_ADV_COSTS` NULL-safe:** append пишет пустые значения как NULL, а `CONCAT` с NULL даёт NULL → разные операции схлопнулись бы в одну. Резервный ключ заменён на `TO_HEX(SHA256(COALESCE(raw_json,'')))` — сохраняет фактическую гранулярность до подтверждения уникальности `updNum` в C1.

### 2026-07-10

BigQuery migration — Phase A.

Что изменено:
- добавлен новый файл `apps-script/WbBigQuery.gs`;
- добавлен базовый слой доступа к BigQuery: конфиг через Script Properties, создание датасета, создание `RAW_WB_FINANCE`, batch load через `NEWLINE_DELIMITED_JSON`, SQL query helper;
- добавлен `bqSelfTest()` — безопасная проверка доступа через временную таблицу `_selftest`;
- добавлена документация `docs/bigquery_migration_phase_a.md`.

Правила безопасности:
- реальный GCP Project ID не коммитится в репозиторий;
- существующие Google Sheets RAW-листы и WB-загрузчики на этой фазе не меняются;
- `bqSelfTest()` удаляет только временную таблицу `_selftest`;
- `RAW_WB_FINANCE` создаётся только отдельным запуском `bqCreateFinanceTable()`.

Следующий шаг: после успешного `bqSelfTest()` перейти к Phase B — переносу финансового RAW/backfill в BigQuery.

### 2026-06-28

Фаза 0, шаг 1 — миграция финансов на API «Финансы»: файл-разведчик (только чтение).

Что изменено:
- добавлен новый файл `apps-script/WbFinanceApiV1.gs` — диагностический модуль БЕЗ записи в листы;
- `showWbFinanceV1ReportsList()` — POST `sales-reports/list`, выводит в лог фактические периоды всех доступных `reportId` (проверка реальной глубины по кабинету);
- `wbFinanceV1DetailedSample()` — POST `sales-reports/detailed/{reportId}`, выводит реальные имена полей (camelCase) и первую строку для проверки string-сумм;
- предусловие: токен категории «Финансы» в Script Property `WB_TOKEN_FINANCE`;
- база `finance-api.wildberries.ru`, пагинация detailed по `rrdid` (как в старом методе).

Что НЕ менялось:
- `RAW_WB_FINANCE` и любые другие листы (модуль только читает API и пишет в логи);
- старый загрузчик `Wbfinanceloader` (reportDetailByPeriod) — работает до 15.07.2026, выводим из использования позже;
- CLEAN/UNIT/PNL, заказы, продажи, реклама, остатки, хранение.

Подтверждено разведкой (29.06): `list` отдал 189 недельных отчётов с глубиной **2024-09-02 … 2026-06-21**; `detailed/{reportId}` отдаёт строки и за сентябрь 2024. Снята полная camelCase-схема полей.

Добавлен продакшн-загрузчик (в том же файле, переиспользует конвейер `Wbfinanceloader`):
- `wbFinV1AdaptRow_` — новые camelCase-поля → старые имена `FINANCE_API_FIELD_MAP_` + парсинг string-сумм в числа (логистика-деньги = `deliveryService`, не `deliveryAmount`);
- `wbFinV1FetchDetailedAll_` — пагинация detailed по `rrdId`;
- `wbFinV1ImportReport_` — запись одного reportId в `RAW_WB_FINANCE` через `normalizeFinanceApiRows_`, с **replace-slice ПО reportId** (`wbFinV1ClearOwnReport_` удаляет только строки `source_api=WB_API_FIN_V1` И `report_id=reportId`, затем пишет fresh — не по периоду, т.к. на неделю бывает несколько reportId);
- `wbFinanceV1ImportOneReportTest` — импорт ОДНОГО отчёта + контрольные суммы рядом с недельными итогами из `list` (самопроверка маппинга); UNMAPPED-диагностика по `sellerOperName`.

Правила безопасности: токен строго `WB_TOKEN_FINANCE` (без fallback); запись запрещена, если в RAW нет колонок `source_api`/`report_id` (иначе откат невозможен); `row_hash` детерминированный = `WB_API_FIN_V1|reportId|rrdId`; HTTP 204 в пагинации = штатное завершение. Запись additive и обратима (откат — удалить строки с `source_api=WB_API_FIN_V1`). Старый загрузчик не тронут.

Проверка на одном отчёте (757272781, 15–21.06.2026): наши detailed-суммы совпали с недельными итогами `list` точь-в-точь (forPay 4396.37, retail 4849.01, логистика 943.99), UNMAPPED нет.

Добавлен резюмируемый бэкфилл по всем reportId (сен 2024 → сейчас):
- `wbFinV1ListAll_`, `wbFinanceV1Backfill` (бюджет времени 4.5 мин, прогресс в Script Property `WB_FIN_V1_DONE` после каждого отчёта, запуск повторно до «ЗАВЕРШЁН»), `wbFinanceV1BackfillStatus`, `wbFinanceV1BackfillReset`.
- `wbFinV1ImportReport_` принимает готовый `skuIndex` (строится 1 раз на прогон).

Принятая стратегия источника финансов: **единый API**. После бэкфилла — сверка недель перекрытия Excel↔API, затем удаление Excel-строк (`source_api=DRIVE_XLSX_REPORT`) → один источник. Шаг сверки/удаления — отдельно. См. `docs/phase0_finance_migration_tz.md`.

### 2026-06-29 (исправление бэкфилла)

Прогон бэкфилла падал: per-report `deleteRow`-очистка по всему листу на разросшемся RAW давала `IllegalStateException` и «Exceeded maximum execution time» (один большой отчёт не укладывался в 6 мин).

Переписан `wbFinanceV1Backfill`: **один скан листа за прогон** (`wbFinV1BuildSeenRrdSet_`), дедуп строго по безопасному ключу **`reportId|rrdId`**, запись только новых строк, БЕЗ очистки по периоду. Это убирает таймаут, `IllegalStateException` и риск задвоения при повторных/прерванных запусках. `row_hash` теперь = `WB_API_FIN_V1|reportId|rrdId`. Добавлена read-only диагностика `wbFinanceV1CheckDuplicates` (строк/уник. reportId|rrdId/дубли/суммы). Старый `wbFinV1ImportReport_` (single-report тест с replace-slice по report_id) оставлен.

### 2026-06-24

Рекламный дашборд ADS_WB v1 (по API fullstats).

Что изменено:
- добавлен новый файл `AdsDashboardWb.gs` с функцией `buildAdsDashboardWb()` (зависит от хелперов `DashboardWb.gs`);
- лист `ADS_WB` (был пустой) наполняется: фильтр периода, итог по кабинету, разрез по каждому SKU, разрез по каждой кампании;
- источники только API: `RAW_WB_ADV_CAMPAIGN_STATS` (дедуп `date+advertId+nmId+appType`, last-row-wins, площадки суммируются), `RAW_WB_ADV_CAMPAIGNS` (название/статус/площадки из raw_json), `SKU_MASTER`;
- метрики: расход, показы, клики, CTR, CPC, корзины, заказы, CR, CPO, выручка с рекламы, ДРР; целевой ДРР и флаг «резать/усиливать/ок»;
- на таблице кампаний включён нативный фильтр (отбор по SKU кликом);
- формулы локаль-safe (через `dashArgSep_`);
- перед построением `ADS_WB` очищаются проверки данных по всему листу, чтобы старые validations в дальних скрытых колонках не блокировали запись служебного массива.

Что НЕ менялось:
- RAW-листы;
- CLEAN/UNIT/PNL;
- финансы, заказы, продажи, остатки, хранение;
- существующие загрузчики и DashboardWb.gs.

Контроль (весь период 01.04–23.06.2026): расход ≈ 380к (сверка с кабинетным «История затрат» 380 532).

### 2026-06-24

Новый управленческий дашборд DASHBOARD_WB только по API-данным.

Что изменено:
- добавлен новый файл `DashboardWb.gs` с функцией `buildDashboardWb()`;
- лист `DASHBOARD_WB` (был пустой) наполняется: фильтр периода (выпадающий список), итог по магазину, таблица по SKU, таблица по дням;
- источники строго API: `RAW_WB_ORDERS` (WB_API_ORDERS), `RAW_WB_SALES_RETURNS` (WB_API_SALES), `RAW_WB_ADV_CAMPAIGN_STATS` (fullstats, дедуп date+advertId+nmId), `SKU_MASTER`;
- расход рекламы дедуплицируется по `date+advertId+nmId`, при дубле берётся ПОСЛЕДНЯЯ строка (last row wins) — новые месячные прогоны fullstats лежат ниже старых недельных, поэтому перекрытие июньских прогонов не задваивается;
- служебный массив день×SKU пишется в скрытые колонки того же листа (расчётные данные, не RAW);
- формулы собираются под локаль таблицы: разделитель аргументов (`,`/`;`) определяется пробной формулой `dashArgSep_`, десятичные литералы убраны (`*0.6` → `*60/100`) — иначе в ru-локали все формулы давали `#ERROR!`;
- ключ дедупа рекламы расширен до `date+advertId+nmId+appType`: fullstats отдаёт расход по площадкам (appType 1/32/64) отдельными строками, их надо суммировать — без appType расход занижался (~130к вместо ~471к);
- «Цель ДРР» (число) и «Флаг» пишутся отдельными `setValue`/`setFormula`, а не в общий `setFormulas` с числом — иначе колонки J/K давали `#ERROR!`.

Что НЕ менялось:
- RAW-листы (заказы/продажи/реклама/финансы/остатки/хранение);
- CLEAN_WB_DAILY, UNIT_SKU_DAILY, PNL;
- Excel-реализации;
- меню (точка входа `addDashboardWbMenu` не подключается автоматически).

Контрольные суммы (весь период 01.04–23.06.2026): заказы 3558 шт / 3 098 389 ₽, выкупы 3335 / 1 746 992 ₽, отмены 276, реклама (дедуп) ≈ 470 904 ₽.

### 2026-06-24

Исправлен replace-slice в месячных рекламных RAW-загрузчиках.

Что изменено:
- в `WbAdsClustersJob.gs` replace-slice теперь удаляет строки через `deleteRows`, а не очищает ячейки через `clearContent`;
- в `WbAdsFullstatsMonth.gs` replace-slice также переведён на `deleteRows`;
- RAW-листы больше не получают пустые разрывы внутри данных;
- CSV/gviz-чтение больше не должно обрываться на первой пустой строке;
- данные других периодов и TEST-строки не трогаются.

Что НЕ менялось:
- структура RAW-листов;
- CLEAN/UNIT/PNL;
- финансы;
- заказы;
- продажи/возвраты;
- остатки;
- хранение.

### 2026-06-24

Месячный WB Ads fullstats с идемпотентным пересбором периода.

Что изменено:
- добавлен новый файл `WbAdsFullstatsMonth.gs`;
- добавлены точки входа fullstats за текущий месяц и выбранный период;
- перед сбором выполняется replace-slice по `period_from`/`period_to` для fullstats-строк;
- чистятся только строки `adv/v3/fullstats` и `no_stats` за выбранный период;
- данные других периодов и TEST-строки не трогаются;
- добавлены пункты меню в «🏷️ EVETIS WB → 📊 Реклама WB → 📈 fullstats за месяц».

Что НЕ менялось:
- существующий сборщик `loadWbAdsFullstatsRaw`;
- CLEAN/UNIT/PNL;
- финансы;
- заказы;
- продажи/возвраты;
- остатки;
- хранение;
- структура RAW-листов.

### 2026-06-24

Полная пакетная загрузка WB Ads search clusters за месяц.

Что изменено:
- добавлен новый загрузчик `WbAdsClustersJob.gs`;
- search clusters теперь можно собирать по всем advertId+nmId парам, а не только sample 20;
- добавлен служебный скрытый лист `_ADS_CLUSTERS_JOB` для хранения прогресса;
- добавлен cursor/progress: сбор можно продолжать пачками без упора в 6-минутный лимит Apps Script;
- добавлен replace-slice по `period_from`/`period_to` для `RAW_WB_ADV_SEARCH_CLUSTERS`, чтобы повторный сбор месяца не плодил дубли;
- добавлены пункты меню в «🏷️ EVETIS WB → 📊 Реклама WB → 🧩 Кластеры за месяц».

Что НЕ менялось:
- CLEAN/UNIT/PNL;
- финансы;
- заказы;
- продажи/возвраты;
- остатки;
- хранение;
- структура `RAW_WB_ADV_SEARCH_CLUSTERS`.

### 2026-06-23

Консолидация меню в единое «🏷️ EVETIS WB» (только UI, без бизнес-логики, листов и данных).

Что изменено:
- `onOpen()` (Menu v2) теперь строит ОДНО top-level меню с подменю: 💰 Финансы WB, 📦 Заказы WB, 💳 Продажи WB, 📦 Остатки WB, 📦 Хранение WB, 📊 Реклама WB, 📊 Расчёты, ⚙️ Обслуживание + быстрые пункты «🔧 Полная настройка», «🔄 Обновить WB API (WB Daily)», «🩺 Диагностика», «ℹ️ О системе»;
- убраны вызовы отдельных строителей top-level меню (`addWbDailyRefreshMenu`, `addWbOrdersLoaderMenu`, `addWbSalesReturnsLoaderMenu`, `addUnitSkuDailyMenu`, `addWbOperationalPilotMenu`, `addStorageFolderLoaderMenu`) — их пункты перенесены в подменю. Сами функции оставлены в файлах;
- меню «📦 Хранение WB» теперь доступно как подменю (раньше уезжало в «…» и было не видно);
- исправлено битое подменю «💰 Финансы WB»: прежние пункты ссылались на несуществующие функции (`previewWbFinanceApi`, `loadWbFinanceLastWeek`/`Period`/`FullHistory`/`HistoryChunked`, `auditRawWbFinance`); перевязано на реальные функции (`importWbFinanceFromApiRolling14Days`, `listWbFinanceReportsInDrive`, `buildCleanWbDailyWithFinance`, `buildMonthlyUnitReportWithFinance`, `auditRawWbFinanceColumns`, `verifyRawWbFinanceImport`).

Зачем:
- множество отдельных top-level меню переполняли панель Google Sheets и прятались в «…» (из-за этого кнопка хранения была недоступна);
- часть пунктов «Финансы WB» не работала (ссылки на отсутствующие функции).

Какие листы затронуты:
- никакие. Изменения только в построении меню. Все целевые функции существуют (проверено: 48 пунктов, 0 битых ссылок), синтаксис проверен `node --check`.

Как проверить:
- перезагрузить таблицу → в шапке одно меню «🏷️ EVETIS WB»; отдельных WB Daily/Заказы/Продажи/Хранение/Pilot/UNIT больше нет;
- открыть «📦 Хранение WB → 🔄 Обновить хранение WB» — запускается `updateWbStorageData`;
- кликнуть пункты «💰 Финансы WB» — ошибки «функция не найдена» больше нет.

### 2026-06-22

Техническая стабильность загрузчиков WB API (без изменения бизнес-логики, структуры листов и данных).

Что изменено:
- добавлен единый HTTP-helper `wbFetchWithRetry_` (+ разбор `Retry-After` в `wbRetryAfterMs_`) в `utils.gs`: ретраи на HTTP 429 и 5xx (500/502/503/504), экспоненциальный backoff с верхней границей, уважение заголовка `Retry-After`, ограничение числа повторов, логирование попыток без вывода токена;
- загрузчики переведены на общий helper: заказы (`fetchOrdersApiData_`), продажи/возвраты (`salesHttpGet_`), остатки (`stocksFetch429_` → делегирует helper), реклама (`wbAdsHttp_`), хранение (`Wbstoragefolderloader`: create/status/download). Прежние внешние контракты функций и форматы строк сохранены;
- устранён дубль глобальной функции `importWbStorageFromApiRolling7Days`: диагностическая копия в `Wbstorageapidiag` переименована в приватную `importWbStorageFromApiRolling7DaysDiag_`; боевая реализация в `Wbstoragefolderloader` и пункт меню не изменены;
- исправлен debug-lookup в `utils.gs` (`debugSkuMatching`): `skuIndex.byNmId` → `skuIndex.byNm` в соответствии с контрактом `buildSkuIndex_` (`byNm`/`byBarcode`/`byVendor`). Сам `buildSkuIndex_` не менялся.

Зачем:
- раньше обработка 429/5xx была непоследовательной (у заказов и рекламы ретраев почти не было) — заказы и реклама могли «тихо» недогружаться при лимитах WB;
- дубль имени функции в общем глобальном пространстве Apps Script приводил к тому, что одна реализация перетирала другую;
- debug-функция обращалась к несуществующему ключу индекса и всегда показывала «NOT FOUND».

Какие листы затронуты:
- никакие. Изменения только в коде загрузки/ретраев и отладки. Имена колонок, формат записываемых строк, логика replace-slice и `source_api` не менялись. RAW/CLEAN/UNIT/PNL и справочники не затрагиваются.

Как проверить:
- запустить «📦 Заказы WB → Обновить заказы (rolling 14)»: в логах — строки `[Orders] …` при лимитах; число строк `WB_API_ORDERS` за период не растёт при повторном прогоне (идемпотентность сохранена);
- прогнать загрузчики продаж/остатков/рекламы/хранения — данные пишутся как прежде, при 429/5xx в логах видны паузы и повторы;
- проверить, что пункт меню «🌐 API rolling 7 days» по-прежнему запускает боевую загрузку хранения.

### 2026-06-04

Создана базовая структура проекта EVETIS WB Analytics:
- добавлены проектные инструкции;
- описана архитектура;
- создана папка apps-script;
- создана папка skills;
- зафиксированы базовые правила работы с Claude и Codex.

## UNITKA 2.0 — R5 SEPTEMBER DATA TRUTH (10.09.2026)

Книга не изменялась. Комиссия/эквайринг доказаны на 705 наблюдениях (MAE 0,0028 ₽, MAX 0,01 ₽):
тариф эквайринга — 4,00 % от суммы покупателя, а не 1,66–4,88 % от цены продавца.
Разрыв 43,8 % / 45,32 % объяснён ростом ставки 34,5 -> 42,25 % (июль) и падением СПП 43 -> 22 %.
СПП доказанно не уменьшает выручку продавца — остаётся справочной (вариант C).
Налоговый резерв: база `AC` юридически неверна, рекомендована `AA`; книга не менялась.
Логистика 73,2190 ₽/ед и фактическое хранение 263,84 ₽ подтверждены.
Воронка (`P`, `R`) — BLOCKED: у токена нет права на отчёт, WB_TOKEN_REPORTS не найден.
SEPTEMBER DATA MODEL READY: NO.
Документы: docs/UNITKA_2_0_R5_*.md

## UNITKA 2.0 — R6 FINALIZE SEPTEMBER DATA MODEL (11.09.2026)

Комиссия разделена: BASE 42,2506 %% + ROLLING_EFFECTIVE_ACQUIRING_30D 3,1822 %% = TOTAL 45,4328 %%
(окно 11.08-09.09, n=212, HIGH). Компоненты в ZZ_CONFIG раздельно, в книге только TOTAL.
Тождество проверено на 260 наблюдениях: MAE 0,0047 руб, MAX 0,01 руб, вне допуска 0.
База резерва AH: AC (цена с СПП) -> AA (цена продавца), 30 формул; ставка 2 %% не менялась.
СПП выведена из денежной цепочки полностью, REALIZED_SPP_ROLLING_30D 17,02 %% — диагностика.
Воронка BLOCKED: нет сетевого пути к Secret Manager; Terraform (пересурсный secretAccessor
на WB_TOKEN_REPORTS для sa-loaders-prod) и шаг deploy-prod для wb-funnel-prod подготовлены.
QA: ошибок 0, будущих дней 21 с нулевой экономикой. SEPTEMBER MASTER TEMPLATE READY: NO.
Документ: docs/UNITKA_2_0_R6_FINALIZE.md

## UNITKA 2.0 — R7 ВОРОНКА + R7.5 СЕНТЯБРЬСКИЙ UX (11.09.2026)

R7: воронка WB заведена в BigQuery (`wb_raw.V_WB_FUNNEL_DAILY`, grain `date_msk x nm_id`,
поля `open_card_count` / `add_to_cart_count`) через `POST /api/analytics/v3/sales-funnel/products/history`
под отдельным токеном `WB_TOKEN_REPORTS`. Колонки `P` «Переходы» и `R` «Положили в корзину»
перестали быть GAP: 04-09.09 заполнены, 01-03.09 остаются GAP (без «Джема» WB не отдаёт
глубже доступного окна — фиктивные нули не пишем). FUNNEL/CARD OPENS/ADD TO CART = PASS, MISMATCH = 0.

R7.5: сентябрьский UX листа `WB_Юнит_2025` — **PASS, одобрено владельцем 11.09.2026**.
День недели переведён со статики на формулу от своей даты во всех 26 колонках сентября;
выходные подсвечиваются условным форматированием от даты, а не от номера строки;
трафик `O/P/Q/R` приведён к спокойному стилю AUTO; добавлен сигнал аномальных отмен;
оборачиваемость целым числом в 4 зоны; знак доходности `V/W/AI`.
Монолитная `r75run` разбита на `r75calendar` / `r75style` / `r75qa` / `r75rollback`.
QA: VALUE REGRESSION 0, UNAPPROVED FORMULA REGRESSION 0, WEEKDAY ERRORS 0, CF REGRESSION 0.
Август и другие периоды не изменялись. FREEZE `A:B` = DEFERRED (21 объединение через `B|C`).
Документы: `docs/UNITKA_2_0_R75_UX_POLISH.md`, `docs/UNITKA_2_0_CHANGELOG.md`.

## 2026-10-05 — Tenant Catalog product identity

Dedicated tenant Catalog uses snapshot_date × product_id; legitimate SKU-less archived products
remain represented with nullable SKU. Product dimension retains product identity and exposes
sku_joinable; SKU fact consumers require direct unambiguous SKU linkage. RAW schema evolution
relaxes only sku mode and preserves snapshots. Legacy EVETIS collector, other fact grains,
credentials, binding, lifecycle and paused Schedulers are outside this change.
