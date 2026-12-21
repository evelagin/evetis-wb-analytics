/**
 * Нормализация FBS: сборочное задание + его поставка + статус → одна строка.
 * Адрес, комментарий и идентификатор корзины покупателя не сохраняются: для расчётов они не нужны.
 * rid задания = srid заказа, продажи и строки финотчёта — это ключ связи.
 */
import { LoaderError } from '../../errors.js';
import type { FbsWarehouse, Json } from './wbApi.js';

export interface FbsOrderRow {
  order_id: number; srid: string; created_at: string; order_date_msk: string;
  nm_id: number; chrt_id: number; vendor_code: string; barcode: string;
  warehouse_id: number; warehouse_name: string | null; office_id: number | null; delivery_type: string;
  price_rub: number; converted_price_rub: number; is_zero_order: boolean;
  supply_id: string | null; supply_created_at: string | null; supply_closed_at: string | null; supply_scan_at: string | null;
  supplier_status: string; wb_status: string; observed_at: string; run_id: string;
}
export interface FbsStockRow {
  snapshot_id: string; observed_at: string; snapshot_date_msk: string;
  warehouse_id: number; warehouse_name: string; chrt_id: number; nm_id: number | null; barcode: string; amount: number; run_id: string;
}

const mskDate = (iso: string): string => new Date(Date.parse(iso) + 3 * 3_600_000).toISOString().slice(0, 10);

function int(v: unknown, what: string): number {
  const n = Number(v);
  if (v === null || v === undefined || v === '' || !Number.isSafeInteger(n)) throw new LoaderError(`${what}: не целое число`, 'WB_FBS_BAD_ROW');
  return n;
}
function str(v: unknown, what: string): string {
  if (typeof v !== 'string' || v === '') throw new LoaderError(`${what}: пусто`, 'WB_FBS_BAD_ROW');
  return v;
}
function ts(v: unknown, what: string): string {
  const s = str(v, what);
  if (Number.isNaN(Date.parse(s))) throw new LoaderError(`${what}: не время`, 'WB_FBS_BAD_ROW');
  return new Date(s).toISOString();
}
const tsOrNull = (v: unknown, what: string): string | null => (v === null || v === undefined || v === '' ? null : ts(v, what));

export function normalizeOrders(orders: readonly Json[], supplies: readonly Json[], statuses: readonly Json[],
  warehouses: readonly FbsWarehouse[], m: { observedAtIso: string; runId: string }): FbsOrderRow[] {
  const sup = new Map(supplies.map((s) => [String(s.id), s]));
  const st = new Map(statuses.map((s) => [Number(s.id), s]));
  const wh = new Map(warehouses.map((w) => [w.id, w.name]));
  const seen = new Set<number>();
  return orders.map((o) => {
    const id = int(o.id, 'order.id');
    if (seen.has(id)) throw new LoaderError(`сборочное задание ${id} пришло дважды`, 'WB_FBS_DUPLICATE');
    seen.add(id);
    const at = `задание ${id}`;
    const s = st.get(id);
    if (!s) throw new LoaderError(`${at}: WB не вернул статус`, 'WB_FBS_STATUS_MISSING');
    const supplyId = typeof o.supplyId === 'string' && o.supplyId !== '' ? o.supplyId : null;
    const q = supplyId ? sup.get(supplyId) : undefined;
    if (supplyId && !q) throw new LoaderError(`${at}: поставка ${supplyId} не найдена`, 'WB_FBS_SUPPLY_MISSING');
    const created = ts(o.createdAt, `${at}.createdAt`);
    const whId = int(o.warehouseId, `${at}.warehouseId`);
    return {
      order_id: id, srid: str(o.rid, `${at}.rid`), created_at: created, order_date_msk: mskDate(created),
      nm_id: int(o.nmId, `${at}.nmId`), chrt_id: int(o.chrtId, `${at}.chrtId`), vendor_code: String(o.article ?? ''),
      barcode: String((Array.isArray(o.skus) ? o.skus[0] : '') ?? ''),
      warehouse_id: whId, warehouse_name: wh.get(whId) ?? null,
      office_id: o.officeId === null || o.officeId === undefined ? null : int(o.officeId, `${at}.officeId`),
      delivery_type: str(o.deliveryType, `${at}.deliveryType`),
      // WB отдаёт цены в копейках.
      price_rub: int(o.price, `${at}.price`) / 100, converted_price_rub: int(o.convertedPrice, `${at}.convertedPrice`) / 100,
      is_zero_order: o.isZeroOrder === true,
      supply_id: supplyId, supply_created_at: tsOrNull(q?.createdAt, `${at}.supply.createdAt`),
      supply_closed_at: tsOrNull(q?.closedAt, `${at}.supply.closedAt`), supply_scan_at: tsOrNull(q?.scanDt, `${at}.supply.scanDt`),
      supplier_status: str(s.supplierStatus, `${at}.supplierStatus`), wb_status: str(s.wbStatus, `${at}.wbStatus`),
      observed_at: m.observedAtIso, run_id: m.runId,
    };
  });
}

/** Остаток 0 сохраняется строкой: «закончился» и «не наблюдали» — разные вещи. */
export function normalizeStocks(perWarehouse: ReadonlyArray<{ warehouse: FbsWarehouse; stocks: readonly Json[] }>,
  nmByChrt: ReadonlyMap<number, number>, m: { observedAtIso: string; runId: string; snapshotId: string }): FbsStockRow[] {
  const out: FbsStockRow[] = [];
  const seen = new Set<string>();
  for (const { warehouse, stocks } of perWarehouse) {
    for (const s of stocks) {
      const chrt = int(s.chrtId, `остаток склада ${warehouse.id}.chrtId`);
      const amount = int(s.amount, `остаток ${warehouse.id}/${chrt}`);
      if (amount < 0) throw new LoaderError(`остаток ${warehouse.id}/${chrt} отрицательный`, 'WB_FBS_BAD_ROW');
      const key = `${warehouse.id}|${chrt}`;
      if (seen.has(key)) throw new LoaderError(`остаток ${key} пришёл дважды`, 'WB_FBS_DUPLICATE');
      seen.add(key);
      out.push({ snapshot_id: m.snapshotId, observed_at: m.observedAtIso, snapshot_date_msk: mskDate(m.observedAtIso),
        warehouse_id: warehouse.id, warehouse_name: warehouse.name, chrt_id: chrt, nm_id: nmByChrt.get(chrt) ?? null,
        barcode: String(s.sku ?? ''), amount, run_id: m.runId });
    }
  }
  return out;
}
