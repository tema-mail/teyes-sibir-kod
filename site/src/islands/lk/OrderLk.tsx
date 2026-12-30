// Оформление через сервер магазина (сборка PUBLIC_LOYALTY=api): гость – /api/guest-orders, вошедший – клиент движка (баллы).
// Суммы, скидки и баллы считает сервер. Логика отправки – с Doctor E (src/v1/islands/Order.tsx): один ключ на попытку,
// поэтому повтор после обрыва связи вернёт тот же заказ, а не второй. Оплаты на сайте нет – её согласует менеджер.
import { useEffect, useState } from 'preact/hooks';
import { cart, cartTotal, clearCart, useMounted } from '../../lib/store';
import { leadFields } from '../../lib/attribution';
import { phoneFull } from '../../lib/phone';
import PhoneField from '../PhoneField';
import OrderItems from '../OrderItems';
import FriendField from './FriendField';
import PromoField from './PromoField';
import { engineLines, freeAddons } from '../../lib/lk/lines';
import { earnFor, getShop, lkUrl, num, pointsWord, PROGRAM, pts, rub, snap } from '../../lib/lk/loyalty';
import { checkFriend, friendCode, friendDiscount, friendOff, friendOn, setFriend } from '../../lib/lk/friend';
import { dropPromo, promoCode, promoExtra, promoItemsDiscount, promoResult, recheckPromo } from '../../lib/lk/promo';
import { setUsePointsChoice, usePointsChoice } from '../../lib/lk/points';
import type { QuoteView } from '../../vendor/shop-engine/shop-engine.js';

const MEMO = 'tx-lead-contact'; // имя и телефон с прошлой заявки
const LAST = 'tx-last-order';
const WAYS = ['Установка в сервисе', 'Заберу сам'];
const isNetwork = (e: unknown) => (e as { code?: unknown } | null)?.code === 'network';
const rnd = () => Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, '0')).join('');
/** Номер с секундами: два заказа в одну минуту – разные номера. */
const orderNo = (d = new Date()) => { const z = (n: number) => String(n).padStart(2, '0'); return `TS-${String(d.getFullYear()).slice(2)}${z(d.getMonth() + 1)}${z(d.getDate())}-${z(d.getHours())}${z(d.getMinutes())}${z(d.getSeconds())}`; };
/** Половинка эмодзи на конце обрезанной строки – ошибка базы: убираем. */
const cut = (s: string, n: number) => s.trim().slice(0, n).replace(/[\uD800-\uDBFF]$/, '');
const attribution = () => { const { 'Источник': source, 'Страница заявки': page, 'Страница входа': landing, ...marks } = leadFields(); return { source, page, landing, marks }; };
/** Попытка оформления живёт, пока заказ не изменили. */
let attempt: { sig: string; no: string; rnd: string } | null = null;

type Done = { no: string; total: number; recount?: number; lk: boolean };

export default function OrderLk({ storeHref, policyHref, phone }: { storeHref: string; policyHref: string; phone: string }) {
  const ready = useMounted();
  const [name, setName] = useState('');
  const [tel, setTel] = useState('');
  const [email, setEmail] = useState('');
  const [car, setCar] = useState('');
  const [way, setWay] = useState(WAYS[0]);
  const [agree, setAgree] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState<Done | null>(null);
  const [q, setQ] = useState<QuoteView | null>(null);
  const [qError, setQError] = useState('');
  const [again, setAgain] = useState(0);

  useEffect(() => {
    try {
      const m = JSON.parse(localStorage.getItem(MEMO) || '{}');
      setName((v) => v || m.name || '');
      setTel((v) => v || m.tel || '');
      const last = JSON.parse(sessionStorage.getItem(LAST) || 'null');
      if (last?.no && !cart.value.length) setDone(last); else sessionStorage.removeItem(LAST);
    } catch { /* приватный режим */ }
  }, []);

  const loggedIn = ready && snap.value.email !== null;
  /* вошедшему – контакты из профиля; сессия истекла – снимок сам станет гостевым */
  useEffect(() => {
    if (!loggedIn) return;
    getShop().then((s) => s.account()).then((a) => {
      if (!a) return;
      setName((v) => v || a.profile.name);
      setEmail((v) => v || a.profile.email);
      const d = a.profile.phone.replace(/\D/g, '').slice(-10);
      if (d.length === 10) setTel((v) => v || d);
    }).catch(() => undefined);
  }, [loggedIn]);

  const items = ready ? cart.value : [];
  const lines = engineLines(items);
  const key = lines.map((l) => `${l.productId}*${l.qty}`).join(',');
  const usePoints = usePointsChoice.value;
  const pr = promoResult.value;
  const promo = ready && promoCode.value && pr?.ok ? pr : null;
  const noPoints = !!promo && !promo.combineWithBonuses;
  useEffect(() => { if (noPoints && usePoints) setUsePointsChoice(false); }, [noPoints, usePoints]);

  /* расчёт для вошедшего: сколько баллов спишется, сколько начислим, скидка друга */
  useEffect(() => {
    if (!loggedIn || !lines.length || done) return setQ(null);
    let live = true;
    getShop()
      .then((s) => s.quote({ lines, usePoints, ...(friendCode.value && !promoCode.value ? { friendCode: friendCode.value } : {}) }))
      .then((r) => live && (setQ(r), setQError('')))
      .catch((e: unknown) => live && (setQ(null), setQError(e instanceof Error ? e.message : 'Кабинет не ответил')));
    return () => { live = false; };
  }, [loggedIn, key, usePoints, !!done, friendCode.value, promoCode.value, again]);

  const full = phoneFull(tel);
  useEffect(() => { promoExtra.value = full ? { phone: full.replace(/\D/g, '') } : {}; }, [full]);

  if (!ready) return null;
  if (done) return (
    <div class="order__done" role="status">
      <h2>Заказ № {done.no} принят</h2>
      <p>Сумма – <b>{rub(done.total)}</b>. Мы свяжемся с вами, чтобы подтвердить заказ, время и способ оплаты. Если удобнее – позвоните: <a href={`tel:${phone.replace(/[^\d+]/g, '')}`}>{phone}</a>.</p>
      {done.recount !== undefined && <p class="field__err" role="alert">Сумма пересчитана: было {rub(done.recount)}. Цена или скидка изменилась, пока вы оформляли заказ. Не подходит – позвоните, заказ отменим.</p>}
      {done.lk ? <a class="btn btn--accent" href={lkUrl('account/orders')}>Мои заказы</a> : (
        <p class="order__note">Зарегистрируйтесь на почту из заказа – {pts(PROGRAM.signupBonus)} на следующую покупку. <a href={lkUrl('account')}>Личный кабинет</a></p>
      )}
      <a class="btn btn--ghost" href={storeHref}>Вернуться в магазин</a>
    </div>
  );
  if (!items.length) return <div class="order__done"><p>Корзина пуста.</p><a class="btn btn--accent" href={storeHref}>Перейти в магазин</a></div>;

  /* промокод и код друга вместе сервер не принимает: выбран промокод – друга не считаем */
  const friendRub = promo ? 0 : loggedIn ? (q?.friendRub ?? 0) : friendDiscount(cartTotal.value, cartTotal.value);
  const base = loggedIn && q ? q.payRub + (promo ? (q.friendRub ?? 0) : 0) : cartTotal.value - friendRub;
  const total = Math.max(0, base - promoItemsDiscount.value);
  const earn = q && !promo ? q.earn : earnFor(total);

  const submit = async (e: Event) => {
    e.preventDefault();
    if (busy) return;
    const er: Record<string, string> = {};
    if (name.trim().length < 2) er.name = 'Напишите, как к вам обращаться';
    if (!full) er.tel = 'Нужен номер телефона: 10 цифр после +7';
    if (email.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email.trim())) er.email = 'Проверьте адрес почты';
    if (!agree) er.agree = 'Нужно согласие на обработку данных';
    /* сумма на экране обязана быть той, что посчитал сервер */
    if (loggedIn && !q) { setAgain(again + 1); er.send = qError || 'Сумма ещё не посчитана – подождите секунду и нажмите ещё раз.'; }
    setErrors(er);
    if (Object.keys(er).length) return;
    const code = promoCode.value || undefined;
    const friend = code ? undefined : friendCode.value || undefined;
    if (!loggedIn && friend && !friendOff.value) {
      setBusy(true);
      const err = await checkFriend(friend);
      setBusy(false);
      if (err && friendOn.value !== null) setFriend('');
      return setErrors({ send: err ? `Код друга: ${err}.` : 'Учли скидку по коду друга – проверьте сумму и нажмите ещё раз.' });
    }
    const comment = [car.trim(), ...freeAddons(items)].filter(Boolean).join('; ');
    const recipient: Record<string, string> & { name: string; phone: string } = {
      name: cut(name, 100), phone: full, ...(email.trim() ? { email: email.trim() } : {}), city: 'Новосибирск',
      delivery: way, payment: 'По согласованию с менеджером', ...(comment ? { comment: cut(comment, 300) } : {}),
    };
    const sig = JSON.stringify([lines, recipient, usePoints, code ?? '', friend ?? '', loggedIn]);
    if (attempt?.sig !== sig) attempt = { sig, no: orderNo(), rnd: rnd() };
    const a = attempt;
    const meta = { externalNum: a.no, attribution: attribution() };
    const codes = { ...(code ? { promoCode: code } : {}), ...(friend ? { friendCode: friend } : {}) };
    setBusy(true);
    let payRub = total;
    try {
      if (loggedIn) {
        const shop = await getShop();
        const input = { lines, usePoints, meta, recipient, idempotencyKey: `ts:${a.no}:${a.rnd}`, ...codes };
        payRub = (await shop.placeOrder(input).catch((err: unknown) => { if (!isNetwork(err)) throw err; return shop.placeOrder(input); })).payRub;
      } else {
        const r = await fetch('/api/guest-orders', {
          method: 'POST', credentials: 'same-origin', headers: { 'content-type': 'application/json', 'idempotency-key': `guest:${a.no}:${a.rnd}` },
          body: JSON.stringify({ lines, meta, recipient, ...codes, consent: { pdn: true } }),
        });
        const body = (await r.json().catch(() => null)) as { orderId?: string; payRub?: number; message?: string } | null;
        if (!r.ok || !body?.orderId) {
          if (r.status >= 400 && r.status < 500 && r.status !== 429) attempt = null; // эти данные не примут и при повторе
          throw new Error(r.status === 429 ? 'Слишком много попыток – подождите минуту' : (r.status < 500 && body?.message) || '');
        }
        payRub = body.payRub ?? total;
      }
    } catch (err) {
      const own = err instanceof Error && err.message && !isNetwork(err) && !(err instanceof TypeError);
      setErrors({ send: own ? (err as Error).message : `Не получилось отправить заказ – попробуйте ещё раз или позвоните: ${phone}. Корзина сохранена.` });
      setBusy(false);
      if (code) void recheckPromo();
      return;
    }
    attempt = null;
    const ok: Done = { no: a.no, total: payRub, lk: loggedIn, ...(payRub - total >= 1 ? { recount: total } : {}) };
    try {
      localStorage.setItem(MEMO, JSON.stringify({ name: name.trim(), tel }));
      sessionStorage.setItem(LAST, JSON.stringify(ok));
    } catch { /* приватный режим */ }
    clearCart();
    setFriend('');
    dropPromo();
    setUsePointsChoice(false);
    setBusy(false);
    setDone(ok);
    scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <form class="order" onSubmit={submit} noValidate>
      <section class="order__items">
        <h2>Ваш заказ</h2>
        <OrderItems />
        <div class="order__codes"><PromoField />{!promoCode.value && <FriendField />}</div>
        {loggedIn && q && q.maxPoints > 0 && !noPoints && (
          <label class="check order__points">
            <input type="checkbox" checked={usePoints} onChange={(e) => setUsePointsChoice((e.target as HTMLInputElement).checked)} />
            <span>Оплатить баллами: спишем {pts(q.maxPoints)} из {num(snap.value.available)}</span>
          </label>
        )}
        <dl class="order__sums">
          <div><dt>Товары</dt><dd>{rub(cartTotal.value)}</dd></div>
          {promoItemsDiscount.value > 0 && <div><dt>Промокод</dt><dd>−{rub(promoItemsDiscount.value)}</dd></div>}
          {friendRub > 0 && <div><dt>Скидка по коду друга</dt><dd>−{rub(friendRub)}</dd></div>}
          {!!q?.pointsUsed && <div><dt>Баллами</dt><dd>−{rub(q.pointsUsed)}</dd></div>}
        </dl>
        <p class="drawer__sum"><span>Итого</span><b>{rub(total)}</b></p>
        {earn > 0 && <p class="order__note">{loggedIn ? <>За этот заказ начислим {pts(earn)}.</> : <><a href={lkUrl('account')}>Войдите в кабинет</a> – за этот заказ начислим {num(earn)} {pointsWord(earn)}, и ещё {num(PROGRAM.signupBonus)} за регистрацию.</>}</p>}
      </section>
      <section class="order__form">
        <h2>Контакты</h2>
        <label class="field"><span>Имя *</span>
          <input type="text" autocomplete="name" maxLength={100} value={name} onInput={(e) => setName((e.target as HTMLInputElement).value)} aria-invalid={!!errors.name} />
          {errors.name && <em>{errors.name}</em>}</label>
        <label class="field"><span>Телефон *</span>
          <PhoneField value={tel} onChange={setTel} invalid={!!errors.tel} />
          {errors.tel && <em>{errors.tel}</em>}</label>
        <label class="field"><span>Почта</span>
          <input type="email" autocomplete="email" maxLength={254} value={email} onInput={(e) => setEmail((e.target as HTMLInputElement).value)} aria-invalid={!!errors.email} />
          {errors.email && <em>{errors.email}</em>}</label>
        <fieldset class="order__ways"><legend>Как получить</legend>
          {WAYS.map((w) => <label class="check"><input type="radio" name="way" checked={way === w} onChange={() => setWay(w)} /><span>{w}</span></label>)}
        </fieldset>
        <label class="field"><span>Машина и комментарий</span>
          <textarea rows={3} maxLength={250} placeholder="Марка, модель, год – проверим совместимость" value={car} onInput={(e) => setCar((e.target as HTMLTextAreaElement).value)} /></label>
        <label class="check"><input type="checkbox" checked={agree} onChange={(e) => setAgree((e.target as HTMLInputElement).checked)} />
          <span>Согласен на обработку персональных данных по <a href={policyHref}>политике конфиденциальности</a></span></label>
        {errors.agree && <em class="field__err">{errors.agree}</em>}
        {errors.send && <em class="field__err" role="alert">{errors.send}</em>}
        <button type="submit" class="btn btn--accent" disabled={busy}>{busy ? 'Отправляем…' : 'Отправить заказ'}</button>
        <p class="order__note">Мы свяжемся с вами, чтобы подтвердить заказ и способ оплаты.</p>
      </section>
    </form>
  );
}
