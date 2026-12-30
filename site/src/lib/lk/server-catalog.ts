// Каталог для сервера магазина – формат `shop-cli.ts catalog import`: по нему сервер считает сумму заказа, баллы и
// промокоды. Цены – те же, что видит покупатель на странице товара (наличные); groups – разделы для промокодов.
import type { Product } from '../catalog';
import { addonId, variantId, variantText } from './lines.ts';

export const SALE_GROUP = 'sale';
export type ServerProduct = { id: string; title: string; priceRub: number; groups: string[] };

/** Все сочетания вариантов: на странице можно выбрать и то, для которого в базе нет своей цены (берётся цена товара). */
export const choices = (options: Product['options']) =>
  options.reduce<Record<string, string>[]>((all, o) => all.flatMap((c) => o.values.map((v) => ({ ...c, [o.title]: v }))), [{}]);

const cut = (s: string, n: number) => (s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s);

export function serverCatalog(products: Product[], groupsOf: (p: Product) => string[]): ServerProduct[] {
  const out = new Map<string, ServerProduct>();
  for (const p of products) {
    for (const c of choices(p.options)) {
      const e = p.editions.find((x) => p.options.every((o) => x.options[o.title] === c[o.title]));
      const price = e?.price || p.price, old = e ? e.priceOld : p.priceOld;
      if (!(price > 0)) continue;
      const variant = variantText(p.options, c);
      const id = variantId(p.id, variant);
      out.set(id, { id, title: cut(p.title + (variant ? `, ${Object.values(c).join(', ')}` : ''), 200), priceRub: price, groups: [...groupsOf(p), ...(old > price ? [SALE_GROUP] : [])] });
    }
    for (const a of p.addons) if (a.price > 0) out.set(addonId(a.label), { id: addonId(a.label), title: cut(a.label.trim(), 200), priceRub: a.price, groups: ['options'] });
  }
  return [...out.values()];
}
