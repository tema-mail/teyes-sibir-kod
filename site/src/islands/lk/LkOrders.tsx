// Кабинет: «Баллы» (баланс, статус, история) и «Заказы». Статусы меняет магазин в своей админке.
import { useState } from 'preact/hooks';
import { days, pointsWord, PROGRAM, pts, rub } from '../../lib/lk/loyalty';
import type { Account, OrderView, ShopApi } from '../../vendor/shop-engine/shop-engine.js';
import { Tier } from './LkHome';
import { dateRu, IconCoin, LkShell } from './LkShell';

function PointsView({ a }: { a: Account }) {
  const num = new Map(a.orders.map((o) => [o.id, o.externalNum ?? o.id]));
  return (
    <div class="lk-grid">
      <section class="lk-card lk-hero">
        <p class="label">Можно потратить</p>
        <p class="lk-bal"><IconCoin size={34} /><b>{a.balance.available.toLocaleString('ru-RU')}</b><span>{pointsWord(a.balance.available)}</span></p>
        <ul class="lk-hero__more">
          <li>ждут начисления: <b>{pts(a.balance.pending)}</b></li>
          <li>отложены на неоплаченные заказы: <b>{pts(a.balance.held)}</b></li>
        </ul>
      </section>
      <Tier a={a} />
      <section class="lk-card lk-wide">
        <h2 class="lk-h3">История</h2>
        {a.history.length === 0 ? (
          <p class="lk-muted">Пока пусто.</p>
        ) : (
          <ul class="lk-hist">
            {a.history.map((h) => (
              <li>
                <span class="lk-hist__when">{dateRu(h.at)}</span>
                <span class="lk-hist__what">{h.text}{h.orderId ? ` · заказ № ${num.get(h.orderId) ?? h.orderId}` : ''}</span>
                <b class={`lk-hist__pts${h.points > 0 ? ' is-plus' : h.points < 0 ? ' is-minus' : ''}`}>
                  {h.points > 0 ? `+${h.points.toLocaleString('ru-RU')}` : h.points < 0 ? `−${(-h.points).toLocaleString('ru-RU')}` : '–'}
                </b>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}

function OrderCard({ o, shop }: { o: OrderView; shop: ShopApi }) {
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const act = (fn: () => Promise<void>) => async () => {
    setBusy(true);
    setError('');
    try {
      await fn();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Не получилось');
    } finally {
      setBusy(false);
    }
  };
  /* промокод, код друга или скидка за сумму: сервер отдаёт товары по цене и итог – разница и есть скидка */
  const off = Math.round((o.lines.reduce((n, l) => n + l.amountRub, 0) - o.pointsSpent - o.totalRub) * 100) / 100;
  return (
    <article class="lk-card lk-order">
      <div class="lk-card__head">
        <h2 class="lk-h3">№ {o.externalNum ?? o.id}</h2>
        <em class={`lk-st lk-st--${o.status}`}>{o.statusTitle}</em>
      </div>
      <p class="lk-muted">{dateRu(o.placedAt)}</p>
      <ul class="lk-lines">
        {o.lines.map((l) => <li><span>{l.title} × {l.qty}</span><b>{rub(l.amountRub)}</b></li>)}
      </ul>
      <dl class="lk-order__sum">
        {off > 0 && <div><dt>Скидка</dt><dd>−{rub(off)}</dd></div>}
        {o.pointsSpent > 0 && <div><dt>Баллами</dt><dd>−{pts(o.pointsSpent)}</dd></div>}
        <div><dt>К оплате</dt><dd>{rub(o.totalRub)}</dd></div>
        {o.pointsEarn > 0 && o.status !== 'cancelled' && <div><dt>Баллы за заказ</dt><dd>+{pts(o.pointsEarn)}{o.status === 'settled' ? '' : o.status === 'delivered' ? ` – через ${days(PROGRAM.returnDays)} после получения` : ' – после получения'}</dd></div>}
      </dl>
      {error && <p class="field__err" role="alert">{error}</p>}
      <div class="lk-order__btns">
        {o.canCancel && <button type="button" class="btn btn--ghost" disabled={busy} onClick={act(() => shop.cancelOrder(o.id))}>Отменить заказ</button>}
      </div>
    </article>
  );
}

export function LkPoints() {
  return <LkShell active="points">{(a) => <PointsView a={a} />}</LkShell>;
}

export function LkOrders() {
  return (
    <LkShell active="orders">
      {(a, shop) =>
        a.orders.length === 0 ? (
          <section class="lk-card"><p class="lk-muted">Заказов пока нет. Оформите первый – баллы начислим через {days(PROGRAM.returnDays)} после получения.</p></section>
        ) : (
          <div class="lk-grid">{a.orders.map((o) => <OrderCard key={o.id} o={o} shop={shop} />)}</div>
        )
      }
    </LkShell>
  );
}
