// Оформление заказа: состав корзины (вариант, опции, количество), контакты, машина, согласие → в приёмник Tilda
// формой «Cart» (как живая корзина teyes-sibir.ru). Онлайн-оплату и «Долями» проводит только Tilda – здесь их нет.
import { useEffect, useState } from 'preact/hooks';
import { cart, cartTotal, clearCart, setQty, removeFromCart } from '../lib/store';
import { sendLead } from '../lib/forms';
import { phoneFull } from '../lib/phone';
import PhoneField from './PhoneField';

const MEMO = 'tx-lead-contact'; // имя и телефон с прошлой заявки – как в окне записи (Lead.tsx)

const rub = (n: number) => new Intl.NumberFormat('ru-RU').format(Math.round(n)) + ' ₽';
const BASE = import.meta.env.BASE_URL.replace(/\/$/, ''); // в корзине адрес товара – как на сайте, без подпапки копии

export default function Order({ storeHref, policyHref, phone }: { storeHref: string; policyHref: string; phone: string }) {
  const [ready, setReady] = useState(false);
  const [name, setName] = useState('');
  const [tel, setTel] = useState(''); // 10 цифр после +7
  const [email, setEmail] = useState('');
  const [car, setCar] = useState('');
  const [agree, setAgree] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState('');
  useEffect(() => {
    setReady(true);
    try { const m = JSON.parse(localStorage.getItem(MEMO) || '{}'); setName((v) => v || m.name || ''); setTel((v) => v || m.tel || ''); } catch { /* приватный режим */ }
  }, []);

  if (!ready) return null;
  if (done) return (
    <div class="order__done" role="status">
      <h2>Заказ № {done} отправлен</h2>
      <p>Мы свяжемся с вами, чтобы подтвердить заказ. Если удобнее – позвоните: <a href={`tel:${phone.replace(/[^\d+]/g, '')}`}>{phone}</a>.</p>
      <a class="btn btn--ghost" href={storeHref}>Вернуться в магазин</a>
    </div>
  );
  const items = cart.value;
  if (!items.length) return (
    <div class="order__done"><p>Корзина пуста.</p><a class="btn btn--accent" href={storeHref}>Перейти в магазин</a></div>
  );

  const submit = async (e: Event) => {
    e.preventDefault();
    const er: Record<string, string> = {};
    if (!name.trim()) er.name = 'Напишите, как к вам обращаться';
    if (!phoneFull(tel)) er.tel = 'Нужен номер телефона: 10 цифр после +7';
    if (!agree) er.agree = 'Нужно согласие на обработку данных';
    setErrors(er);
    if (Object.keys(er).length) return;
    setBusy(true);
    const d = new Date(), pad = (n: number) => String(n).padStart(2, '0');
    const num = `${pad(d.getDate())}${pad(d.getMonth() + 1)}-${Math.floor(1000 + Math.random() * 9000)}`;
    // Заказ – в свой приёмник (база кабинета + бот заявок); номер заказа – в комментарий, его видит менеджер в боте
    const ok = await sendLead({ form: 'Заказ', name: name.trim(), phone: phoneFull(tel), consent: agree, email: email.trim(),
      comment: [`Заказ № ${num}`, car.trim()].filter(Boolean).join('\n'),
      total: cartTotal.value, items: items.map((i) => ({ id: i.id, title: i.title, path: i.path, variant: i.variant, addons: i.addons, qty: i.qty, price: i.price })) });
    setBusy(false);
    if (!ok) { setErrors({ send: `Не получилось отправить заказ. Позвоните нам: ${phone}` }); return; }
    try { localStorage.setItem(MEMO, JSON.stringify({ name: name.trim(), tel })); } catch { /* приватный режим */ }
    clearCart();
    setDone(num);
  };

  return (
    <form class="order" onSubmit={submit} noValidate>
      <section class="order__items">
        <h2>Ваш заказ</h2>
        <ul class="drawer__list">
          {items.map((i) => (
            <li class="line">
              {i.image && <img src={i.image} alt="" width="72" height="72" loading="lazy" />}
              <div class="line__body">
                <p class="line__title"><a href={BASE + i.path + '/'}>{i.title}</a></p>
                {i.variant && <p class="line__meta">{i.variant}</p>}
                {i.addons.length > 0 && <p class="line__meta">+ {i.addons.join(', ')}</p>}
                <div class="line__row">
                  <div class="buy__qty" role="group" aria-label="Количество">
                    <button type="button" aria-label="Меньше" onClick={() => setQty(i.key, i.qty - 1)}>−</button>
                    <span>{i.qty}</span>
                    <button type="button" aria-label="Больше" onClick={() => setQty(i.key, i.qty + 1)}>+</button>
                  </div>
                  <b>{rub(i.price * i.qty)}</b>
                </div>
              </div>
              <button type="button" class="line__del" aria-label={`Убрать ${i.title}`} onClick={() => removeFromCart(i.key)}>×</button>
            </li>
          ))}
        </ul>
        <p class="drawer__sum"><span>Итого</span><b>{rub(cartTotal.value)}</b></p>
      </section>
      <section class="order__form">
        <h2>Контакты</h2>
        <label class="field"><span>Имя *</span>
          <input type="text" autocomplete="name" value={name} onInput={(e) => setName((e.target as HTMLInputElement).value)} aria-invalid={!!errors.name} />
          {errors.name && <em>{errors.name}</em>}
        </label>
        <label class="field"><span>Телефон *</span>
          <PhoneField value={tel} onChange={setTel} invalid={!!errors.tel} />
          {errors.tel && <em>{errors.tel}</em>}
        </label>
        <label class="field"><span>Email</span>
          <input type="email" autocomplete="email" value={email} onInput={(e) => setEmail((e.target as HTMLInputElement).value)} />
        </label>
        <label class="field"><span>Машина и комментарий</span>
          <textarea rows={3} placeholder="Марка, модель, год – проверим совместимость" value={car} onInput={(e) => setCar((e.target as HTMLTextAreaElement).value)} />
        </label>
        <label class="check">
          <input type="checkbox" checked={agree} onChange={(e) => setAgree((e.target as HTMLInputElement).checked)} />
          <span>Согласен на обработку персональных данных по <a href={policyHref}>политике конфиденциальности</a></span>
        </label>
        {errors.agree && <em class="field__err">{errors.agree}</em>}
        {errors.send && <em class="field__err" role="alert">{errors.send}</em>}
        <button type="submit" class="btn btn--accent" disabled={busy}>{busy ? 'Отправляем…' : 'Отправить заказ'}</button>
        <p class="order__note">Мы свяжемся с вами, чтобы подтвердить заказ и способ оплаты.</p>
      </section>
    </form>
  );
}
