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

/** Корзина → строки заказа: товар с вариантом и каждая платная опция – отдельно; одинаковые складываются. */
export function engineLines(items: Item[]): EngineLine[] {
  const sum = new Map<string, number>();
  const add = (productId: string, qty: number) => sum.set(productId, (sum.get(productId) ?? 0) + qty);
  for (const i of items) {
    add(variantId(i.id, i.variant), i.qty);
    for (const a of i.addons) if (isPaid(i, a)) add(addonId(a), i.qty);
  }
  return [...sum].map(([productId, qty]) => ({ productId, qty }));
}

/** Бесплатные опции словами – менеджеру в комментарий к заказу. */
export const freeAddons = (items: Item[]) => [...new Set(items.flatMap((i) => i.addons.filter((a) => !isPaid(i, a))))];
