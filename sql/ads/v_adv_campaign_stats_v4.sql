-- V_ADV_CAMPAIGN_STATS: на (дата, кампания, товар) — строки ОДНОГО, самого свежего рана.
--
-- Зачем. С переходом на /api/advert/v4/fullstats (v3 отключается 08.02.2027) в appType вместо кода приложения
-- 1/32/64 лежит площадка search/recommendation/combined. Прежняя вью брала последнюю строку на каждый appType,
-- поэтому за дни, загруженные обоими методами (окно 7 суток), сложились бы v3 и v4 — расход удвоился бы.
--
-- Доказательство эквивалентности на v3-истории (27.12.2026, только чтение): 258 дней, расхождений 0
-- по числу строк, расходу, показам и заказам.
--
-- Порядок: СНАЧАЛА эта вью, ПОТОМ образ загрузчика. Меняется только текст запроса (tables.patch), имя, колонки
-- и права прежние. Откат образа вью не требует: правило «один ран на ключ» верно и для возврата к v3.
CREATE OR REPLACE VIEW `project-fa311fc0-4d87-4781-986.wb_raw.V_ADV_CAMPAIGN_STATS` AS
SELECT * EXCEPT(_rn, _run) FROM (
  SELECT *, ROW_NUMBER() OVER (
    PARTITION BY `date`, advertId, nmId, appType, source_level
    ORDER BY SAFE_CAST(load_ts AS TIMESTAMP) DESC, run_id DESC
  ) AS _rn
  FROM (
    SELECT *, FIRST_VALUE(run_id) OVER (
      PARTITION BY `date`, advertId, nmId
      ORDER BY SAFE_CAST(load_ts AS TIMESTAMP) DESC, run_id DESC
    ) AS _run
    FROM `project-fa311fc0-4d87-4781-986.wb_raw.RAW_WB_ADV_CAMPAIGN_STATS`
    WHERE processed_status = 'raw'
  )
  WHERE run_id = _run
)
WHERE _rn = 1
