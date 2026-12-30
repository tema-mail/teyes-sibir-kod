// Поиск по магазину: сначала понимаем машину (lib/cars.ts), иначе – слова запроса в названии, с учётом окончаний и опечаток.
import { kitsFor, modelByBody, names, norm, parseQuery, sound, type CarBrand, type Fit, type Names, type Query } from './cars.ts';
import { isGoods, isKit } from './sections.ts';

type Thing = { id: string; title: string; section: string; model: string; price: number; fits: Fit[] };
export type Found<T> = { car: Query | null; kits: T[]; goods: T[]; bodyUsed: boolean };

let dict: { of: CarBrand[]; names: Names } | null = null;
const dictFor = (brands: CarBrand[]) => (dict?.of === brands ? dict : (dict = { of: brands, names: names(brands) })).names;

/** Как спрашивают → как называется в магазине. */
const SAME: [RegExp, string][] = [
  [/регистратор|регик|dvr/, 'видеорегистратор'], [/tpms|давлени|датчик[а-я]* шин|в шинах/, 'давления'], [/парктроник|паркинг|парковочн/, 'парк'],
  [/кругов|360|сюрраунд/, '360'], [/микрофон|микро$/, 'микрофон'], [/сигналк|сигнализац|охранн/, 'сигнализация'], [/автозапуск|автопрогрев|прогрев/, 'автозапуск'], [/старлайн|стар лайн/, 'starline'], [/камер/, 'камер'], [/стекл|пленк/, 'стекло'], [/антенн|gps|жпс/, 'антенна'], [/сканер|obd|обд/, 'obd'],
];
const ALARM = /старлайн|стар лайн|star ?line|сигнализац|сигналк|автозапуск/;
const stem = (w: string) => (w.length > 5 ? w.slice(0, -2) : w.length > 4 ? w.slice(0, -1) : w);

function byWords<T extends Thing>(all: T[], text: string): T[] {
  const asked = norm(text).split(' ').filter((w) => w.length > 1 && !/^(для|на|teyes|тиайс|купить|цена|под|мне|нужен|нужна)$/.test(w))
    .map((w) => SAME.find(([re]) => re.test(w))?.[1] || stem(w));
  if (!asked.length) return [];
  const hit = (title: string, w: string) => title.includes(w) || (w.length > 4 && !/\d/.test(w) && title.split(' ').some((t) => sound(t).startsWith(sound(w))));
  return all.map((p) => ({ p, t: norm(p.title) })).filter(({ t }) => asked.every((w) => hit(t, w)))
    // допы – выше магнитол: слово «камера» или «сигнализация» ищут не ради магнитолы
    .sort((a, b) => Number(isGoods(b.p.section)) - Number(isGoods(a.p.section))).map(({ p }) => p);
}

export function find<T extends Thing>(all: T[], brands: CarBrand[], input: string): Found<T> {
  const text = input.trim();
  if (text.length < 2) return { car: null, kits: [], goods: [], bodyUsed: false };
  // «старлайн» по звуку – Toyota Starlet, поэтому сигнализации отвечаем до разбора машины; «сигнализация на камри» – все комплекты
  if (ALARM.test(norm(text))) {
    const alarms = all.filter((x) => x.section === 'signaling'), exact = byWords(alarms, text);
    return { car: null, kits: [], goods: exact.length ? exact : alarms, bodyUsed: false };
  }
  const kitsAll = all.filter((x) => x.fits.length || isKit(x.section));
  const q = modelByBody(kitsAll, parseQuery(text, brands, dictFor(brands)), brands);
  if (q.brand < 0) return { car: null, kits: [], bodyUsed: false, goods: byWords(all, text) };
  let { kits, bodyUsed } = kitsFor(kitsAll, q, brands);
  if (q.series) { const s = kits.filter((k) => k.model.toLowerCase() === q.series.toLowerCase()); if (s.length) kits = s; }
  if (q.wide) { const s = kits.filter((k) => /12[.,']\s?3/.test(k.title)); if (s.length) kits = s; }
  if (q.memory) { const s = kits.filter((k) => k.title.replace(/\s/g, '').includes(q.memory)); if (s.length) kits = s; }
  // «кнопки веста», «накладка рав4» – машина понятна, но ищут не магнитолу
  const goods = q.rest.length ? byWords(all.filter((x) => isGoods(x.section)), q.rest.join(' ')) : [];
  return { car: q, kits, goods, bodyUsed };
}
/** Годы, на которые есть комплекты, для выбора: от новых к старым. Конец «по сей день» – текущий год. */
export function yearsOf(kits: { fits: Fit[] }[], brand: number, model: number, now: number): number[] {
  const set = new Set<number>();
  kits.forEach((k) => k.fits.filter((f) => f[0] === brand && f[1] === model && f[2] > 0).forEach(([, , from, to]) => { for (let y = from; y <= Math.min(to, now); y++) set.add(y); }));
  return [...set].sort((a, b) => b - a);
}
