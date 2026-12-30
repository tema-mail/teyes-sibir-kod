// Запуск: node --experimental-strip-types --test src/lib/salesDash.test.ts
import test from 'node:test';
import assert from 'node:assert/strict';
import { sales, type SaleOrder } from './salesDash.ts';

const now = new Date(2026, 11, 30, 15);
const order = (id: string, status: string, total: number, daysAgo = 0, source = 'Яндекс'): SaleOrder => ({
  id, n: `TS-${id}`, status, total, source, buyer: 'Иван', at: new Date(2026, 11, 30 - daysAgo, 0, 30).toISOString(), items: [{ t: `Товар ${id}`, q: 1, sum: total }] });
const data = (orders: SaleOrder[], week: number | null = 200) => ({ at: '', orders, visits: { week, month: 1000 } });

test('выручка – только оплаченные; отменённые и ждущие оплату – отдельно', () => {
  const s = sales(data([order('1', 'paid', 100), order('2', 'settled', 300, 6), order('3', 'cancelled', 50), order('4', 'awaiting_payment', 999)]), 'week', now);
  assert.deepEqual([s.all, s.paid, s.revenue, s.avg, s.cancelled, s.lost], [4, 2, 400, 200, 1, 50]);
  assert.deepEqual(s.steps, [['Оформлен', 4], ['Оплачен', 2], ['Отправлен', 1], ['Доставлен', 1]]);
  assert.equal(s.conversion, 1);
});
test('дни – по часам смотрящего, заказ после полуночи – в своём дне, старше периода – мимо', () => {
  const s = sales(data([order('1', 'paid', 100), order('2', 'paid', 70, 7)]), 'week', now);
  assert.equal(s.days.length, 7);
  assert.equal(s.days.at(-1)!.sum, 100);
  assert.equal(s.revenue, 100);
  assert.equal(sales(data([order('2', 'paid', 70, 7)]), 'month', now).revenue, 70);
});
test('нет отчёта Метрики или заказов – прочерк и нули, а не деление на ноль', () => {
  const s = sales(data([], null), 'week', now);
  assert.deepEqual([s.conversion, s.visits, s.avg, s.products.length], [null, null, 0, 0]);
});
test('что покупают и источники – по сумме, повторы складываются', () => {
  const s = sales(data([order('1', 'paid', 10, 0, 'Google'), order('2', 'paid', 50), order('3', 'paid', 45, 0, 'Google')]), 'week', now);
  assert.deepEqual(s.sources, [['Google', 55], ['Яндекс', 50]]);
  assert.equal(s.products[0]![0], 'Товар 2');
});
