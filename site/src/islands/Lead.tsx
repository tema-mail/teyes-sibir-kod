// «Записаться на установку» на страницах на коде: окно с именем, телефоном и машиной → свой приёмник заявок.
// Открывается по ссылкам [data-lead] (в data-lead – товар или работа) и по кнопке «Записаться» мега-меню ([data-book]).
// Окно – под страницу (Артём 15.12: «уникализировать под каждую страницу… лишней инфы не запрашивай, а подтягивай»):
//   data-lead-title – заголовок, data-lead-button – кнопка, data-lead-form – название заявки в кабинете;
//   data-lead-car – машина известна по странице: поле «Машина» не показываем, она уходит в заявку сама;
//   data-lead-item – JSON позиции (вариант, опции, цена), как в корзине;
//   data-lead-car-hint – машина, которую посетитель скорее всего имеет в виду (страница работы): подставляется в поле, можно поправить.
// Кнопка без своего data-lead (шапка, меню) берёт то, что знает страница: первую кнопку записи с товаром или работой.
// Имя и телефон после отправки помнятся на этом устройстве и подставляются в следующий раз.
import { useEffect, useRef, useState } from 'preact/hooks';
import { sendLead } from '../lib/forms';
import { phoneFull } from '../lib/phone';
import PhoneField from './PhoneField';
import type { LeadItem } from '../lib/forms';

type Ctx = { about: string; title: string; button: string; form: string; car: string; hint: string; item: LeadItem | null };
const MEMO = 'tx-lead-contact'; // имя и телефон посетителя – только в его браузере

/** Что окно знает о странице: из нажатой кнопки, а у кнопки без товара (шапка, меню) – из кнопки записи на странице. */
function context(t: HTMLElement): Ctx {
  const src = t.getAttribute('data-lead') ? t : document.querySelector<HTMLElement>('[data-lead]:not([data-lead=""])') || t;
  const a = (el: HTMLElement, k: string) => el.getAttribute(k) || '';
  let item: LeadItem | null = null;
  try { item = a(src, 'data-lead-item') ? JSON.parse(a(src, 'data-lead-item')) : null; } catch { item = null; }
  return { about: a(src, 'data-lead'), car: a(src, 'data-lead-car'), hint: a(src, 'data-lead-car-hint'), item, title: a(t, 'data-lead-title') || a(src, 'data-lead-title'),
    button: a(t, 'data-lead-button'), form: a(t, 'data-lead-form') || a(src, 'data-lead-form') };
}

export default function Lead({ policyHref, phone }: { policyHref: string; phone: string }) {
  const [open, setOpen] = useState(false);
  const [ctx, setCtx] = useState<Ctx>({ about: '', title: '', button: '', form: '', car: '', hint: '', item: null });
  const [name, setName] = useState('');
  const [tel, setTel] = useState(''); // 10 цифр после +7
  const [car, setCar] = useState('');
  const [agree, setAgree] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState(false);
  const opener = useRef<HTMLElement | null>(null);
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      const t = (e.target as HTMLElement).closest<HTMLElement>('[data-lead], [data-book]');
      if (!t || e.defaultPrevented) return;
      e.preventDefault();
      opener.current = t;
      const c = context(t);
      setCtx(c);
      if (c.hint) setCar((v) => v || c.hint);
      try { // подставить имя и телефон с прошлой заявки, если поля ещё пустые
        const m = JSON.parse(localStorage.getItem(MEMO) || '{}');
        setName((v) => v || m.name || ''); setTel((v) => v || m.tel || '');
      } catch { /* приватный режим – просто пустые поля */ }
      setDone(false); setError(''); setOpen(true);
    };
    document.addEventListener('click', onClick);
    return () => document.removeEventListener('click', onClick);
  }, []);
  useEffect(() => {
    if (!open) return;
    box.current?.querySelector<HTMLInputElement>('input')?.focus();
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') close(); };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [open]);
  const close = () => {
    setOpen(false);
    const o = opener.current; // кнопка мега-меню к этому времени скрыта вместе с меню – туда фокус не вернуть
    if (o && o.isConnected && o.getClientRects().length) o.focus();
  };

  const submit = async (e: Event) => {
    e.preventDefault();
    if (!name.trim() || !phoneFull(tel)) { setError('Нужны имя и номер телефона: 10 цифр после +7'); return; }
    if (!agree) { setError('Нужно согласие на обработку данных'); return; }
    setBusy(true);
    // Заявка – в свой приёмник (база кабинета + бот заявок)
    const path = location.pathname.replace(/^\/teyes-sibir-kod/, '').replace(/\/$/, '');
    // приёмник берёт не больше 99 штук
    const item = ctx.item ? { ...ctx.item, qty: Math.min(Math.max(ctx.item.qty, 1), 99) }
      : ctx.about ? { id: '', title: ctx.about, path, variant: '', addons: [], qty: 1, price: 0 } : null;
    // машину со страницы работы подставили за посетителя: не поменял – менеджер видит, что это машина из примера
    const mine = car.trim() && ctx.hint && car.trim() === ctx.hint ? `${car.trim()} (подставлена со страницы работы, клиент не менял)` : car.trim();
    const comment = [ctx.car && `Машина: ${ctx.car}`, mine].filter(Boolean).join('\n');
    const ok = await sendLead({ form: ctx.form || 'Запись на установку', name: name.trim(), phone: phoneFull(tel), consent: agree, comment,
      items: item ? [item] : [], total: item?.price ? item.price * item.qty : undefined });
    setBusy(false);
    if (!ok) { setError(`Не получилось отправить. Позвоните нам: ${phone}`); return; }
    try { localStorage.setItem(MEMO, JSON.stringify({ name: name.trim(), tel })); } catch { /* приватный режим */ }
    setDone(true);
  };

  if (!open) return null;
  const rub = (n: number) => new Intl.NumberFormat('ru-RU').format(n) + ' ₽';
  // строка под заголовком: что подтянули со страницы – машина, вариант, опции, цена
  const about = [ctx.about, ctx.car && !ctx.about.includes(ctx.car) ? ctx.car : '', ctx.item?.variant, ...(ctx.item?.addons || []).map((x) => `+ ${x}`),
    ctx.item?.price ? rub(ctx.item.price) : ''].filter(Boolean).join(' · ');
  return (
    <div class="lead" role="dialog" aria-modal="true" aria-label={ctx.title || 'Запись на установку'}>
      <button type="button" class="drawer__shade" aria-label="Закрыть" onClick={close} />
      <div class="lead__box" ref={box}>
        <button type="button" class="drawer__close lead__x" aria-label="Закрыть" onClick={close}>×</button>
        {done ? (
          <div class="lead__done" role="status">
            <h2>Заявка отправлена</h2>
            <p>Мы свяжемся с вами, чтобы подобрать время установки.</p>
            <button type="button" class="btn btn--ghost" onClick={close}>Закрыть</button>
          </div>
        ) : (
          <form class="lead__form" onSubmit={submit} noValidate>
            <h2>{ctx.title || 'Запись на установку'}</h2>
            {about && <p class="lead__about">{about}</p>}
            <label class="field"><span>Имя *</span><input type="text" autocomplete="name" value={name} onInput={(e) => setName((e.target as HTMLInputElement).value)} /></label>
            <label class="field"><span>Телефон *</span><PhoneField value={tel} onChange={setTel} /></label>
            {ctx.car ? null : <label class="field"><span>Ваша машина</span><input type="text" placeholder="Марка, модель, год" value={car} onInput={(e) => setCar((e.target as HTMLInputElement).value)} /></label>}
            <label class="check"><input type="checkbox" checked={agree} onChange={(e) => setAgree((e.target as HTMLInputElement).checked)} />
              <span>Согласен на обработку персональных данных по <a href={policyHref}>политике конфиденциальности</a></span></label>
            {error && <em class="field__err" role="alert">{error}</em>}
            <button type="submit" class="btn btn--accent" disabled={busy}>{busy ? 'Отправляем…' : ctx.button || 'Записаться'}</button>
          </form>
        )}
      </div>
    </div>
  );
}
