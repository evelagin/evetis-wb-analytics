-- ============================================================================
-- CANONICAL CURRENT DEFINITION — ozon_mart.V_OZON_FINANCE_ACCRUAL_ECON (VIEW)
-- Развёрнуто 07.12.2026 владельцем (deploy.py). Rules: sql/current/README.md.
-- ============================================================================
CREATE OR REPLACE VIEW `project-fa311fc0-4d87-4781-986.ozon_mart.V_OZON_FINANCE_ACCRUAL_ECON`
OPTIONS (description = "Начисления Ozon с экономически верной комиссией: с 01.12.2026 commission_rub включает скидку Ozon (цена продавца − покупатель − баллы − соинвест). До 01.12 = RAW.")
AS
-- Начисления Ozon с экономически верной комиссией (07.12.2026).
-- С 01.12.2026 (отмена «баллов за скидки») Ozon начисляет по-новому: в строке продажи (type_id = 32)
-- seller_base_price_rub — цена продавца, но buyer_paid + ozon_bonus + ozon_coinvestment < цены продавца:
-- скидка Ozon уже вычтена из выручки, а commission_rub ≈ 0,5–5 %. До 01.12 цена продавца = сумме частей
-- (проверено: расхождение в 2 строках из 2 700 за 06.2025–11.2026), комиссия ≈ ставка тарифа.
-- Здесь commission_rub = исходная комиссия − (цена продавца − покупатель − баллы − соинвест) для строк с 01.12:
-- «цена продавца + комиссия» снова равна выплате за товар (пример: 730 − 379,60 = 350,40 = выплата).
-- До 01.12 значения не меняются. Остальные поля — как в RAW.
SELECT * REPLACE (
  commission_rub - IF(event_date >= DATE '2026-12-01' AND seller_base_price_rub IS NOT NULL,
                      seller_base_price_rub - (IFNULL(buyer_paid_price_rub, 0) + IFNULL(ozon_bonus_rub, 0) + IFNULL(ozon_coinvestment_rub, 0)),
                      0) AS commission_rub)
FROM `project-fa311fc0-4d87-4781-986.ozon_raw.RAW_OZON_FINANCE_ACCRUAL`
