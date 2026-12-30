// Комплекты одной машины → линейки Teyes: вместо сорока почти одинаковых карточек – строка «CC4L от 26 800 ₽» и выбор рамки,
// руля и памяти внутри неё.
import { isRhd } from './cars.ts';

export type LineKit = { id: string; title: string; price: number; model: string };
/** Чем комплект отличается от соседних в той же линейке. */
export type Variant = { frame: string; wheel: string; memory: string };
export type Line<T> = { key: string; name: string; note: string; from: number; kits: (T & { v: Variant })[] };

/** Порядок и смысл линеек – от доступной к старшей. Тексты – по таблице производителя (data/card-details.ts COMPARE). */
export const LINES: { key: string; name: string; note: string }[] = [
  { key: 'CC3L', name: 'Teyes CC3L', note: 'Доступная: CarPlay и Android Auto, экран 1280×720' },
  { key: 'CC4L', name: 'Teyes CC4L', note: 'Новое поколение: Android 14, до 2 камер, режим охраны' },
  { key: 'CC3 2К', name: 'Teyes CC3 2K', note: 'Экран 2000×1200, до 4 камер' },
  { key: 'CC4', name: 'Teyes CC4', note: 'Экран 2000×1200, до 6 камер, обзор 360' },
  { key: 'CC4 12.3', name: 'Teyes CC4 12,3"', note: 'Широкий экран 1920×720, до 6 камер, обзор 360' },
  { key: 'Lux One', name: 'Teyes Lux One', note: 'Широкий экран 12,3", до 4 камер' },
  { key: 'CC4 Pro', name: 'Teyes CC4 Pro', note: 'Самый быстрый процессор, цифровые камеры 360, Wi-Fi 6' },
  { key: 'CC4 Pro 12.3', name: 'Teyes CC4 Pro 12,3"', note: 'Старшая серия с широким экраном' },
];
export const isWide = (title: string) => /12[.,']\s?3/.test(title);
/** У Lux One экран 12,3" всегда – отдельной «широкой» линейки у неё нет. */
export const lineKey = (k: { title: string; model: string }) => (isWide(k.title) && !/lux/i.test(k.model) ? `${k.model} 12.3` : /lux/i.test(k.model) ? 'Lux One' : k.model);

/** Рамка («F1», «тип AB», «11"», «авто с кондиционером»), руль и память – из названия. */
export function variantOf(title: string): Variant {
  const t = title.replace(/12[.,']\s?3"?/, ' ');
  const mem = [...t.matchAll(/(\d{1,2})\s?\+\s?(\d{2,3})\s?gb?/gi)].map((m) => `${m[1]}/${m[2]} ГБ`);
  const f = [...new Set(t.match(/(?<![a-z0-9])F[1-6](?![a-z0-9])/gi)?.map((x) => x.toUpperCase()) || [])];
  const type = t.match(/тип[\s-]*([a-zа-я]{1,3})(?![a-zа-я])/i)?.[1].toUpperCase();
  const letter = t.match(/teyes\s+cc\d\s?l?(?:\s2k)?\s+([A-L])\s/i)?.[1];
  const extra = [...t.matchAll(/\(([^()]*[а-яё][^()]*|\d+(?:[.,]\d)?"|0din|split|nbt|cic|ccc)\)/gi)].map((m) => m[1]).filter((x) => !/^н\.?в/i.test(x));
  return {
    // «F1 F3 … F3» – рамка указана в конце, остальное – перечисление в общем названии
    frame: [f.length > 1 ? t.trim().match(/F[1-6]$/i)?.[0].toUpperCase() || f.join('/') : f[0], type && `тип ${type}`, letter && `вариант ${letter}`, ...extra].filter(Boolean).join(', '),
    wheel: isRhd(t) ? 'правый руль' : /лев[а-я]*\s*руль|left\s*hand/i.test(t) ? 'левый руль' : '',
    memory: mem.length === 1 ? mem[0] : '',
  };
}

export function toLines<T extends LineKit>(kits: T[]): Line<T>[] {
  const by = new Map<string, (T & { v: Variant })[]>();
  kits.forEach((k) => { const key = lineKey(k); by.set(key, [...(by.get(key) || []), { ...k, v: variantOf(k.title) }]); });
  const known = LINES.filter((l) => by.has(l.key));
  const other = [...by.keys()].filter((k) => !LINES.some((l) => l.key === k)).map((key) => ({ key, name: `Teyes ${key}`, note: '' }));
  return [...known, ...other].map((l) => {
    const list = by.get(l.key)!.sort((a, b) => a.price - b.price);
    return { ...l, from: list[0].price, kits: list };
  });
}

/** Подпись варианта: только то, чем он отличается от соседей; ничем – годы из названия. */
export function variantLabel(kit: { title: string; v: Variant }, all: { v: Variant }[], years = ''): string {
  const differs = (k: keyof Variant) => new Set(all.map((x) => x.v[k])).size > 1;
  return (['frame', 'wheel', 'memory'] as const).filter((k) => kit.v[k] && differs(k)).map((k) => kit.v[k]).join(' · ') || years || 'Один вариант';
}
