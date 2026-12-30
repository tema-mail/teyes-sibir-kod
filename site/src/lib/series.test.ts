import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { COMPARE } from '../data/card-details.ts';
import { withCc3l } from './series.ts';

test('колонка CC3L встаёт в таблицу серий, строки не сдвигаются', () => {
  const s = withCc3l({ models: COMPARE.models.map((m) => m.match), groups: COMPARE.groups });
  assert.equal(s.models.at(-1), 'CC3L');
  s.groups.forEach((g) => g.rows.forEach((r) => assert.equal(r.length, s.models.length + 1, r[0])));
  assert.equal(s.groups.flatMap((g) => g.rows).find((r) => r[0] === 'Разрешение')!.at(-1), '1280×720');
});

test('у каждой магнитолы каталога серия есть в таблице (кроме снятых с продажи)', () => {
  const known = withCc3l({ models: COMPARE.models.map((m) => m.match), groups: [] }).models.map((m) => m.toLowerCase());
  const all = JSON.parse(readFileSync(new URL('../data/products.json', import.meta.url), 'utf8'));
  const lost = new Set(all.filter((p: any) => !['accessories', 'camera', 'teyes'].includes(p.section) && !known.includes(p.model.toLowerCase())).map((p: any) => p.model));
  assert.deepEqual([...lost], []);
});
