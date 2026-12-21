/**
 * WB FBS (Marketplace API) — ТОЛЬКО ЧТЕНИЕ.
 *
 * F-18: компонент не имеет права записи в WB. Два независимых запрета:
 *   1) белый список «метод + путь» (ALLOWED): у этого API запись остатков — PUT, удаление — DELETE по тому же
 *      адресу, что и чтение (POST), поэтому проверяется пара, а не адрес;
 *   2) токен обязан нести признак «только чтение» (assertReadOnlyToken) — иначе прогон не начинается.
 */
import { wbFetch, type WbHttpOptions } from '../../http/wbHttp.js';
import { isWbAuthStatus, wbAuthError } from '../../http/wbToken.js';
import { LoaderError } from '../../errors.js';
import type { Logger } from '../../logging.js';

const ALLOWED: ReadonlyArray<readonly [string, RegExp]> = [
  ['GET', /^\/api\/v3\/warehouses$/],
  ['GET', /^\/api\/v3\/orders\?[^/]*$/],
  ['GET', /^\/api\/v3\/supplies\?[^/]*$/],
  ['POST', /^\/api\/v3\/orders\/status$/],
  ['POST', /^\/api\/v3\/stocks\/\d+$/],
];
/** Бит поля `s` токена WB: «Только чтение». */
const READ_ONLY_BIT = 30;
const PAGE = 1000;
const MAX_PAGES = 50;

export function assertReadOnlyCall(method: string, path: string): void {
  if (!ALLOWED.some(([m, re]) => m === method && re.test(path))) {
    throw new LoaderError(`вызов ${method} ${path} вне белого списка чтения`, 'WB_FBS_CALL_NOT_ALLOWED');
  }
}

export function assertReadOnlyToken(token: string, secretName: string): void {
  let scope = NaN;
  try {
    const part = token.trim().split('.')[1] ?? '';
    scope = Number((JSON.parse(Buffer.from(part, 'base64url').toString('utf8')) as { s?: unknown }).s);
  } catch { /* ниже — отказ */ }
  if (!Number.isFinite(scope) || Math.floor(scope / 2 ** READ_ONLY_BIT) % 2 !== 1) {
    throw new LoaderError(`у токена ${secretName} нет признака «Только чтение» — загрузчик FBS с ним не запускается`, 'WB_FBS_TOKEN_NOT_READONLY');
  }
}

export interface FbsWarehouse { id: number; name: string }
export type Json = Record<string, unknown>;

export class FbsApi {
  constructor(private readonly host: string, private readonly token: string, private readonly secretName: string,
    private readonly opts: WbHttpOptions, private readonly logger?: Logger) {}

  private async call(method: 'GET' | 'POST', path: string, body?: unknown): Promise<unknown> {
    return (await this.callText(method, path, body)).data;
  }

  private async callText(method: 'GET' | 'POST', path: string, body?: unknown): Promise<{ data: unknown; text: string }> {
    assertReadOnlyCall(method, path);
    const what = `${method} ${path.split('?')[0]}`;
    const res = await wbFetch(`${this.host}${path}`, {
      method, headers: { Authorization: this.token, 'Content-Type': 'application/json' },
      ...(body === undefined ? {} : { body: JSON.stringify(body) }),
    }, this.opts, this.logger);
    if (isWbAuthStatus(res.status)) throw wbAuthError('WB_FBS', this.secretName, res.status, what, res.body);
    if (!res.ok) throw new LoaderError(`${what} -> HTTP ${res.status}: ${(res.body || res.error || '').slice(0, 300)}`, 'WB_FBS_HTTP');
    try { return { data: JSON.parse(res.body) as unknown, text: res.body }; } catch { throw new LoaderError(`${what}: ответ не JSON`, 'WB_FBS_BAD_RESPONSE'); }
  }

  private static list(data: unknown, key: string | null, what: string): Json[] {
    const v = key === null ? data : (data as Json | null)?.[key];
    if (!Array.isArray(v)) throw new LoaderError(`${what}: нет списка${key ? ` ${key}` : ''}`, 'WB_FBS_BAD_RESPONSE');
    return v as Json[];
  }

  async warehouses(): Promise<FbsWarehouse[]> {
    return FbsApi.list(await this.call('GET', '/api/v3/warehouses'), null, 'warehouses')
      .map((w) => ({ id: Number(w.id), name: String(w.name ?? '') }));
  }

  /** Постраничное чтение по курсору next: конец — неполная страница; неподвижный курсор — отказ, а не тихая недогрузка. */
  private async pages(key: string, query: string): Promise<Json[]> {
    const out: Json[] = [];
    let next = '0';
    for (let i = 0; i < MAX_PAGES; i++) {
      // Курсор длиннее 2^53 теряет младшие разряды в JSON.parse, поэтому берётся из текста ответа.
      const { data, text } = await this.callText('GET', `/api/v3/${key}?limit=${PAGE}&next=${next}${query}`);
      const rows = FbsApi.list(data, key, key);
      out.push(...rows);
      if (rows.length < PAGE) return out;
      const n = /"next"\s*:\s*(\d+)/.exec(text)?.[1] ?? '0';
      if (n === '0' || n === next) throw new LoaderError(`${key}: курсор next не движется`, 'WB_FBS_PAGING');
      next = n;
    }
    throw new LoaderError(`${key}: больше ${MAX_PAGES} страниц`, 'WB_FBS_PAGING');
  }

  orders(fromUnix: number, toUnix: number): Promise<Json[]> { return this.pages('orders', `&dateFrom=${fromUnix}&dateTo=${toUnix}`); }
  supplies(): Promise<Json[]> { return this.pages('supplies', ''); }

  async statuses(ids: readonly number[]): Promise<Json[]> {
    const out: Json[] = [];
    for (let i = 0; i < ids.length; i += PAGE) {
      out.push(...FbsApi.list(await this.call('POST', '/api/v3/orders/status', { orders: ids.slice(i, i + PAGE) }), 'orders', 'orders/status'));
    }
    return out;
  }

  async stocks(warehouseId: number, chrtIds: readonly number[]): Promise<Json[]> {
    const out: Json[] = [];
    for (let i = 0; i < chrtIds.length; i += PAGE) {
      out.push(...FbsApi.list(await this.call('POST', `/api/v3/stocks/${warehouseId}`, { chrtIds: chrtIds.slice(i, i + PAGE) }), 'stocks', 'stocks'));
    }
    return out;
  }
}
