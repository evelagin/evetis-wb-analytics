import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { JobLoadMetadata } from '@google-cloud/bigquery';
import { FbsApi, assertReadOnlyCall, assertReadOnlyToken, type Json } from '../src/loaders/fbs/wbApi.js';
import { normalizeOrders, normalizeStocks } from '../src/loaders/fbs/normalize.js';
import { FbsBq, STOCKS, type FbsBqLike } from '../src/loaders/fbs/bq.js';
import { fbsEnv } from '../src/loaders/fbs/index.js';
import { LOADERS } from '../src/loaders/registry.js';

const jwt = (s: number): string => `h.${Buffer.from(JSON.stringify({ s })).toString('base64url')}.x`;
const WH = [{ id: 2155453, name: 'Мой склад запад-юг' }];
const M = { observedAtIso: '2026-12-17T12:25:00.000Z', runId: 'fbs_r1' };
const order = (over: Json = {}): Json => ({
  id: 1, rid: 'e.r1.0.0', createdAt: '2026-12-16T22:10:00Z', nmId: 868597351, chrtId: 1308138183, article: 'A', skus: ['0461'],
  warehouseId: 2155453, officeId: 87609, deliveryType: 'fbs', price: 833000, convertedPrice: 151827, isZeroOrder: false,
  supplyId: 'WB-GI-1', address: { fullAddress: 'ул. Тестовая' }, comment: 'позвонить', orderUid: 'u1', ...over,
});
const SUP = [{ id: 'WB-GI-1', createdAt: '2026-12-16T22:30:00Z', closedAt: '2026-12-17T10:00:00Z', scanDt: null }];
const ST = [{ id: 1, supplierStatus: 'complete', wbStatus: 'sorted' }];

describe('только чтение WB (F-18)', () => {
  it('белый список: запись и удаление остатков, отмена и поставки отклоняются до запроса', () => {
    for (const [m, p] of [['PUT', '/api/v3/stocks/1'], ['DELETE', '/api/v3/stocks/1'], ['PATCH', '/api/v3/orders/1/cancel'],
      ['POST', '/api/v3/supplies'], ['PATCH', '/api/v3/supplies/WB-GI-1/deliver'], ['POST', '/api/v3/warehouses']] as const) {
      expect(() => assertReadOnlyCall(m, p), `${m} ${p}`).toThrow(/белого списка/);
    }
    for (const [m, p] of [['GET', '/api/v3/orders?limit=1'], ['POST', '/api/v3/orders/status'], ['POST', '/api/v3/stocks/1']] as const) {
      expect(() => assertReadOnlyCall(m, p)).not.toThrow();
    }
  });
  it('токен без признака «Только чтение» отклоняется, с ним — проходит', () => {
    expect(() => assertReadOnlyToken(jwt(2 ** 4), 'S')).toThrow(/Только чтение/);
    expect(() => assertReadOnlyToken('не-jwt', 'S')).toThrow(/Только чтение/);
    expect(() => assertReadOnlyToken(jwt(2 ** 30 + 2 ** 4), 'S')).not.toThrow();
  });
});

describe('чтение страницами', () => {
  afterEach(() => { vi.unstubAllGlobals(); });
  const api = (): FbsApi => new FbsApi('https://wb.test', 't', 'S', { timeoutMs: 1000, maxRetries: 0 });
  const page = (n: number, next: string): string => `{"next":${next},"orders":[${Array(n).fill('{"id":1}').join(',')}]}`;

  it('курсор длиннее 2^53 передаётся без потери разрядов', async () => {
    const urls: string[] = [];
    const bodies = [page(1000, '1797488332912410001'), page(2, '0')];
    vi.stubGlobal('fetch', vi.fn(async (u: string) => { urls.push(u); return new Response(bodies.shift()!); }));
    expect(await api().orders(1, 2)).toHaveLength(1002);
    expect(urls[1]).toContain('next=1797488332912410001&');
  });
  it('полная страница с неподвижным курсором — отказ, а не тихая недогрузка', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(page(1000, '0'))));
    await expect(api().orders(1, 2)).rejects.toMatchObject({ code: 'WB_FBS_PAGING' });
  });
  it('403 — отдельный код, токена в тексте нет', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response('{"detail":"no scope"}', { status: 403 })));
    await expect(api().warehouses()).rejects.toMatchObject({ code: 'WB_FBS_AUTH' });
  });
});

describe('нормализация', () => {
  it('сутки МСК, рубли из копеек; адрес, комментарий и корзина покупателя не попадают в строку', () => {
    const [r] = normalizeOrders([order()], SUP, ST, WH, M);
    expect(r).toMatchObject({ srid: 'e.r1.0.0', order_date_msk: '2026-12-17', converted_price_rub: 1518.27, supply_closed_at: '2026-12-17T10:00:00.000Z',
      supply_scan_at: null, warehouse_name: 'Мой склад запад-юг', supplier_status: 'complete', wb_status: 'sorted' });
    expect(JSON.stringify(r)).not.toMatch(/Тестовая|позвонить|u1/);
  });
  it('нет статуса, нет поставки, дубль — отказ', () => {
    expect(() => normalizeOrders([order()], SUP, [], WH, M)).toThrow(/не вернул статус/);
    expect(() => normalizeOrders([order()], [], ST, WH, M)).toThrow(/не найдена/);
    expect(() => normalizeOrders([order(), order()], SUP, ST, WH, M)).toThrow(/дважды/);
  });
  it('новое задание без поставки допустимо', () => {
    expect(normalizeOrders([order({ supplyId: '' })], [], ST, WH, M)[0]).toMatchObject({ supply_id: null, supply_closed_at: null });
  });
  it('нулевой остаток сохраняется строкой', () => {
    const rows = normalizeStocks([{ warehouse: WH[0]!, stocks: [{ chrtId: 5, sku: 'b', amount: 0 }] }], new Map([[5, 77]]), { ...M, snapshotId: 's' });
    expect(rows).toEqual([expect.objectContaining({ chrt_id: 5, nm_id: 77, amount: 0, snapshot_date_msk: '2026-12-17' })]);
  });
});

describe('запись в BigQuery', () => {
  const fake = (): { bq: FbsBqLike; sql: string[]; loads: Array<{ table: string; md: JobLoadMetadata; rows: Json[] }> } => {
    const sql: string[] = []; const loads: Array<{ table: string; md: JobLoadMetadata; rows: Json[] }> = [];
    return { sql, loads, bq: {
      query: async (o) => { sql.push(o.query); return [[]]; },
      dataset: () => ({ table: (table) => ({ load: async (f, md) => {
        loads.push({ table, md, rows: readFileSync(f, 'utf8').trim().split('\n').map((l) => JSON.parse(l) as Json) }); return {};
      } }) }),
    } };
  };
  it('журнал статусов пишется до MERGE, всё — до COMMIT, строки не удаляются', async () => {
    const f = fake();
    await new FbsBq('p', 'EU', 'wb_raw', f.bq).mergeOrders(normalizeOrders([order()], SUP, ST, WH, M), 'j1');
    const q = f.sql[0]!;
    const at = (s: string): number => { const i = q.indexOf(s); expect(i, s).toBeGreaterThan(-1); return i; };
    expect(at('WB_FBS_STAGE')).toBeLessThan(at('INSERT INTO'));
    expect(at('RAW_WB_FBS_ORDER_STATUS_LOG')).toBeLessThan(at('MERGE '));
    expect(at('WB_FBS_TARGET')).toBeLessThan(at('COMMIT TRANSACTION'));
    expect(q).not.toMatch(/\bDELETE\b|\bTRUNCATE\b/);
    expect(f.loads[0]!.md).toMatchObject({ writeDisposition: 'WRITE_TRUNCATE', createDisposition: 'CREATE_NEVER' });
  });
  it('пустой снимок остатков — отказ; непустой только добавляется', async () => {
    const f = fake(); const bq = new FbsBq('p', 'EU', 'wb_raw', f.bq);
    await expect(bq.appendStocks([], 'j')).rejects.toMatchObject({ code: 'WB_FBS_STOCKS_EMPTY' });
    await bq.appendStocks(normalizeStocks([{ warehouse: WH[0]!, stocks: [{ chrtId: 5, sku: 'b', amount: 3 }] }], new Map(), { ...M, snapshotId: 's' }), 'j');
    expect(f.loads[0]).toMatchObject({ table: STOCKS, md: { writeDisposition: 'WRITE_APPEND' } });
  });
});

describe('подключение', () => {
  const tf = readFileSync(join(fileURLToPath(new URL('.', import.meta.url)), '..', '..', 'infra', 'terraform', 'wb_fbs_loader.tf'), 'utf8');
  it('prodOnly, часовой слот; окно не больше 30 суток', () => {
    expect(LOADERS.fbs?.prodOnly).toBe(true);
    const at = (iso: string): string => LOADERS.fbs!.logicalPeriod(new Date(iso));
    expect(at('2026-12-17T10:25:00Z')).not.toBe(at('2026-12-17T11:25:00Z'));
    expect(() => fbsEnv({ FBS_LOOKBACK_DAYS: '31' })).toThrow(/1\.\.30/);
  });
  it('схема Terraform покрывает ровно колонки строки задания', () => {
    const block = /fbs_order_columns = \[([\s\S]*?)\n {2}\]/.exec(tf)![1]!;
    const cols = [...block.matchAll(/name = "([a-z_]+)"/g)].map((m) => m[1]!).sort();
    expect(cols).toEqual(Object.keys(normalizeOrders([order()], SUP, ST, WH, M)[0]!).sort());
  });
  it('расписание создаётся на паузе, токен — только для чтения', () => {
    expect(tf).toMatch(/paused\s*=\s*true/);
    expect(tf).toMatch(/WB_FBS_SECRET\s*=\s*"WB_TOKEN_REPORTS"/);
  });
});
