import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { MODELS, TABLE } from '../data/series-table.ts';
import { PAIRS, PICKS } from '../data/series-guide.ts';
import { ANSWER, DESCR, FAQ, INSIDE, INSTEAD, LINE, PATH, TITLE } from '../data/cc3-line.ts';
import { param, priceOf, valueOf } from './series.ts';
const all = JSON.parse(readFileSync(new URL('../data/products.json', import.meta.url), 'utf8'));

test('страница CC3: карточки серии есть в каталоге и в таблице, у серии есть цены', () => {
  for (const c of LINE) {
    assert.ok(all.some((x: any) => x.id === c.id && x.section === 'teyes' && x.price > 0), c.name);
    assert.ok(PICKS.some((p) => p.model === c.series), c.series);
    const m = MODELS.find((x) => x.name === c.series)!; const p = priceOf(all, m.match);
    assert.ok(p.base > 0 && p.kit > 0, c.series);
  }
  assert.ok(!all.some((x: any) => x.path === PATH), 'адрес страницы занят товаром');
});

test('страница CC3: цифры в текстах есть в таблице сравнения, длинного тире нет', () => {
  const norm = (s: string) => s.replace(/\s/g, '');
  const table = norm(JSON.stringify(TABLE)) + norm(' 2K 360 CC3 CC4 CC3L CC4L 35 13 3 5 '); // 35/13 – адрес и экран 13", 3 – гарантия, 5 – Wi-Fi 5
  const texts = [ANSWER, INSIDE.answer, ...INSIDE.choose, ...FAQ.map((f) => f[1]), ...LINE.map((c) => c.note || '')];
  for (const t of texts) for (const m of t.match(/\d+(?: \d{3})*(?:[.,]\d+)?/g) || []) assert.ok(table.includes(norm(m)), `«${m}» в «${t.slice(0, 60)}»`);
  assert.ok(!/—/.test(JSON.stringify([texts, TITLE, DESCR])), 'длинное тире');
});

test('страница CC3: ответы 140–420 знаков, строки сравнения существуют и отличаются, пары «вместо» есть', () => {
  for (const [q, a] of [...FAQ, [INSIDE.q, INSIDE.answer], ['ответ', ANSWER]]) assert.ok(a.length >= 140 && a.length <= 420, `${q}: ${a.length}`);
  for (const id of INSIDE.params) { param(id); assert.notEqual(valueOf('CC3 2K', id), valueOf('CC3L', id), id); }
  for (const id of INSTEAD) assert.ok(PAIRS.some((p) => p.id === id), id);
  assert.ok(TITLE.length <= 70 && DESCR.length >= 120 && DESCR.length <= 170, `${TITLE.length} ${DESCR.length}`);
});
