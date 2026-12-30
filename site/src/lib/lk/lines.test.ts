import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { addonId, engineLines, freeAddons, goneItems, reprice, variantId, variantText } from './lines.ts';
import { choices, serverCatalog } from './server-catalog.ts';
import { serverSettings } from './program.ts';

const read = (f: string) => JSON.parse(readFileSync(new URL(`../../data/${f}`, import.meta.url), 'utf8'));
const products = read('products.json').filter((p: { hidden?: boolean }) => !p.hidden);
const list = serverCatalog(products, (p) => [p.section]);
const price = new Map(list.map((x) => [x.id, x.priceRub]));

test('номера в каталоге сервера годятся движку и не повторяются', () => {
  let n = 0;
  for (const p of products) n += choices(p.options).length;
  const opts = new Set(products.flatMap((p: any) => p.addons.filter((a: any) => a.price > 0).map((a: any) => a.label.trim())));
  assert.equal(list.length, n + opts.size); // совпал бы хэш – строк стало бы меньше
  for (const x of list) {
    assert.match(x.id, /^[A-Za-z0-9_.:-]{1,64}$/);
    assert.ok(x.title.length >= 1 && x.title.length <= 200 && x.priceRub > 0);
  }
});

test('у одной опции одна цена на всех товарах – иначе сервер взял бы чужую', () => {
  const seen = new Map<string, number>();
  for (const p of products) for (const a of p.addons) if (a.price > 0) {
    const l = a.label.trim();
    assert.equal(seen.get(l) ?? a.price, a.price, l);
    seen.set(l, a.price);
  }
});

test('цена корзины = сумма строк сервера: каждый товар, каждый вариант, все опции', () => {
  for (const p of products) for (const c of choices(p.options)) {
    const e = p.editions.find((x: any) => p.options.every((o: any) => x.options[o.title] === c[o.title]));
    const paid = p.addons.filter((a: any) => a.price > 0);
    const screen = (e?.price || p.price) + paid.reduce((s: number, a: any) => s + a.price, 0); // как в ProductBuy
    const lines = engineLines([{ id: p.id, variant: variantText(p.options, c), addons: p.addons.map((a: any) => a.label), paid: paid.map((a: any) => a.label), qty: 2 }]);
    assert.equal(lines.reduce((s, l) => s + price.get(l.productId)! * l.qty, 0), screen * 2, p.path);
  }
});

test('старая корзина без paid и бесплатные опции', () => {
  const items = [{ id: 'a', variant: '', addons: ['Установка (авто до 2015 г. от 3500 руб.)', 'Кабель RCA'], qty: 1 }, { id: 'a', variant: '', addons: [], qty: 2 }];
  assert.deepEqual(engineLines(items), [{ productId: variantId('a', ''), qty: 3 }, { productId: addonId('Кабель RCA'), qty: 1 }]);
  assert.deepEqual(freeAddons(items), ['Установка (авто до 2015 г. от 3500 руб.)']);
});

test('правила программы → настройки сервера', () => {
  const s = serverSettings(read('loyalty.json'));
  assert.equal(s.bonus.signupBonus, '1000');
  assert.equal(s.bonus.maxRedeemBp, '3000');
  assert.deepEqual(s.tiers.levels.map((l) => [l.minSpend, l.cashbackBp]), [['0', '300'], ['5000000', '500'], ['15000000', '700']]);
  assert.equal(s.orders.baseCashbackBp, '300');
  assert.deepEqual(s.referral, { enabled: true, invitee: { kind: 'code', promoCode: 'DRUG' }, inviter: { kind: 'percent', bp: '300' } });
});

test('сверка с сервером: пропавший товар или опция – позиция названа, цена – сервера', () => {
  const a = { id: 'a', variant: '', addons: ['Камера', 'Бесплатная доставка'], paid: ['Камера'], qty: 2, price: 100 };
  const b = { id: 'b', variant: 'Модель: X', addons: [], qty: 1, price: 50 };
  const A = variantId('a', ''), B = variantId('b', 'Модель: X'), C = addonId('Камера');
  assert.deepEqual(goneItems([a, b], [C]).map((i) => i.id), ['a']);
  assert.deepEqual(goneItems([a, b], [B]).map((i) => i.id), ['b']);
  assert.deepEqual(goneItems([a, b], []), []);
  assert.equal(reprice([a, b], new Map([[A, 70], [C, 30], [B, 50]])), null);
  assert.deepEqual(reprice([a, b], new Map([[A, 60], [C, 30], [B, 55]]))!.map((i) => i.price), [90, 55]);
  assert.equal(reprice([a], new Map([[A, 60]])), null); // опции на сервере нет – цену не гадаем
});
