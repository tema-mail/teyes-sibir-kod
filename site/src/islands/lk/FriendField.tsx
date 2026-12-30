import { useEffect, useState } from 'preact/hooks';
import { askFriend, checkFriend, friendCode, friendNote, friendOn, setFriend } from '../../lib/lk/friend';

/* Поле «Код друга» – рядом с промокодом; вид тот же. */
export default function FriendField({ later }: { later?: boolean }) {
  const [text, setText] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(askFriend, []);
  if (!friendOn.value) return null;
  if (friendCode.value)
    return (
      <div class="pcode" aria-live="polite">
        <p class="pcode__on"><span>Код друга <b>{friendCode.value}</b></span><button type="button" class="pcode__drop" onClick={() => setFriend('')}>Убрать</button></p>
        {friendNote.value && <p class="pcode__hint">{friendNote.value}{later && ' – вычтем при оформлении'}</p>}
      </div>
    );
  const submit = async (e: Event) => {
    e.preventDefault();
    e.stopPropagation();
    if (!text.trim()) return setError('Введите код');
    setBusy(true);
    const err = await checkFriend(text);
    setBusy(false);
    setError(err);
    if (!err) (setFriend(text), setText(''));
  };
  return (
    <div class="pcode">
      <div class="pcode__row">
        <label class="field">Код друга<input value={text} onInput={(e) => setText((e.target as HTMLInputElement).value)} onKeyDown={(e) => e.key === 'Enter' && submit(e)} autocomplete="off" spellcheck={false} maxLength={32} /></label>
        <button type="button" class="btn btn--ghost" disabled={busy} onClick={submit}>{busy ? 'Проверяем…' : 'Применить'}</button>
      </div>
      {error && <p class="field__err" role="alert">{error}</p>}
    </div>
  );
}
