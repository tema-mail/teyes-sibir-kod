// Кабинет: профиль и пароль. Почта – логин, её не меняют.
import { useState } from 'preact/hooks';
import { phoneDigits, phoneFull } from '../../lib/phone';
import PhoneField from '../PhoneField';
import type { Account, ShopApi } from '../../vendor/shop-engine/shop-engine.js';
import { LkShell } from './LkShell';

function ProfileForm({ a, shop }: { a: Account; shop: ShopApi }) {
  const [name, setName] = useState(a.profile.name);
  const [phone, setPhone] = useState(phoneDigits(a.profile.phone));
  const [birthday, setBirthday] = useState(a.profile.birthday);
  const [news, setNews] = useState(a.profile.newsConsent);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  const save = async (e: Event) => {
    e.preventDefault();
    if (phone && !phoneFull(phone)) return setMsg({ ok: false, text: 'Телефон – 10 цифр после +7' });
    setBusy(true);
    setMsg(null);
    try {
      await shop.updateProfile({ name, phone: phoneFull(phone), birthday, newsConsent: news });
      setMsg({ ok: true, text: 'Сохранено' });
    } catch (err) {
      setMsg({ ok: false, text: err instanceof Error ? err.message : 'Не получилось сохранить' });
    } finally {
      setBusy(false);
    }
  };

  return (
    <form class="lk-card lk-profile" onSubmit={save}>
      <label class="field">Почта – для входа
        <input value={a.profile.email} disabled /></label>
      <label class="field">Имя
        <input autoComplete="name" maxLength={100} value={name} onInput={(e) => setName((e.target as HTMLInputElement).value)} /></label>
      <label class="field">Телефон
        <PhoneField value={phone} onChange={setPhone} /></label>
      <label class="field">Дата рождения
        <input type="date" autoComplete="bday" value={birthday} onInput={(e) => setBirthday((e.target as HTMLInputElement).value)} /></label>
      <label class="check"><input type="checkbox" checked={news} onChange={(e) => setNews((e.target as HTMLInputElement).checked)} />
        <span>Согласен получать новости и акции на почту</span></label>
      {msg && <p class={msg.ok ? 'lk-ok' : 'field__err'} role={msg.ok ? 'status' : 'alert'}>{msg.text}</p>}
      <button type="submit" class="btn btn--accent" disabled={busy}>Сохранить</button>
    </form>
  );
}

/** Пароль (Артём 15.12.2026): задать или сменить – код на свою почту + новый пароль; другие входы закрываются. */
function PasswordCard({ a, shop }: { a: Account; shop: ShopApi }) {
  const [step, setStep] = useState<'idle' | 'code'>('idle');
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const run = async (fn: () => Promise<void>) => {
    setBusy(true);
    setMsg(null);
    try {
      await fn();
    } catch (err) {
      setMsg({ ok: false, text: err instanceof Error ? err.message : 'Не получилось, попробуйте ещё раз' });
    } finally {
      setBusy(false);
    }
  };
  const send = () => run(async () => {
    await shop.requestCode(a.profile.email);
    setStep('code');
  });
  const save = (e: Event) => {
    e.preventDefault();
    const f = e.currentTarget as HTMLFormElement;
    const code = (f.elements.namedItem('code') as HTMLInputElement).value.trim();
    const pw = (f.elements.namedItem('password') as HTMLInputElement).value;
    void run(async () => {
      if (pw.length < 8) throw new Error('Пароль – не короче 8 знаков');
      await shop.verify(a.profile.email, code, undefined, pw);
      setStep('idle');
      setMsg({ ok: true, text: 'Пароль сохранён. На других устройствах нужно войти заново.' });
    });
  };
  return (
    <div class="lk-card lk-profile">
      <h3 class="lk-h3">Пароль</h3>
      {step === 'idle' ? (
        <>
          <p class="lk-muted">{a.profile.hasPassword ? 'Пароль задан – входите по почте и паролю.' : 'Пароля пока нет – сейчас вход только по коду из письма.'}</p>
          {msg && <p class={msg.ok ? 'lk-ok' : 'field__err'} role={msg.ok ? 'status' : 'alert'}>{msg.text}</p>}
          <button type="button" class="btn btn--ghost" disabled={busy} onClick={() => void send()}>{a.profile.hasPassword ? 'Сменить пароль' : 'Задать пароль'}</button>
        </>
      ) : (
        <form class="lk-form" onSubmit={save}>
          <label class="field">Код из письма для {a.profile.email}
            <input name="code" inputMode="numeric" autoComplete="one-time-code" required maxLength={8} /></label>
          <label class="field">Новый пароль
            <input name="password" type="password" autoComplete="new-password" required maxLength={128} />
            <small class="lk-muted">Не короче 8 знаков</small></label>
          {msg && <p class={msg.ok ? 'lk-ok' : 'field__err'} role={msg.ok ? 'status' : 'alert'}>{msg.text}</p>}
          <button type="submit" class="btn btn--accent" disabled={busy}>Сохранить пароль</button>
          <button type="button" class="lk-link" disabled={busy} onClick={() => void send()}>Отправить код ещё раз</button>
          <button type="button" class="lk-link" onClick={() => { setStep('idle'); setMsg(null); }}>Отмена</button>
        </form>
      )}
    </div>
  );
}

export default function LkProfile() {
  return (
    <LkShell active="profile">
      {(a, shop) => (
        <>
          <ProfileForm a={a} shop={shop} />
          <PasswordCard a={a} shop={shop} />
        </>
      )}
    </LkShell>
  );
}
