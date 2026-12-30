// Кабинет покупателя и бонусная программа: связь сайта с сервером магазина (движок shop-modules, адрес /api того же хоста).
// Перенос с Doctor E (src/v1/loyalty.ts) без демо в браузере. Без PUBLIC_LOYALTY=api кабинета нет: ни страниц, ни ссылок,
// заказ уходит заявкой, как раньше. Клиент движка (src/vendor/shop-engine, 104 КБ) грузится только там, где нужен:
// кабинет и оформление; карточкам и шапке хватает снимка – имя, баланс, процент. Файлы vendor руками не править.
import { signal } from '@preact/signals';
import type { LoyaltyProgram, ShopApi } from '../../vendor/shop-engine/shop-engine.js';
import program from '../../data/loyalty.json';

type Friend = { enabled?: boolean; discountRub: number; inviterPercent: number; minSubtotalRub: number };
const friend: Friend = program.friend;
/** Правила для текстов сайта; «Приведи друга» выключена в кабинете – её текстов нет. */
export const PROGRAM: LoyaltyProgram & { friend?: Friend; expireAfterDays?: number } = { ...program, friend: friend.enabled === false ? undefined : friend };
export const API_MODE = import.meta.env.PUBLIC_LOYALTY === 'api';
/** Тестовый стенд: плашка в кабинете, письма – в перехватчик. */
export const STAND = import.meta.env.PUBLIC_STAND === '1';

const SNAP_KEY = 'tx-lk-snap';
const browser = typeof window !== 'undefined';
const BASE = import.meta.env.BASE_URL.replace(/\/$/, '');
/** Адрес страницы: lkUrl('account/points') → /account/points/ */
export const lkUrl = (path: string) => `${BASE}/${path}/`;

/** Процент гостя – первого статуса. */
export const BASE_RATE = PROGRAM.levels[0]!.percent;
export interface Snap { name: string | null; email: string | null; available: number; rate: number; level: string | null }
const GUEST: Snap = { name: null, email: null, available: 0, rate: BASE_RATE, level: null };

/** «Запомнить меня» снята: метка – cookie до закрытия браузера, как и сам вход на сервере, общая для всех вкладок.
    Снимок короткого входа без неё не годится: чужому человеку за тем же компьютером имя и баллы не показываем. */
const SHORT = 'tx-lk-short';
const isShort = () => browser && document.cookie.split('; ').includes(`${SHORT}=1`);

function loadSnap(): Snap {
  if (!browser) return GUEST;
  try {
    const s = JSON.parse(localStorage.getItem(SNAP_KEY) || '') as Snap & { short?: boolean };
    if (s.short && !isShort()) { localStorage.removeItem(SNAP_KEY); return GUEST; }
    return typeof s.rate === 'number' ? s : GUEST;
  } catch { return GUEST; }
}
/** Кто вошёл, баланс и процент – без загрузки движка. */
export const snap = signal<Snap>(API_MODE ? loadSnap() : GUEST);
if (browser && API_MODE) window.addEventListener('storage', (e) => { if (e.key === SNAP_KEY) snap.value = loadSnap(); });

/** Баллы за покупку: правило движка – процент от копеек вниз, потом целые баллы вниз (1 балл = 1 ₽). */
export function earnFor(priceRub: number, rate = snap.value.rate): number {
  if (!(priceRub > 0)) return 0;
  return Math.floor(Math.floor((Math.round(priceRub * 100) * Math.round(rate * 100)) / 10_000) / 100);
}
/** «1 балл», «2 балла», «5 баллов». */
export function pointsWord(n: number): string {
  const a = Math.abs(n) % 100, b = a % 10;
  if (a >= 11 && a <= 14) return 'баллов';
  return b === 1 ? 'балл' : b >= 2 && b <= 4 ? 'балла' : 'баллов';
}
export const num = (n: number) => n.toLocaleString('ru-RU');
export const pts = (n: number) => `${num(n)} ${pointsWord(n)}`;
export const rub = (n: number) => `${num(Math.round(n * 100) / 100)} ₽`;
export const days = (n: number) => { const a = n % 100, b = n % 10; return `${n} ${a >= 11 && a <= 14 ? 'дней' : b === 1 ? 'день' : b >= 2 && b <= 4 ? 'дня' : 'дней'}`; };

async function refresh(shop: ShopApi): Promise<void> {
  const a = await shop.account();
  snap.value = a ? { name: a.profile.name || null, email: a.profile.email, available: a.balance.available, rate: a.level.percent, level: a.level.title } : GUEST;
  try { localStorage.setItem(SNAP_KEY, JSON.stringify({ ...snap.value, short: isShort() })); } catch { /* приватный режим – снимок до перезагрузки */ }
}
/** Перечитать снимок: баллы за регистрацию приходят через пару секунд после входа. */
export const syncSnap = (shop: ShopApi) => refresh(shop).catch(() => undefined);

/** «Запомнить меня» у входа: снята – сервер магазина ставит вход до закрытия браузера, а не на год. Смена пароля в
    профиле тоже выдаёт новый вход: метка не даёт короткому стать годовым. */
export const setRemember = (on: boolean) => { document.cookie = `${SHORT}=1; path=/; SameSite=Lax${on ? '; Max-Age=0' : ''}`; };

let pending: Promise<ShopApi> | null = null;
/** Клиент магазина – один на вкладку. Не открылся – ошибка с текстом для покупателя, следующий вызов пробует снова. */
export function getShop(): Promise<ShopApi> {
  pending ??= open().catch((e: unknown) => { pending = null; throw e; });
  return pending;
}
async function open(): Promise<ShopApi> {
  let mod;
  try { mod = await import('../../vendor/shop-engine/shop-engine.js'); } catch { throw new Error('Кабинет не загрузился – проверьте интернет и обновите страницу.'); }
  const shop = mod.createApiShop('', (url, init) => fetch(url, !isShort() ? init : { ...init, headers: { ...(init?.headers as Record<string, string>), 'x-remember': '0' } }));
  try { await refresh(shop); } catch { throw new Error('Кабинет сейчас не отвечает – обновите страницу через минуту.'); }
  shop.subscribe(() => void syncSnap(shop));
  return shop;
}
