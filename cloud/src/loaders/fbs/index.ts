/**
 * WB FBS — сборочные задания, их статусы и остатки на складах продавца («Муравей»). Только чтение WB (wbApi.ts).
 *
 * Период — часовой слот МСК. Окно заданий — FBS_LOOKBACK_DAYS (1..30: API отдаёт не больше 30 суток за запрос).
 * Порядок: всё прочитать и проверить → записать задания (транзакция) → добавить снимок остатков. Сбой чтения не
 * меняет ни одной таблицы; сбой после записи заданий лечит следующий часовой прогон.
 */
import { randomUUID } from 'node:crypto';
import type { LoaderContext, LoaderResult } from '../types.js';
import { LoaderError } from '../../errors.js';
import { SecretsClient } from '../../secrets.js';
import { assertWbTokenUsable } from '../../http/wbToken.js';
import { FbsApi, assertReadOnlyToken } from './wbApi.js';
import { normalizeOrders, normalizeStocks } from './normalize.js';
import { FbsBq } from './bq.js';

export function fbsEnv(env: NodeJS.ProcessEnv = process.env): { host: string; secret: string; lookbackDays: number } {
  const raw = (env.FBS_LOOKBACK_DAYS ?? '30').trim();
  const lookbackDays = Number(raw);
  if (!Number.isInteger(lookbackDays) || lookbackDays < 1 || lookbackDays > 30) {
    throw new LoaderError(`FBS_LOOKBACK_DAYS должно быть целым 1..30, получено '${raw}'`, 'WB_FBS_BAD_LOOKBACK');
  }
  return {
    host: (env.WB_MARKETPLACE_HOST ?? 'https://marketplace-api.wildberries.ru').trim(),
    secret: (env.WB_FBS_SECRET ?? 'WB_TOKEN_REPORTS').trim(), lookbackDays,
  };
}

export async function fbsLoader(ctx: LoaderContext): Promise<LoaderResult> {
  const { config, logger } = ctx;
  if (config.environment !== 'prod') throw new LoaderError('загрузчик FBS пишет production RAW — только prod', 'WB_FBS_PROD_ONLY');
  const env = fbsEnv();
  const token = await new SecretsClient(config.projectId).access(env.secret);
  assertWbTokenUsable(token, env.secret, { codePrefix: 'WB_FBS', logger });
  assertReadOnlyToken(token, env.secret);

  const api = new FbsApi(env.host, token, env.secret, { timeoutMs: config.wbHttpTimeoutMs, maxRetries: 3 }, logger);
  const bq = new FbsBq(config.projectId, config.bqLocation, config.rawDataset);
  const runId = `fbs_${randomUUID()}`;
  const now = new Date();
  const toUnix = Math.floor(now.getTime() / 1000);

  const warehouses = await api.warehouses();
  if (warehouses.length === 0) throw new LoaderError('WB не вернул ни одного склада продавца', 'WB_FBS_NO_WAREHOUSES');
  const orders = await api.orders(toUnix - env.lookbackDays * 86_400, toUnix);
  // Поставки — после заданий: поставка, созданная между запросами, не окажется «ненайденной».
  const supplies = await api.supplies();
  const statuses = await api.statuses(orders.map((o) => Number(o.id)));
  const observedAtIso = new Date().toISOString();
  const orderRows = normalizeOrders(orders, supplies, statuses, warehouses, { observedAtIso, runId });

  const nmByChrt = await bq.chrtIndex();
  for (const r of orderRows) nmByChrt.set(r.chrt_id, r.nm_id);
  const chrtIds = [...nmByChrt.keys()].sort((a, b) => a - b);
  const perWarehouse = [];
  for (const warehouse of warehouses) perWarehouse.push({ warehouse, stocks: await api.stocks(warehouse.id, chrtIds) });
  const stockRows = normalizeStocks(perWarehouse, nmByChrt, { observedAtIso, runId, snapshotId: runId });

  const job = runId.replace(/-/g, '_');
  await bq.mergeOrders(orderRows, `wb_fbs_orders_${job}`);
  await bq.appendStocks(stockRows, `wb_fbs_stocks_${job}`);

  const byStatus: Record<string, number> = {};
  for (const r of orderRows) { const k = `${r.supplier_status}/${r.wb_status}`; byStatus[k] = (byStatus[k] ?? 0) + 1; }
  const units: Record<string, number> = {};
  for (const r of stockRows) units[r.warehouse_name] = (units[r.warehouse_name] ?? 0) + r.amount;
  logger.info('fbs_complete', { runId, orders: orderRows.length, byStatus, stockRows: stockRows.length, units, lookbackDays: env.lookbackDays });
  const n = orderRows.length + stockRows.length;
  return { rowsFetched: n, rowsLoaded: n };
}
