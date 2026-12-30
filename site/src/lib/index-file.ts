// Разбор /data/catalog.json (pages/data/catalog.json.ts) в браузере: один запрос на страницу, повторный – из памяти.
import type { Card } from './catalog';
import type { CarBrand, Fit } from './cars';
import { u } from './site';

export type Item = Card & { section: string; fits: Fit[] };
export type Index = { items: Item[]; specs: Record<string, [string, string][]>; brands: CarBrand[] };
type Row = [string, string, string, number, number, number, number, string, string, string, string, string, Fit[]];

let wait: Promise<Index> | null = null;
export function loadIndex(): Promise<Index> {
  wait ||= fetch(u('/data/catalog.json')).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
    .then((d: { items: Row[]; specs: Index['specs']; brands: CarBrand[] }) => ({
      specs: d.specs, brands: d.brands,
      items: d.items.map(([id, path, title, price, priceOld, priceCard, from, mark, model, image, brand, section, fits]) =>
        ({ id, path, title, price, priceOld, priceCard, from: !!from, mark, model, image: image && u('/img/p/' + image), brand, section, fits })),
    })).catch((e) => { wait = null; throw e; });
  return wait;
}
export const href = (c: { path: string }) => u(c.path + '/');
