import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { MODELS, TABLE } from '../data/series-table.ts';
import { ANSWER, FAQ, PAIRS, PICKS } from '../data/series-guide.ts';
import { param, priceOf, series, valueOf } from './series.ts';
const all = JSON.parse(readFileSync(new URL('../data/products.json', import.meta.url), 'utf8'));
const rows = TABLE.flatMap((g) => g.rows);

test('в каждой строке шесть значений, есть объяснение и отличие, якоря не повторяются', () => {
  rows.forEach((r) => { assert.equal(r.v.length, 6, r.id); assert.ok(r.v.every(Boolean) && r.what && r.diff, r.id); });
  assert.equal(new Set(rows.map((r) => r.id)).size, rows.length);
});

test('сверка с таблицей производителя: выборка по каждому столбцу', () => {
  const at = (id: string) => MODELS.map((m) => valueOf(m.name, id));
  assert.deepEqual(at('antutu'), ['670 000', '320 000', '220 000', '290 000', '270 000', '140 000']);
  assert.deepEqual(at('process'), ['6 нм', '6 нм', '11 нм', '12 нм', '12 нм', '28 нм']);
  assert.deepEqual(at('channels'), ['7.1', '7.1', '4.1', '5.1', '4.1', '5.1']);
  assert.deepEqual(at('delay'), ['есть', 'есть', 'нет', 'есть', 'есть', 'есть']);
  assert.deepEqual(at('gyroscope'), ['6-осевой', '6-осевой', 'нет', '6-осевой', 'нет', 'нет']);
  assert.equal(rows.length, 54);
});

test('цифры в текстах есть в таблице', () => {
  const norm = (s: string) => s.replace(/\s/g, '');
  const table = norm(JSON.stringify(TABLE)) + norm(' 2K 4K 360 CC3 CC4 CC3L HD 4–5 35 13'); // 35/13 – адрес, остальное – названия
  const texts = [ANSWER, ...PICKS.flatMap((p) => [p.who, p.plus, p.minus]), ...PAIRS.flatMap((p) => [p.answer, ...p.choose]), ...FAQ.map((f) => f[1])];
  for (const t of texts) for (const m of t.match(/\d+(?: \d{3})*(?:[.,]\d+)?/g) || []) assert.ok(table.includes(norm(m)), `«${m}» в «${t.slice(0, 60)}»`);
  assert.ok(!/—/.test(JSON.stringify([TABLE, texts])), 'длинное тире');
});

test('ответы для поиска: 140–420 знаков, строки пар существуют и правда отличаются', () => {
  for (const [q, a] of [...FAQ, ...PAIRS.map((p) => [p.q, p.answer])]) assert.ok(a.length >= 140 && a.length <= 420, `${q}: ${a.length}`);
  for (const p of PAIRS) for (const id of p.params) { param(id); assert.notEqual(valueOf(p.a, id), valueOf(p.b, id), `${p.id}: ${id}`); }
  assert.deepEqual(PICKS.map((p) => p.model).sort(), MODELS.map((m) => m.name).sort());
});

test('у каждой серии есть карточка, цена и комплекты; у каждой магнитолы каталога серия есть в таблице', () => {
  MODELS.forEach((m) => { const p = priceOf(all, m.match); assert.ok(p.base > 0 && p.kit > 0 && p.kits > 0, m.name); assert.ok(all.some((x: any) => x.id === m.id && x.section === 'teyes'), m.name); });
  const known = series().models.map((m) => m.toLowerCase());
  const lost = new Set(all.filter((p: any) => !['accessories', 'camera', 'teyes'].includes(p.section) && !known.includes(p.model.toLowerCase())).map((p: any) => p.model));
  assert.deepEqual([...lost], []);
});

test('сравнение товаров: CC4 12,3" не получает разрешение обычного экрана молча', () => {
  const s = series(), row = s.groups.flatMap((g) => g.rows).find((r) => r[0] === 'Разрешение')!;
  assert.match(row[1], /1920×720/); assert.match(row[2], /1920×720/); assert.equal(row[6], '1280×720');
});
