// Личный кабинет покупателя: оболочка – вход, регистрация, вкладки. Перенос с Doctor E (src/v1/islands/LkHome.tsx).
// Страницы /account/* рисуются только в браузере (client:only): данных кабинета в HTML нет.
import type { ComponentChildren } from 'preact';
import { useEffect, useRef, useState } from 'preact/hooks';
import { getShop, lkUrl, PROGRAM, pts, rub, setRemember, STAND, syncSnap } from '../../lib/lk/loyalty';
import { friendCode } from '../../lib/lk/friend';
import { u } from '../../lib/site';
import type { Account, ShopApi } from '../../vendor/shop-engine/shop-engine.js';

export type LkTab = 'home' | 'points' | 'friends' | 'orders' | 'profile';
const TABS: [LkTab, string, string][] = [
  ['home', 'account', 'Кабинет'],
  ['points', 'account/points', 'Баллы'],
  ['friends', 'account/friends', 'Друзья'],
  ['orders', 'account/orders', 'Заказы'],
  ['profile', 'account/profile', 'Профиль'],
];

/** Значок баллов – монета. Цвет – currentColor. */
export const IconCoin = ({ size = 18 }: { size?: number }) => (
  <svg class="coin" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <circle cx="12" cy="12" r="9.2" /><path d="M8 8.6h8M12 8.6v7.4" />
  </svg>
);
export const dateRu = (iso: string) => new Date(iso).toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' });

/** Плашка тестового стенда. */
const Stand = () => (STAND ? (
  <p class="lk-demo"><b>Тестовый стенд.</b> Кабинет, баллы и заказы – в базе магазина стенда. Письмо с кодом на почту не уходит – код смотрите в перехватчике писем.</p>
) : null);

/**
 * Вход (Артём 15.12.2026: «вход по логину и паролю, и сброс пароля»): по умолчанию почта и пароль. Регистрация –
 * почта, пароль, согласие → код из письма (подтверждает почту). «Забыли пароль?» – код + новый пароль (прежние входы
 * закрываются). Вход по коду без пароля – запасной путь. Код приходит письмом.
 */
type Mode = 'password' | 'register' | 'reset' | 'code';
const PASSWORD_MIN = 8;
const TITLES: Record<Mode, string> = { password: 'Вход в кабинет', register: 'Регистрация', reset: 'Новый пароль', code: 'Вход по коду' };

function Login({ shop }: { shop: ShopApi }) {
  const [mode, setMode] = useState<Mode>('password');
  /* имя при регистрации обязательно (Артём 16.12.2026: «над почтой Имя, все 3 обязательные»); сервер имя в регистрации
     не принимает – сохраняем профилем сразу после кода */
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  /* 152-ФЗ ст. 9: почту собираем только с согласием – галочка пустая, без неё код не запросить (регистрация, вход по коду) */
  const [agree, setAgree] = useState(false);
  const [keep, setKeep] = useState(true);
  useEffect(() => setRemember(keep), [keep]);
  const [sent, setSent] = useState<string | null>(null);
  const [error, setError] = useState('');
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  /* повтор кода – через 60 с; новый код гасит прежний; сервер даёт 3 кода за 15 минут на почту */
  const [wait, setWait] = useState(0);
  const first = useRef<HTMLInputElement>(null);
  useEffect(() => first.current?.focus(), [sent, mode]);
  useEffect(() => {
    if (wait <= 0) return;
    const t = setTimeout(() => setWait(wait - 1), 1000);
    return () => clearTimeout(t);
  }, [wait]);

  const go = (m: Mode) => {
    setMode(m);
    setSent(null);
    setError('');
    setNote('');
    setPassword('');
  };
  const guard = async (fn: () => Promise<void>) => {
    setBusy(true);
    setError('');
    try {
      await fn();
    } catch (err) {
      // новая почта в «забыли пароль» – сервер просит согласие: такой почты нет, значит это регистрация
      if (mode === 'reset' && (err as { code?: string }).code === 'consent_required') {
        go('register');
        setError('Такой почты у нас нет – зарегистрируйтесь: придумайте пароль и отметьте согласие');
        return;
      }
      setError(err instanceof Error ? err.message : 'Не получилось, попробуйте ещё раз');
    } finally {
      setBusy(false);
    }
  };
  const submit = (fn: (form: HTMLFormElement) => Promise<void>) => (e: Event) => {
    e.preventDefault();
    const form = e.currentTarget as HTMLFormElement;
    void guard(() => fn(form));
  };
  const field = (form: HTMLFormElement, name: string) => (form.elements.namedItem(name) as HTMLInputElement).value.trim();
  const sendCode = async (to: string, again: boolean) => {
    await shop.requestCode(to);
    setSent(to);
    setWait(60);
    setNote(again ? 'Отправили новый код. Действует только код из последнего письма.' : '');
  };
  const pwOk = (v: string) => {
    if (v.length < PASSWORD_MIN) throw new Error(`Пароль – не короче ${PASSWORD_MIN} знаков`);
  };
  const consentLine = (
    <label class="check"><input type="checkbox" checked={agree} onChange={(e) => setAgree((e.target as HTMLInputElement).checked)} />
      <span>Даю согласие на обработку персональных данных (<a href={u('/politica/')} target="_blank" rel="noopener">политика конфиденциальности</a>)</span></label>
  );
  const keepLine = (
    <label class="check"><input type="checkbox" checked={keep} onChange={(e) => setKeep((e.target as HTMLInputElement).checked)} /><span>Запомнить меня</span></label>
  );
  const nameInput = (
    <label class="field">Имя
      <input ref={first} type="text" autoComplete="given-name" required maxLength={200} value={name} onInput={(e) => setName((e.target as HTMLInputElement).value)} /></label>
  );
  const emailInput = (
    <label class="field">Почта
      <input ref={mode === 'register' ? undefined : first} type="email" autoComplete="email" required maxLength={254} value={email} onInput={(e) => setEmail((e.target as HTMLInputElement).value)} /></label>
  );
  const passwordInput = (label: string, autoComplete: 'current-password' | 'new-password', focus = false) => (
    <label class="field">{label}
      <input ref={focus ? first : undefined} type="password" autoComplete={autoComplete} required maxLength={128} value={password} onInput={(e) => setPassword((e.target as HTMLInputElement).value)} />
      {autoComplete === 'new-password' && <small class="lk-muted">Не короче {PASSWORD_MIN} знаков</small>}</label>
  );

  let body;
  if (mode === 'password') {
    body = (
      <>
        <form class="lk-form" onSubmit={submit(async () => shop.loginPassword(email, password))}>
          {emailInput}
          {passwordInput('Пароль', 'current-password')}
          {keepLine}
          <button type="submit" class="btn btn--accent" disabled={busy}>Войти</button>
        </form>
        <div class="lk-login__links">
          <button type="button" class="lk-link" onClick={() => go('reset')}>Забыли пароль?</button>
          <button type="button" class="lk-link" onClick={() => go('code')}>Войти по коду из письма</button>
        </div>
        <p class="lk-muted lk-login__or">Нет аккаунта?</p>
        <button type="button" class="btn btn--ghost" onClick={() => go('register')}>Зарегистрироваться</button>
      </>
    );
  } else if (sent === null) {
    body = (
      <form class="lk-form" onSubmit={submit(async () => {
        if (mode === 'register' && !name.trim()) throw new Error('Укажите имя');
        if (mode === 'register') pwOk(password);
        if (mode !== 'reset' && !agree) throw new Error('Нужно согласие на обработку персональных данных');
        await sendCode(email, false);
      })}>
        {mode === 'reset' && <p class="lk-muted">Пришлём код на почту – после него задайте новый пароль.</p>}
        {mode === 'register' && nameInput}
        {emailInput}
        {mode === 'register' && passwordInput('Придумайте пароль', 'new-password')}
        {mode !== 'reset' && consentLine}
        <button type="submit" class="btn btn--accent" disabled={busy}>Получить код</button>
      </form>
    );
  } else {
    body = (
      <form class="lk-form" onSubmit={submit(async (form) => {
        if (mode === 'reset') pwOk(password);
        // согласие – галочка шага «почта» (без неё код не запросить); сервер регистрирует только с ним
        const consent = agree ? ({ pdn: true } as const) : undefined;
        await shop.verify(sent, field(form, 'code'), consent, mode === 'code' ? undefined : password, friendCode.value || undefined);
        if (mode === 'register' && name.trim()) await shop.updateProfile({ name: name.trim() });
      })}>
        <label class="field">Код из письма для {sent}
          <input ref={first} name="code" inputMode="numeric" autoComplete="one-time-code" required maxLength={8} /></label>
        {mode === 'reset' && passwordInput('Новый пароль', 'new-password')}
        {keepLine}
        {note && <p class="lk-muted" role="status">{note}</p>}
        <button type="submit" class="btn btn--accent" disabled={busy}>{mode === 'register' ? 'Зарегистрироваться' : mode === 'reset' ? 'Сохранить пароль и войти' : 'Войти'}</button>
        <button type="button" class={error ? 'btn' : 'lk-link'} disabled={busy || wait > 0} onClick={() => void guard(() => sendCode(sent, true))}>
          {wait > 0 ? `Отправить код ещё раз – через ${wait} с` : 'Отправить код ещё раз'}
        </button>
        <p class="lk-muted">Письма нет? Посмотрите в папках «Рассылки» и «Спам». Код действует 10 минут.</p>
        <button type="button" class="lk-link" onClick={() => { setSent(null); setNote(''); setError(''); }}>Другая почта</button>
      </form>
    );
  }

  return (
    <div class="lk-login">
      <span class="lk-login__icon"><IconCoin size={40} /></span>
      <h2 class="lk-h2">{TITLES[mode]}</h2>
      {mode !== 'reset' && (
        <p class="lk-muted">
          Копите баллы с каждой покупки: 1 балл = 1 ₽ на следующий заказ. За регистрацию – {pts(PROGRAM.signupBonus)}.
        </p>
      )}
      {error && <p class="field__err" role="alert">{error}</p>}
      {body}
      {mode !== 'password' && <button type="button" class="lk-link" onClick={() => go('password')}>← Вход по паролю</button>}
    </div>
  );
}

/** Справа от входа: что даёт кабинет. Цифры – из правил программы (loyalty.json). */
function Perks() {
  const l = PROGRAM.levels;
  return (
    <aside class="lk-side">
      <h2>Что даёт кабинет</h2>
      <ul>
        <li><b>{pts(PROGRAM.signupBonus)} за регистрацию</b>1 балл = 1 ₽. Баллами можно оплатить до {PROGRAM.maxRedeemPercent}% заказа.</li>
        <li><b>От {l[0]?.percent}% до {l[l.length - 1]?.percent}% баллами</b>С каждой покупки: чем больше покупаете, тем выше процент.</li>
        <li><b>Скидка другу, баллы вам</b>{PROGRAM.friend ? `Друг получает ${rub(PROGRAM.friend.discountRub)} на первый заказ, вы – ${PROGRAM.friend.inviterPercent}% от него баллами.` : "Приглашайте друзей по своему коду."}</li>
        <li><b>Все заказы рядом</b>Состав, сумма и статус каждого заказа.</li>
      </ul>
    </aside>
  );
}

/** Оболочка страниц кабинета: движок, вход, вкладки, плашка «демо». */
export function LkShell({ active, children }: { active: LkTab; children: (a: Account, shop: ShopApi) => ComponentChildren }) {
  const [shop, setShop] = useState<ShopApi | null>(null);
  const [account, setAccount] = useState<Account | null | undefined>(undefined);
  const [error, setError] = useState('');
  const off = useRef<(() => void) | null>(null);

  const open = () => {
    setError('');
    off.current?.();
    getShop()
      .then(async (s) => {
        setShop(s);
        const load = () => s.account().then(setAccount).catch((e: unknown) => setError(e instanceof Error ? e.message : 'Кабинет не ответил'));
        await load();
        off.current = s.subscribe(() => void load());
      })
      .catch((e: unknown) => {
        setError(e instanceof Error ? e.message : 'Кабинет не открылся');
      });
  };
  /* сервер: баллы за регистрацию начисляет очередь через пару секунд после входа – пока счёт пуст, дочитываем его,
     иначе новый покупатель видит «0 баллов» вместо обещанных */
  useEffect(() => {
    if (!shop || !account || PROGRAM.signupBonus <= 0 || account.history.length || account.orders.length) return;
    let n = 0;
    const t = setInterval(() => {
      if (++n > 6) return clearInterval(t);
      shop.account().then((a) => {
        if (a && (a.history.length || a.orders.length)) {
          clearInterval(t);
          setAccount(a);
          void syncSnap(shop);
        }
      }).catch(() => undefined);
    }, 2000);
    return () => clearInterval(t);
  }, [shop, account]);
  useEffect(() => {
    open();
    return () => off.current?.();
  }, []);

  if (error) {
    return (
      <div class="lk-login">
        <p class="field__err" role="alert">{error}</p>
        <button type="button" class="btn btn--ghost" onClick={open}>Повторить</button>
      </div>
    );
  }
  if (!shop || account === undefined) return <p class="lk-muted">Открываем кабинет…</p>;
  if (account === null) return (<div class="lk"><div class="lk-in"><Login shop={shop} /><Perks /></div><Stand /></div>);
  return (
    <div class="lk">
      <nav class="lk-nav" aria-label="Разделы кабинета">
        {TABS.map(([id, path, label]) => (
          <a href={lkUrl(path)} class={`chip${id === active ? ' is-on' : ''}`} aria-current={id === active ? 'page' : undefined}
            ref={(el) => { if (el && id === active && el.parentElement) el.parentElement.scrollLeft = el.offsetLeft - 16; }}>{label}</a>
        ))}
        <button type="button" class="lk-nav__out" onClick={() => void shop.logout()}>Выйти</button>
      </nav>
      {children(account, shop)}
      <Stand />
    </div>
  );
}
