import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { find } from './find.ts';
import { isKit, modelLabel } from './sections.ts';

const read = (f: string) => JSON.parse(readFileSync(new URL(`../data/${f}`, import.meta.url), 'utf8'));
const all = read('products.json');
const alarms = all.filter((p: any) => p.section === 'signaling');

test('сигнализации: четыре комплекта с картинки Артёма, цены как на ней', () => {
  assert.deepEqual(alarms.map((p: any) => [p.model, p.price]), [['Брелок', 18150], ['Телефон', 20650], ['Телефон + GPS', 25450], ['Всё сразу', 30400]]);
  assert.ok(alarms.every((p: any) => !isKit(p.section) && p.path.startsWith('/store/signaling/starline-')));
  assert.equal(modelLabel(alarms[0].path, 'Брелок'), 'Брелок');
  assert.equal(modelLabel('/store/catalog/bmw/x', 'CC4'), 'Teyes CC4');
});
test('сигнализацию находят словами покупателя', () => {
  const items = all.map((p: any) => ({ ...p, fits: [] }));
  for (const q of ['сигнализация', 'старлайн', 'старлайн с автозапуском', 'starline s97', 'сигналка с автозапуском', 'e97', 'сигнализация на камри'])
    assert.equal(find(items, read('cars.json'), q).goods[0]?.section, 'signaling', q);
});
