import { useEffect, useState } from 'preact/hooks';
import { API_MODE, lkUrl } from '../../lib/lk/loyalty';

/* «Приведи друга» в кабинете: свой код, ссылка и счёт приглашённых. Данные – GET /api/account/referral;
   программа выключена в магазине (404) или демо-сборка – карточки нет. Сбой связи – не «выключена»: так и говорим. */
export type Mine = { code: string; link?: string; invited: number; earned: number; pending: number; terms?: { friendRub: number | null; minSubtotalRub: number; inviterPercent: number | null } };

/** undefined – ещё грузится, null – программы нет (или демо-сборка без сервера), 'error' – сервер не ответил. */
export function useReferral(): { me: Mine | null | undefined | 'error'; again: () => void } {
  const [me, setMe] = useState<Mine | null | undefined | 'error'>(API_MODE ? undefined : null);
  const [n, setN] = useState(0);
  useEffect(() => {
    if (!API_MODE) return;
    let live = true;
    fetch('/api/account/referral', { credentials: 'same-origin' })
      .then(async (r) => (r.status === 404 ? null : r.ok ? ((await r.json()) as Mine) : ('error' as const)))
      .catch(() => 'error' as const)
      .then((v) => live && setMe(v));
    return () => {
      live = false;
    };
  }, [n]);
  return { me, again: () => (setMe(undefined), setN(n + 1)) };
}

/** Карточка на главной кабинета – сама спрашивает сервер. */
export function FriendCardHome() {
  const { me } = useReferral();
  return me && me !== 'error' ? <FriendCard me={me} title="Приведи друга" /> : null;
}

export default function FriendCard({ me, title }: { me: Mine; title: string }) {
  const [done, setDone] = useState('');
  const link = `${location.origin}${lkUrl('store')}?ref=${encodeURIComponent(me.code)}`;
  const copy = async (text: string, what: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setDone(what);
    } catch {
      setDone('Не скопировалось – выделите код и скопируйте вручную');
    }
  };
  return (
    <section class="lk-card lk-ref lk-wide">
      <h2 class="lk-h3">{title}</h2>
      <p class="lk-muted">Друг получает скидку на первый заказ, вы – баллы с его покупки после получения заказа.</p>
      <p class="lk-ref__code"><b>{me.code}</b>
        <button type="button" class="btn btn--ghost" onClick={() => void copy(me.code, 'Код скопирован')}>Скопировать код</button>
        <button type="button" class="btn btn--accent" onClick={() => void copy(link, 'Ссылка скопирована – отправьте её другу')}>Скопировать ссылку</button></p>
      {done && <p class="lk-ok" role="status">{done}</p>}
      <dl class="lk-ref__nums">
        <div><dt>Друзей по вашему коду</dt><dd>{me.invited}</dd></div>
        <div><dt>Баллов получено</dt><dd>{me.earned.toLocaleString('ru-RU')}</dd></div>
        <div><dt>Ждут начисления</dt><dd>{me.pending.toLocaleString('ru-RU')}</dd></div>
      </dl>
    </section>
  );
}
