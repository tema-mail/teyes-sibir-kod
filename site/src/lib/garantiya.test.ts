import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { GARANTIYA, isMagnitola, sGarantiey } from './garantiya.ts';

const PRODUCTS = JSON.parse(readFileSync(new URL('../data/products.json', import.meta.url), 'utf-8')) as { model: string; section: string; text: string; characteristics: { title: string; value: string }[] }[];

test('магнитола Teyes узнаётся по серии, в том числе с русской «К» и заглавными', () => {
  for (const m of ['CC4', 'CC4 Pro', 'CC4L', 'CC3L', 'CC3 2К', 'CC3 2K', 'CC3', 'CC2', 'Lux One', 'LUX ONE']) assert.equal(isMagnitola(m), true, m);
  for (const m of ['Парктроники', 'Камеры 360', 'Видеорегистраторы', 'Рамка', 'Система охраны', '']) assert.equal(isMagnitola(m), false, m);
});

test('у магнитолы без строки гарантии появляется «3 года», последней строкой', () => {
  const rows = sGarantiey('CC4', [{ title: 'Экран', value: '9"' }]);
  assert.deepEqual(rows.at(-1), GARANTIYA);
  assert.equal(rows.length, 2);
  assert.deepEqual(sGarantiey('CC3L', []), [GARANTIYA]);
});

test('своя строка гарантии не дублируется, аксессуары не трогаем', () => {
  const svoya = [{ title: 'Гарантия', value: 'Официальная гарантия 3 года' }];
  assert.deepEqual(sGarantiey('CC4 Pro', svoya), svoya);
  assert.deepEqual(sGarantiey('Парктроники', []), []);
  assert.deepEqual(sGarantiey('CC4', [], 'USB: 3хUSB 2.0 Гарантия: Официальная гарантия 3 года Комплектация'), []);
});

test('в каталоге: у каждой магнитолы срок 3 года назван ровно один раз – строкой или в описании; у аксессуаров строки нет', () => {
  let magnitol = 0;
  for (const p of PRODUCTS) {
    const g = sGarantiey(p.model, p.characteristics, p.text).filter((c) => /гарант/i.test(c.title));
    const vTekste = /гаранти[яи]\s+3\s+года/i.test(p.text);
    if (isMagnitola(p.model)) { magnitol++; assert.equal(g.length + Number(vTekste), 1, p.model); if (g[0]) assert.match(g[0].value, /3 года/); }
    else if (p.section !== 'signaling') assert.equal(g.length, 0, `${p.section} ${p.model}`); // у StarLine свой срок производителя
    else assert.deepEqual(g, p.characteristics.filter((c) => /гарант/i.test(c.title)));
  }
  assert.ok(magnitol > 3000, String(magnitol));
});
