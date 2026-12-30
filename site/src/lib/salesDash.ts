// Расчёт раздела «Продажи» кабинета (components/admin/SalesDash.astro) – правила KrownSalesDash.astro: выручка – заказы с отмеченной
// оплатой, без отменённых; дни – по часам того, кто смотрит; визитов нет в отчёте Метрики – null, а не ноль.
export interface SaleOrder { id: string; n: string; at: string; status: string; total: number; buyer: string; source: string; items: { t: string; q: number; sum: number }[] }
export interface SalesData { at: string; orders: SaleOrder[]; visits: { week: number | null; month: number | null } }
export const STATUS: Record<string, string> = { awaiting_payment: 'Ждёт оплаты', paid: 'Оплачен', shipped: 'Отправлен', delivered: 'Доставлен', settled: 'Выполнен', cancelled: 'Отменён' };
const PAID = ['paid', 'shipped', 'delivered', 'settled'], SENT = ['shipped', 'delivered', 'settled'], DONE = ['delivered', 'settled'];
const dayKey = (d: Date) => `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`;

function top(rows: [string, number][]): [string, number][] {
  const sum = new Map<string, number>();
  for (const [k, v] of rows) sum.set(k, (sum.get(k) ?? 0) + v);
  return [...sum].filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]);
}

export function sales(data: SalesData, per: 'week' | 'month', now: Date) {
  const n = per === 'week' ? 7 : 30;
  const days = Array.from({ length: n }, (_, i) => ({ date: new Date(now.getFullYear(), now.getMonth(), now.getDate() - n + 1 + i), sum: 0 }));
  const orders = data.orders.filter((o) => new Date(o.at) >= days[0]!.date);
  const paid = orders.filter((o) => PAID.includes(o.status)), lost = orders.filter((o) => o.status === 'cancelled');
  const byDay = new Map(days.map((d) => [dayKey(d.date), d]));
  for (const o of paid) { const d = byDay.get(dayKey(new Date(o.at))); if (d) d.sum += o.total; }
  const total = (list: SaleOrder[]) => list.reduce((s, o) => s + o.total, 0);
  const count = (st: string[]) => orders.filter((o) => st.includes(o.status)).length;
  const visits = data.visits[per] ?? null, revenue = total(paid);
  return {
    days, orders, all: orders.length, paid: paid.length, revenue, avg: paid.length ? Math.round(revenue / paid.length) : 0,
    cancelled: lost.length, lost: total(lost), visits, conversion: visits ? (paid.length / visits) * 100 : null,
    steps: [['Оформлен', orders.length], ['Оплачен', count(PAID)], ['Отправлен', count(SENT)], ['Доставлен', count(DONE)]] as [string, number][],
    products: top(paid.flatMap((o) => o.items.map((i): [string, number] => [i.t, i.sum]))),
    sources: top(paid.map((o): [string, number] => [o.source, o.total])),
  };
}
