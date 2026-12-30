// Позиции корзины → позиции сервера магазина (движок shop-modules). Там товар – строка с одной ценой, поэтому вариант
// (память магнитолы) и каждая платная опция – свои строки. Номер считается из текста варианта и опции одинаково в
// каталоге для сервера (pages/server/[file].json.ts) и в корзине: искать вариант по каталогу в браузере не нужно.
export type EngineLine = { productId: string; qty: number };

/** Короткий устойчивый хэш строки (cyrb53) – 53 бита, до 11 знаков. */
export function hash(s: string): string {
  let a = 0xdeadbeef, b = 0x41c6ce57;
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    a = Math.imul(a ^ c, 2654435761);
    b = Math.imul(b ^ c, 1597334677);
  }
  a = Math.imul(a ^ (a >>> 16), 2246822507) ^ Math.imul(b ^ (b >>> 13), 3266489909);
  b = Math.imul(b ^ (b >>> 16), 2246822507) ^ Math.imul(a ^ (a >>> 13), 3266489909);
  return (4294967296 * (2097151 & b) + (a >>> 0)).toString(36);
}

/** Подпись варианта – ровно та, что кладёт в корзину ProductBuy: «Модель: 4+32Gb, Экран: 9"». */
export const variantText = (options: { title: string }[], choice: Record<string, string>) => options.map((o) => `${o.title}: ${choice[o.title]}`).join(', ');
export const variantId = (id: string, variant: string) => `${id}:${variant ? hash(variant) : ''}`;
export const addonId = (label: string) => `opt:${hash(label.trim())}`;

type Item = { id: string; variant: string; addons: string[]; paid?: string[]; qty: number };

/** Опция с доплатой? У корзин, собранных до появления поля paid, – по началу подписи: бесплатные только «Установка (…)» и «Бесплатная …». */
const isPaid = (i: Item, label: string) => (i.paid ? i.paid.includes(label) : !/^(Установка|Бесплатн)/.test(label.trim()));

/** Номера строк сервера для одной позиции: первый – товар с вариантом, дальше платные опции. */
const idsOf = (i: Item) => [variantId(i.id, i.variant), ...i.addons.filter((a) => isPaid(i, a)).map(addonId)];

/** Корзина → строки заказа: товар с вариантом и каждая платная опция – отдельно; одинаковые складываются. */
export function engineLines(items: Item[]): EngineLine[] {
  const sum = new Map<string, number>();
  for (const i of items) for (const id of idsOf(i)) sum.set(id, (sum.get(id) ?? 0) + i.qty);
  return [...sum].map(([productId, qty]) => ({ productId, qty }));
}

/** Бесплатные опции словами – менеджеру в комментарий к заказу. */
export const freeAddons = (items: Item[]) => [...new Set(items.flatMap((i) => i.addons.filter((a) => !isPaid(i, a))))];

/** Позиции, которых в продаже больше нет – сам товар или его платная опция. */
export const goneItems = <T extends Item>(items: T[], dropped: string[]): T[] => items.filter((i) => idsOf(i).some((id) => dropped.includes(id)));

/** Цены позиций – как в каталоге сервера. Чего там нет – прежние. Ничего не изменилось – null. */
export function reprice<T extends Item & { price: number }>(items: T[], prices: Map<string, number>): T[] | null {
  let changed = false;
  const next = items.map((i) => {
    const ids = idsOf(i);
    if (!ids.every((id) => prices.has(id))) return i;
    const price = Math.round(ids.reduce((n, id) => n + prices.get(id)!, 0) * 100) / 100;
    if (price === i.price) return i;
    changed = true;
    return { ...i, price };
  });
  return changed ? next : null;
}
