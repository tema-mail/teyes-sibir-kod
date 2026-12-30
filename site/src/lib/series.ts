// Таблица серий Teyes (data/series-table.ts) для личного сравнения и страницы /teyes-comparison/.
import { isKit } from './sections.ts';
import { MODELS, TABLE, type Param } from '../data/series-table.ts';
type Series = { models: string[]; groups: { title: string; rows: string[][] }[] };

/** Версии 12,3" у CC4 и CC4 Pro в магазине есть, а в таблице производителя нет – в сравнении товаров говорим и про них. */
const WIDE: Record<string, string> = { resolution: '12,3" – 1920×720', size: '12,3"' };
export const series = (): Series => ({
  models: MODELS.map((m) => m.match),
  groups: TABLE.map((g) => ({ title: g.title, rows: g.rows.map((r) => [r.name, ...r.v.map((x, i) => (WIDE[r.id] && /^CC4( Pro)?$/.test(MODELS[i].name) ? `${x}; ${WIDE[r.id]}` : x))]) })),
});

export const param = (id: string): Param => {
  const p = TABLE.flatMap((g) => g.rows).find((r) => r.id === id);
  if (!p) throw new Error(`нет строки ${id}`);
  return p;
};
export const valueOf = (model: string, id: string) => param(id).v[MODELS.findIndex((m) => m.name === model)];

const BASE_KIT = 'teyes';
type P = { section: string; model: string; price: number; editions: { price: number }[] };
const low = (p: P) => Math.min(...(p.editions.length ? p.editions.map((e) => e.price || p.price) : [p.price]).filter(Boolean));
/** Цены серии «от»: магнитола с базовыми проводами и комплект с рамкой под машину; kits – сколько комплектов в каталоге. */
export function priceOf(all: P[], match: string) {
  const same = all.filter((p) => p.model.toLowerCase() === match.toLowerCase().replace('к', p.section === BASE_KIT ? 'k' : 'к'));
  const base = same.filter((p) => p.section === BASE_KIT).map(low), kits = same.filter((p) => isKit(p.section)).map(low);
  return { base: base.length ? Math.min(...base) : 0, kit: kits.length ? Math.min(...kits) : 0, kits: kits.length };
}
