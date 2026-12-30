import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { carName, fitsOf, type CarBrand } from './cars.ts';
import { isKit } from './sections.ts';
import { find, yearsOf } from './find.ts';

const read = (f: string) => JSON.parse(readFileSync(new URL(`../data/${f}`, import.meta.url), 'utf8'));
const B: CarBrand[] = read('cars.json');
const ALL = read('products.json').map((p: any) => ({ id: p.id, title: p.title, section: p.section, model: p.model, price: p.price,
  fits: isKit(p.section) ? fitsOf(p.title, B, p.section) : [] }));
const ask = (s: string) => find(ALL, B, s) as any;

test('аксессуары находятся словами покупателя', () => {
  const want: Record<string, RegExp> = { 'регистратор': /видеорегистратор/i, 'парктроники черные': /парк.*черн/i, 'датчики давления в шинах': /tpms/i, 'микрофон': /микрофон/i, 'камера заднего вида': /камера заднего/i, 'обзор 360': /360/, 'dvr': /dvr|регистратор/i };
  for (const [q, re] of Object.entries(want)) { const r = ask(q); assert.equal(r.car, null, q); assert.ok(r.goods.length > 0 && re.test(r.goods[0].title), `${q} → ${r.goods[0]?.title}`); }
});

test('серия, память и экран сужают список', () => {
  assert.ok(ask('камри 2012 cc4 pro').kits.every((k: any) => k.model === 'CC4 Pro'));
  assert.ok(ask('рав4 2015 12.3').kits.every((k: any) => /12\.3/.test(k.title)));
  assert.ok(ask('прадо 150 8/128').kits.every((k: any) => /8\+128/.test(k.title)));
});

test('машины нет в магазине – говорим об этом, а не подсовываем чужую', () => {
  const r = ask('zeekr 001');
  assert.equal(carName(B, r.car.brand, r.car.model), 'Zeekr 001');
  assert.equal(r.kits.length, 0);
});

test('пустой и бессмысленный запрос', () => {
  for (const s of ['', ' ', 'а', '!!!', 'ъъъъъъ', '<script>']) { const r = ask(s); assert.equal(r.kits.length, 0, s); assert.equal(r.car, null, s); }
});

test('годы для выбора – без «по сей день» в будущем', () => {
  const r = ask('камри');
  const y = yearsOf(r.kits, r.car.brand, r.car.model, 2026);
  assert.ok(y[0] <= 2026 && y.includes(2012) && y.at(-1)! >= 1980);
});

test('выбор марки и модели из списков понимается так же, как текст', () => {
  const bad: string[] = [];
  B.forEach((b, i) => b.models.forEach((m, j) => {
    const text = `${carName(B, i, j)} 2015`;
    const car = ask(text).car;
    if (car?.brand !== i || car?.model !== j || car?.year !== 2015) bad.push(`${text} → ${car ? carName(B, car.brand, car.model) + ' ' + car.year : '–'}`);
  }));
  assert.deepEqual(bad, []);
});
