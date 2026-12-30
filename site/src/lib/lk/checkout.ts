// Сверка корзины с каталогом сервера и попытка оформления. Цены в корзине – из браузера и могли устареть, товар мог уйти
// из продажи: покупатель должен увидеть это до отправки, а не в ответ на неё.
import { signal } from '@preact/signals';
import { cart, cartTotal, replaceCart, type CartItem } from '../store';
import { engineLines, goneItems, hash, reprice } from './lines';

type Answer = { subtotalRub: number; volumeRub: number; lines: { productId: string; priceRub: number }[]; dropped: string[] };
/** wait – ждём ответа, ok – сверено, fail – сервер не ответил (заказ не держим: сумму он всё равно посчитает сам). */
export const checked = signal<{ state: 'wait' | 'ok' | 'fail'; gone: CartItem[]; volumeRub: number }>({ state: 'wait', gone: [], volumeRub: 0 });
/** Цены обновились: сумма корзины до и после. */
export const repriced = signal<{ was: number; now: number } | null>(null);

let seq = 0;
export async function checkCart(): Promise<void> {
  const my = ++seq;
  const lines = engineLines(cart.value);
  if (!lines.length) return;
  checked.value = { ...checked.value, state: 'wait', gone: checked.value.gone.filter((g) => cart.value.some((i) => i.key === g.key)) };
  try {
    const r = await fetch('/api/cart/check', { method: 'POST', credentials: 'same-origin', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ lines }) });
    const a = (await r.json()) as Answer;
    if (my !== seq) return;
    if (!r.ok || !Array.isArray(a.dropped)) throw new Error('сверка не удалась');
    const before = cartTotal.value;
    const next = reprice(cart.value, new Map(a.lines.map((l) => [l.productId, l.priceRub])));
    if (next) { replaceCart(next); repriced.value = { was: before, now: cartTotal.value }; }
    checked.value = { state: 'ok', gone: goneItems(cart.value, a.dropped), volumeRub: a.volumeRub };
  } catch {
    if (my === seq) checked.value = { state: 'fail', gone: [], volumeRub: 0 };
  }
}

/* Попытка оформления: один ключ, пока заказ не изменили, – повтор после обрыва связи вернёт тот же заказ, а не второй.
   Живёт во вкладке и переживает обновление страницы; вместе с ней – то, что покупатель уже ввёл. */
const ATTEMPT = 'tx-order-try', DRAFT = 'tx-order-draft';
export type Attempt = { sig: string; no: string; rnd: string };
export type Draft = { name: string; tel: string; email: string; car: string; way: string };
const read = <T,>(key: string): T | null => { try { return JSON.parse(sessionStorage.getItem(key) || 'null') as T | null; } catch { return null; } };
const write = (key: string, v: unknown) => { try { if (v === null) sessionStorage.removeItem(key); else sessionStorage.setItem(key, JSON.stringify(v)); } catch { /* приватный режим – до обновления страницы */ } };
let current: Attempt | null = null;

/** Та же попытка для того же заказа, иначе новая. В хранилище – хэш заказа, а не телефон с адресом. */
export function attemptFor(order: unknown, make: () => { no: string; rnd: string }): Attempt {
  const sig = hash(JSON.stringify(order));
  current ??= read<Attempt>(ATTEMPT);
  if (current?.sig !== sig) { current = { sig, ...make() }; write(ATTEMPT, current); }
  return current;
}
export const dropAttempt = () => { current = null; write(ATTEMPT, null); };
/** Отказ, после которого тот же ключ не поможет: сервер запомнил ответ. «Уже оформляется» и частота – не отказ. */
export const isRefusal = (status: number, code: string) => status >= 400 && status < 500 && status !== 429 && status !== 401 && code !== 'idempotency_busy';

export const loadDraft = () => read<Draft>(DRAFT);
export const saveDraft = (d: Draft | null) => write(DRAFT, d);
