import { useState } from 'preact/hooks';
import { rub } from '../../lib/lk/loyalty';
import { applyPromo, dropPromo, PROMO_ON, promoBusy, promoCode, promoResult } from '../../lib/lk/promo';

/* Поле промокода (владелец 15.12.2026) – в корзине и в оформлении. Код запоминается между страницами (promo.ts),
   скидку считает сервер магазина. Телефон оформление кладёт в promoExtra (promo.ts). */
export default function PromoField() {
  const [text, setText] = useState('');
  const [error, setError] = useState('');
  if (!PROMO_ON) return null;
  const code = promoCode.value;
  const r = promoResult.value;
  const busy = promoBusy.value;

  if (code) {
    return (
      <div class="pcode" aria-live="polite">
        <p class="pcode__on">
          <span>
            Промокод <b>{code}</b>
            {r?.ok ? <>: −{rub(r.discountRub)}</> : ''}
          </span>
          <button type="button" class="pcode__drop" onClick={() => (dropPromo(), setError(''))}>Убрать</button>
        </p>
        {r && !r.ok && <p class="field__err" role="alert">{r.message}</p>}
        {r?.ok && !r.combineWithBonuses && <p class="pcode__hint">С этим промокодом баллами не оплатить.</p>}
      </div>
    );
  }

  const submit = async (e: Event) => {
    e.preventDefault();
    e.stopPropagation(); // поле стоит внутри формы оформления – Enter не должен отправлять заказ
    const raw = text.trim();
    if (!raw) return setError('Введите промокод');
    setError('');
    const res = await applyPromo(raw);
    if (res.ok) setText('');
    else setError(res.message);
  };

  return (
    <div class="pcode">
      <div class="pcode__row">
        <label class="field">
          Промокод
          <input
            value={text}
            onInput={(e) => setText((e.target as HTMLInputElement).value)}
            onKeyDown={(e) => e.key === 'Enter' && submit(e)}
            autocomplete="off"
            autocapitalize="characters"
            spellcheck={false}
            maxLength={64}
          />
        </label>
        <button type="button" class="btn btn--ghost" disabled={busy} onClick={submit}>{busy ? 'Проверяем…' : 'Применить'}</button>
      </div>
      {error && <p class="field__err" role="alert">{error}</p>}
    </div>
  );
}
