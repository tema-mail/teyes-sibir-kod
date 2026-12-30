// Поиск в шапке: кнопка и окно. Понимает машину («камри 70», «крузак 200») и товары («регистратор»). Каталог грузится при открытии.
import { createPortal } from 'preact/compat';
import { useEffect, useRef, useState } from 'preact/hooks';
import { find } from '../lib/find';
import { carName } from '../lib/cars';
import { toLines } from '../lib/kits';
import { href, loadIndex, type Index } from '../lib/index-file';

const rub = (n: number) => new Intl.NumberFormat('ru-RU').format(Math.round(n)) + ' ₽';

export default function Search({ wide = false, resultsHref }: { wide?: boolean; resultsHref: string }) {
  const [open, setOpen] = useState(false);
  const [text, setText] = useState('');
  const [data, setData] = useState<Index | null>(null);
  const [failed, setFailed] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!open) return;
    const back = document.activeElement as HTMLElement | null;
    input.current?.focus();
    loadIndex().then(setData, () => setFailed(true));
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setOpen(false);
      if (e.key !== 'Tab' || !box.current) return;
      const f = box.current.querySelectorAll<HTMLElement>('a[href], button, input');
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    };
    document.addEventListener('keydown', onKey);
    document.documentElement.style.overflow = 'hidden';
    return () => { document.removeEventListener('keydown', onKey); document.documentElement.style.overflow = ''; back?.focus(); };
  }, [open]);

  const all = `${resultsHref}?q=${encodeURIComponent(text.trim())}`;
  const r = data && text.trim().length > 1 ? find(data.items, data.brands, text) : null;
  const goods = r?.goods.slice(0, 6) || [];
  return (
    <>
      <button type="button" class={wide ? 'srch srch--wide' : 'cartbtn srch'} aria-label="Поиск по магазину" onClick={() => setOpen(true)}>
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5" /><path d="m16 16 4.5 4.5" /></svg>
        {wide && <span>Поиск по авто</span>}
      </button>
      {open && createPortal(
        <div class="find" role="dialog" aria-modal="true" aria-label="Поиск по магазину" ref={box}>
          <button type="button" class="drawer__shade" aria-label="Закрыть поиск" onClick={() => setOpen(false)} />
          <div class="find__panel">
            <form class="find__form" role="search" action={resultsHref} onSubmit={(e) => { if (!text.trim()) e.preventDefault(); }}>
              <input ref={input} name="q" type="search" autocomplete="off" enterkeyhint="search" placeholder="Машина или товар: камри 70, регистратор" aria-label="Что ищем"
                value={text} onInput={(e) => setText((e.target as HTMLInputElement).value)} />
              <button type="button" class="drawer__close" aria-label="Закрыть" onClick={() => setOpen(false)}>×</button>
            </form>
            <div class="find__out" aria-live="polite">
              {failed && <p class="find__hint">Поиск не загрузился. Нажмите «Ввод» – откроем страницу подбора.</p>}
              {!failed && text.trim().length > 1 && !data && <p class="find__hint">Ищем…</p>}
              {!r && !failed && text.trim().length < 2 && <p class="find__hint">Пишите как говорите: «крузак 200», «солярис 2018», «прадо 150 правый руль».</p>}
              {r?.car && (
                <a class="find__car" href={all}>
                  <b>{carName(data!.brands, r.car.brand, r.car.model)}{r.car.year ? ` ${r.car.year}` : ''}</b>
                  <span>{r.kits.length ? 'Показать магнитолы для этой машины →' : 'Готового комплекта в магазине нет – подберём по фото панели →'}</span>
                </a>
              )}
              {r?.car && r.kits.length > 0 && (
                <ul class="find__list">{toLines(r.kits).map((l) => (
                  <li><a href={`${all}&line=${encodeURIComponent(l.key)}`}><span>{l.name}</span><b>{l.kits.length > 1 ? 'от ' : ''}{rub(l.from)}</b></a></li>
                ))}</ul>
              )}
              {goods.length > 0 && (
                <ul class="find__list">{goods.map((c) => (
                  <li><a href={href(c)}>{c.image && <img src={c.image} alt="" width="48" height="48" loading="lazy" />}<span>{c.title}</span><b>{c.from ? 'от ' : ''}{rub(c.price)}</b></a></li>
                ))}</ul>
              )}
              {r && !r.car && r.goods.length > goods.length && <a class="find__all" href={all}>Показать все: {r.goods.length}</a>}
              {r && !r.car && !goods.length && <p class="find__hint">Не нашли. Проверьте марку и модель или <a href={all}>оставьте заявку – подберём сами</a>.</p>}
            </div>
          </div>
        </div>, document.body)}
    </>
  );
}
