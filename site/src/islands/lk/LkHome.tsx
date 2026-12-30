// Кабинет, главная: баланс, статус с прогрессом, последние заказы, правила коротко, приглашение друга.
import { days, lkUrl, pointsWord, PROGRAM, pts, rub } from '../../lib/lk/loyalty';
import { FriendCardHome } from './FriendCard';
import { dateRu, IconCoin, LkShell } from './LkShell';
import type { Account } from '../../vendor/shop-engine/shop-engine.js';

/** Статус: текущий уровень, полоса до следующего, все уровни. */
export function Tier({ a }: { a: Account }) {
  const cur = a.levels.find((l) => l.title === a.level.title) ?? a.levels[0]!;
  const next = a.next ? a.levels.find((l) => l.title === a.next!.title) : null;
  const progress = next ? Math.min(100, Math.max(0, ((a.spentRub - cur.fromRub) / (next.fromRub - cur.fromRub)) * 100)) : 100;
  return (
    <section class="lk-card lk-tier">
      <p class="label">Ваш статус</p>
      <p class="lk-tier__now"><b>{a.level.title}</b> · {a.level.percent}% баллами с каждого заказа</p>
      <div class="lk-bar" role="progressbar" aria-valuenow={Math.round(progress)} aria-valuemin={0} aria-valuemax={100}><i style={{ width: `${progress}%` }} /></div>
      <p class="lk-muted">{a.next ? <>До статуса «{a.next.title}» ({a.next.percent}%) – ещё {rub(a.next.leftRub)} покупок</> : 'Самый высокий статус – спасибо, что вы с нами'}</p>
      <ol class="lk-levels">
        {a.levels.map((l) => (
          <li class={l.title === a.level.title ? 'is-on' : ''}><b>{l.title}</b><span>{l.percent}%</span><small>{l.fromRub ? `от ${rub(l.fromRub)}` : 'с первого заказа'}</small></li>
        ))}
      </ol>
    </section>
  );
}

export default function LkHome() {
  return (
    <LkShell active="home">
      {(a) => (
        <div class="lk-grid">
          <section class="lk-card lk-hero">
            <p class="label">{a.profile.name ? `Здравствуйте, ${a.profile.name}` : a.profile.email}</p>
            <p class="lk-bal"><IconCoin size={34} /><b>{a.balance.available.toLocaleString('ru-RU')}</b><span>{pointsWord(a.balance.available)}</span></p>
            <p class="lk-hero__sub">1 балл = 1 ₽ · можно оплатить до {PROGRAM.maxRedeemPercent}% заказа</p>
            {(a.balance.pending > 0 || a.balance.held > 0) && (
              <ul class="lk-hero__more">
                {a.balance.pending > 0 && <li>ждут начисления: <b>{pts(a.balance.pending)}</b></li>}
                {a.balance.held > 0 && <li>отложены на заказ: <b>{pts(a.balance.held)}</b></li>}
              </ul>
            )}
            <a class="btn btn--accent" href={lkUrl('store')}>В каталог</a>
          </section>
          <Tier a={a} />
          <section class="lk-card lk-last">
            <div class="lk-card__head"><h2 class="lk-h3">Последние заказы</h2><a href={lkUrl('account/orders')}>Все заказы</a></div>
            {a.orders.length === 0 ? (
              <p class="lk-muted">Заказов пока нет. Оформите первый – баллы начислим после получения.</p>
            ) : (
              <ul class="lk-mini">
                {a.orders.slice(0, 3).map((o) => (
                  <li><span>№ {o.externalNum ?? o.id} · {dateRu(o.placedAt)}</span><b>{rub(o.totalRub)}</b><em class={`lk-st lk-st--${o.status}`}>{o.statusTitle}</em></li>
                ))}
              </ul>
            )}
          </section>
          <section class="lk-card lk-how">
            <h2 class="lk-h3">Как копить и тратить</h2>
            <ul>
              <li>Баллы начисляются с суммы, оплаченной деньгами, – через {days(PROGRAM.returnDays)} после получения заказа.</li>
              <li>Баллами можно оплатить до {PROGRAM.maxRedeemPercent}% следующего заказа.</li>
              <li>Чем больше покупок, тем выше статус и процент.</li>
            </ul>
            <a href={lkUrl('account/program')}>Правила бонусной программы</a>
          </section>
          <FriendCardHome />
        </div>
      )}
    </LkShell>
  );
}
