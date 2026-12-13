-- Исправление row_type в wb_raw.RAW_WB_STOCKS_T5 за 02–11.12.2026.
--
-- Что случилось. С 02.12.2026 WB отдаёт агрегат «Склад WB РФ» строками по федеральным
-- округам («Склад WB РФ ЦФО», «… ПФО», «… УФО», «… ДФО», «… СФО»). Загрузчик узнавал только
-- точное имя и ставил этим строкам row_type = 'WAREHOUSE'. Все потребители, читающие
-- row_type = 'AGGREGATE', получили ноль: центр управления (V_CT_INVENTORY_TRUTH,
-- V_CT_BUNDLE_STATUS), план поставок (evetis_ops), раздел «Цены» сайта РНП.
-- Контроль T5↔T6 в WB_STOCKS_SNAPSHOTS все 10 дней показывал MISMATCH / DATA_ERROR.
--
-- Что меняется. Только производный столбец row_type у окружных строк. Количества, склады,
-- ключи и число строк не меняются. Загрузчик исправлен в том же PR
-- (cloud/src/loaders/stocks/constants.ts: isWbStocksT5Aggregate).
--
-- ⚠️ ЗАПИСЬ в production. Выполнять только с подтверждением владельца.
-- Замер 11.12.2026 до запуска: 251 строка, 10 снимков, сумма quantity 40 757.
--
-- ПРИМЕНЕНО 13.12.2026 19:20 МСК (OWNER ACK): 295 строк, 12 снимков (02–13.12), сумма quantity
-- 48 411; задание BigQuery job_zGzguPo8fIsuKGnHuu7OlL33pSgG. После: агрегат T5 = T6 с допуском
-- 3 шт. (09.12 — 23 шт.). Загрузчик на 13.12 ещё НЕ развёрнут: снимок следующего дня снова
-- придёт с row_type = 'WAREHOUSE', шаг 2 нужно повторять до развёртывания.

-- 1. До: число строк к исправлению (ожидается 251 на 11.12; растёт на ~25 в день,
--    пока исправленный загрузчик не развёрнут).
SELECT COUNT(*) AS rows_to_fix, COUNT(DISTINCT snapshot_id) AS snapshots, SUM(quantity) AS qty
FROM `project-fa311fc0-4d87-4781-986.wb_raw.RAW_WB_STOCKS_T5`
WHERE _snapshot_date >= DATE '2026-12-02'
  AND row_type = 'WAREHOUSE' AND STARTS_WITH(warehouse_name, 'Склад WB РФ ');

-- 2. Исправление.
UPDATE `project-fa311fc0-4d87-4781-986.wb_raw.RAW_WB_STOCKS_T5`
SET row_type = 'AGGREGATE'
WHERE _snapshot_date >= DATE '2026-12-02'
  AND row_type = 'WAREHOUSE' AND STARTS_WITH(warehouse_name, 'Склад WB РФ ');

-- 3. После: агрегат T5 по дням должен совпасть с остатком «Склад WB РФ» в T6
--    (допуск 2 шт.; 09.12 — 23 шт., расхождение самого WB).
SELECT t5.d, t5.t5_agg, t6.t6_qty, t5.t5_agg - t6.t6_qty AS delta
FROM (SELECT _snapshot_date AS d, SUM(IF(row_type = 'AGGREGATE', quantity, 0)) AS t5_agg
      FROM `project-fa311fc0-4d87-4781-986.wb_raw.RAW_WB_STOCKS_T5`
      WHERE _snapshot_date >= DATE '2026-11-30' GROUP BY 1) t5
LEFT JOIN (SELECT _snapshot_date AS d, SUM(quantity) AS t6_qty
           FROM `project-fa311fc0-4d87-4781-986.wb_raw.RAW_WB_STOCKS`
           WHERE _snapshot_date >= DATE '2026-11-30' AND warehouse_name = 'Склад WB РФ' GROUP BY 1) t6 USING (d)
ORDER BY d;

-- Откат (точный: окружные имена до 02.12.2026 не встречались, других имён с этим
-- префиксом нет):
-- UPDATE `project-fa311fc0-4d87-4781-986.wb_raw.RAW_WB_STOCKS_T5`
-- SET row_type = 'WAREHOUSE'
-- WHERE _snapshot_date >= DATE '2026-12-02'
--   AND row_type = 'AGGREGATE' AND STARTS_WITH(warehouse_name, 'Склад WB РФ ');
