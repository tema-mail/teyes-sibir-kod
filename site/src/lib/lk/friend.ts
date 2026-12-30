import { signal } from '@preact/signals';
import { API_MODE } from './loyalty';

/* «Код друга» – поле в корзине и оформлении. Код приходит ссылкой ?ref=КОД или вводится руками, живёт в браузере до
   заказа. Скидку считает сервер магазина (POST /api/referral/check и заказ); модуль выключен (404) – поля нет. */
const KEY = 'de_friend';
const isBrowser = typeof window !== 'undefined';
const clean = (s: string) => s.replace(/\s+/g, '').toUpperCase().slice(0, 32);
const load = () => {
  try {
    return localStorage.getItem(KEY) || '';
  } catch {
    return '';
  }
};
export const friendCode = signal(isBrowser ? load() : '');
/** null – ещё не спрашивали, false – программа выключена */
export const friendOn = signal<boolean | null>(API_MODE ? null : false);
export const friendNote = signal('');
/** Скидка по принятому коду – для итога гостя (вошедшему считает сервер, quote.friendRub). */
export const friendOff = signal<{ rub?: number; percent?: number; min?: number } | null>(null);
/** goods – товары до скидок: порог сервер сверяет с ними (quote-server.ts), left – остаток после скидки за сумму. */
export function friendDiscount(goods: number, left: number): number {
  const o = friendCode.value ? friendOff.value : null;
  if (!o || (o.min && goods < o.min)) return 0;
  return Math.min(left, o.rub ?? Math.floor(left * (o.percent ?? 0)) / 100);
}

export function setFriend(code: string) {
  friendCode.value = clean(code);
  try {
    if (friendCode.value) localStorage.setItem(KEY, friendCode.value);
    else localStorage.removeItem(KEY);
  } catch {}
}
type Check = { valid: true; discountRub?: number; discountPercent?: number; minSubtotalRub?: number } | { valid: false; message?: string };
/** Проверить код. Возвращает текст ошибки или пусто. */
export async function checkFriend(code: string): Promise<string> {
  try {
    const r = await fetch('/api/referral/check', { method: 'POST', credentials: 'same-origin', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ code: clean(code) }) });
    if (r.status === 404) return (friendOn.value = false), 'Программа сейчас не действует';
    if (r.status === 429) return 'Слишком много попыток – подождите минуту';
    const b = (await r.json().catch(() => null)) as Check | null;
    if (!r.ok || !b) return 'Не удалось проверить код – попробуйте ещё раз';
    friendOn.value = true;
    if (!b.valid) return b.message || 'Такого кода нет';
    friendOff.value = { rub: b.discountRub, percent: b.discountPercent, min: b.minSubtotalRub };
    const off = b.discountRub ? `${b.discountRub.toLocaleString('ru-RU')} р.` : b.discountPercent ? `${b.discountPercent} %` : '';
    friendNote.value = off ? `Скидка ${off} на первый заказ${b.minSubtotalRub ? ` от ${b.minSubtotalRub.toLocaleString('ru-RU')} р.` : ''}` : 'Код принят';
    return '';
  } catch {
    return 'Не удалось проверить код – проверьте интернет';
  }
}
/** Включена ли программа: спрашиваем один раз, когда поле понадобилось. Сохранённый код проверяем сразу. */
let asked = false;
export function askFriend() {
  if (!API_MODE || asked) return;
  asked = true;
  /* сервер ответил «кода нет» или «программа выключена» – код убираем: поля для «Убрать» тогда нет, а заказ с ним отклонят.
     Не ответил (friendOn так и null) – код остаётся, перед заказом его проверят ещё раз (Order.tsx) */
  void checkFriend(friendCode.peek() || 'CHECK').then((e) => e && friendCode.peek() && friendOn.peek() !== null && setFriend(''));
}
/** Ссылка друга: ?ref=КОД */
export function catchRef() {
  const ref = new URLSearchParams(location.search).get('ref');
  if (ref && /^[A-Za-z0-9-]{3,32}$/.test(ref)) setFriend(ref);
}
