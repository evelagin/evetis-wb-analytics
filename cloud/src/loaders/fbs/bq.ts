/** BigQuery FBS: задания (текущее состояние), журнал смены статусов, снимки остатков. */
import { BigQuery, type JobLoadMetadata } from '@google-cloud/bigquery';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { LoaderError } from '../../errors.js';
import type { FbsOrderRow, FbsStockRow } from './normalize.js';

export const ORDERS = 'RAW_WB_FBS_ORDERS';
export const ORDERS_STAGE = 'RAW_WB_FBS_ORDERS__STAGE';
export const STATUS_LOG = 'RAW_WB_FBS_ORDER_STATUS_LOG';
export const STOCKS = 'RAW_WB_FBS_STOCKS';

export interface FbsBqLike {
  query(o: { query: string; params?: Record<string, unknown>; types?: Record<string, string>; location?: string }): Promise<[unknown[]]>;
  dataset(d: string): { table(t: string): { load(src: string, md: JobLoadMetadata): Promise<unknown> } };
}

/** Колонки задания, кроме first_seen_at / status_since (их ведёт BigQuery). */
const COLS: ReadonlyArray<keyof FbsOrderRow> = [
  'order_id', 'srid', 'created_at', 'order_date_msk', 'nm_id', 'chrt_id', 'vendor_code', 'barcode', 'warehouse_id', 'warehouse_name',
  'office_id', 'delivery_type', 'price_rub', 'converted_price_rub', 'is_zero_order', 'supply_id', 'supply_created_at', 'supply_closed_at',
  'supply_scan_at', 'supplier_status', 'wb_status', 'observed_at', 'run_id',
];

export class FbsBq {
  private readonly bq: FbsBqLike;
  constructor(private readonly projectId: string, private readonly location: string, private readonly dataset: string, client?: FbsBqLike) {
    this.bq = client ?? (new BigQuery({ projectId }) as unknown as FbsBqLike);
  }
  private fqn(t: string): string { return `\`${this.projectId}.${this.dataset}.${t}\``; }

  /** Все chrt_id наших карточек: из платного хранения за 180 суток и из уже загруженных заданий FBS. */
  async chrtIndex(): Promise<Map<number, number>> {
    const [rows] = await this.bq.query({
      query: `SELECT chrt_id, MAX(nm_id) AS nm_id FROM (
                SELECT chrt_id, nm_id FROM ${this.fqn('RAW_WB_PAID_STORAGE')}
                WHERE date_msk >= DATE_SUB(CURRENT_DATE('Europe/Moscow'), INTERVAL 180 DAY) AND chrt_id > 0
                UNION DISTINCT SELECT chrt_id, nm_id FROM ${this.fqn(ORDERS)})
              GROUP BY chrt_id`,
      location: this.location,
    });
    return new Map((rows as Array<{ chrt_id: unknown; nm_id: unknown }>).map((r) => [Number(r.chrt_id), Number(r.nm_id)]));
  }

  private async load(table: string, rows: readonly object[], jobId: string, disposition: 'WRITE_TRUNCATE' | 'WRITE_APPEND'): Promise<void> {
    const dir = mkdtempSync(join(tmpdir(), 'wb_fbs_'));
    try {
      const file = join(dir, 'rows.jsonl');
      writeFileSync(file, rows.map((r) => JSON.stringify(r)).join('\n') + '\n', 'utf8');
      await this.bq.dataset(this.dataset).table(table).load(file, {
        sourceFormat: 'NEWLINE_DELIMITED_JSON', writeDisposition: disposition, createDisposition: 'CREATE_NEVER', jobId, location: this.location,
      });
    } finally { rmSync(dir, { recursive: true, force: true }); }
  }

  /**
   * Задания: stage → одна транзакция. Строки не удаляются: задание, выпавшее из окна чтения, остаётся с последним
   * известным статусом. Смена пары статусов добавляет строку в журнал: WB времени приёмки не отдаёт (scanDt пуст),
   * а первый прогон, увидевший «sorted», ограничивает его сверху с точностью до часа.
   * MERGE не откатывает состояние назад: более старое наблюдение не применяется.
   */
  async mergeOrders(rows: readonly FbsOrderRow[], jobId: string): Promise<void> {
    if (rows.length === 0) return;
    await this.load(ORDERS_STAGE, rows, jobId, 'WRITE_TRUNCATE');
    const t = this.fqn(ORDERS); const s = this.fqn(ORDERS_STAGE);
    const changed = 't.supplier_status != s.supplier_status OR t.wb_status != s.wb_status';
    await this.bq.query({
      query: `BEGIN
  DECLARE stage_count, stage_keys, merged_count INT64;
  BEGIN TRANSACTION;
  SET (stage_count, stage_keys) = (SELECT AS STRUCT COUNT(*), COUNT(DISTINCT order_id) FROM ${s});
  IF stage_count != @expected OR stage_keys != @expected THEN
    RAISE USING MESSAGE = FORMAT('WB_FBS_STAGE: ожидалось %d заданий, строк %d, ключей %d', @expected, stage_count, stage_keys);
  END IF;
  INSERT INTO ${this.fqn(STATUS_LOG)} (order_id, srid, supplier_status, wb_status, prev_supplier_status, prev_wb_status, prev_observed_at, observed_at, run_id)
  SELECT s.order_id, s.srid, s.supplier_status, s.wb_status, t.supplier_status, t.wb_status, t.observed_at, s.observed_at, s.run_id
  FROM ${s} s LEFT JOIN ${t} t ON t.order_id = s.order_id
  WHERE t.order_id IS NULL OR (s.observed_at > t.observed_at AND (${changed}));
  MERGE ${t} t USING ${s} s ON t.order_id = s.order_id
  WHEN MATCHED AND s.observed_at > t.observed_at THEN UPDATE SET
    status_since = IF(${changed}, s.observed_at, t.status_since),
    ${COLS.filter((c) => c !== 'order_id').map((c) => `${c} = s.${c}`).join(', ')}
  WHEN NOT MATCHED THEN INSERT (${COLS.join(', ')}, first_seen_at, status_since)
    VALUES (${COLS.map((c) => `s.${c}`).join(', ')}, s.observed_at, s.observed_at);
  SET merged_count = (SELECT COUNT(*) FROM ${t} t JOIN ${s} s ON t.order_id = s.order_id AND t.observed_at >= s.observed_at);
  IF merged_count != @expected THEN
    RAISE USING MESSAGE = FORMAT('WB_FBS_TARGET: ожидалось %d заданий, записано %d', @expected, merged_count);
  END IF;
  COMMIT TRANSACTION;
EXCEPTION WHEN ERROR THEN
  ROLLBACK TRANSACTION;
  RAISE USING MESSAGE = @@error.message;
END;`,
      params: { expected: rows.length }, types: { expected: 'INT64' }, location: this.location,
    });
  }

  /** Снимок остатков — добавление; повтор с тем же jobId BigQuery отклоняет, дубля нет. */
  async appendStocks(rows: readonly FbsStockRow[], jobId: string): Promise<void> {
    if (rows.length === 0) throw new LoaderError('WB не вернул ни одного остатка FBS', 'WB_FBS_STOCKS_EMPTY');
    await this.load(STOCKS, rows, jobId, 'WRITE_APPEND');
  }
}
