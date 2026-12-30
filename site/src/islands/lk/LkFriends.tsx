import { PROGRAM } from '../loyalty';
import FriendCard, { useReferral } from './FriendCard';
import { fmt } from '../store';
import { LkShell } from './LkHome';

/* Раздел кабинета «Друзья»: код, ссылка и счёт – FriendCard, ниже условия словами. Числа – из программы магазина
   (ответ /api/account/referral), поэтому меняются вместе с админкой; программа выключена – так и пишем. */
function Friends() {
  const { me, again } = useReferral();
  if (me === undefined) return <p class="lk-muted">Открываем программу…</p>;
  if (me === 'error')
    return (
      <section class="lk-card" role="alert">
        <p class="lk-muted">Не получилось загрузить программу. Проверьте интернет и попробуйте ещё раз.</p>
        <p><button type="button" class="btn" onClick={again}>Повторить</button></p>
      </section>
    );
  if (!me) return <section class="lk-card"><p class="lk-muted">Сейчас программа «Приведи друга» не действует. Баллы за уже приглашённых друзей сохраняются.</p></section>;
  const t = me.terms;
  return (
    <div class="lk-grid">
      <FriendCard me={me} title="Ваш код" />
      <section class="lk-card lk-how lk-wide">
        <h2 class="lk-h3">Как это работает</h2>
        <ol class="lk-steps">
          <li><b>Отправьте другу ссылку или код</b>По ссылке код подставится сам, иначе друг введёт его при оформлении.</li>
          <li><b>Друг покупает {t?.friendRub ? `на ${fmt(t.friendRub)} дешевле` : 'со скидкой'}</b>Скидка – на первый заказ{t?.minSubtotalRub ? ` от ${fmt(t.minSubtotalRub)}` : ''}.</li>
          <li><b>Вы получаете {t?.inviterPercent ? `${String(t.inviterPercent).replace('.', ',')}% от покупки` : 'баллы с покупки'}</b>Баллами, через {PROGRAM.returnDays} дн. после того, как друг получит заказ.</li>
        </ol>
      </section>
    </div>
  );
}

export default function LkFriends() {
  return <LkShell active="friends">{() => <Friends />}</LkShell>;
}
