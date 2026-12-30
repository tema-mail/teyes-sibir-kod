// Откуда пришла заявка: источник (Яндекс / Google, реклама / поиск), страница заявки, страница входа и все метки.
// Запоминается при заходе на 30 дней и не теряется при переходах по сайту. Подключён в общем шаблоне на всех страницах.
const KEY = 'lead_attribution';
const TTL = 30 * 24 * 60 * 60 * 1000;
const CLICK_IDS = ['yclid', 'gclid', 'gbraid', 'wbraid'];

export type Attribution = { channel: string; landing: string; referrer: string; marks: Record<string, string>; at: number };

/** Все рекламные метки адреса: любые utm_* и идентификаторы кликов. */
export function marksOf(params: URLSearchParams): Record<string, string> {
  const marks: Record<string, string> = {};
  params.forEach((v, k) => {
    const key = k.toLowerCase();
    if (v && (key.startsWith('utm_') || CLICK_IDS.includes(key))) marks[key] = v.slice(0, 200);
  });
  return marks;
}

const hostOf = (url: string) => { try { return new URL(url).hostname.replace(/^www\./, '').toLowerCase(); } catch { return ''; } };

const YANDEX_HOST = /^(yandex\.(ru|by|kz|ua|uz|com|com\.tr|net)|ya\.ru)$/;
const GOOGLE_HOST = /^google\.(com?\.)?[a-z]{2,3}$/;
const SOCIAL_HOST = /(^|\.)(vk\.(com|ru)|ok\.ru|t\.me|telegram\.org|instagram\.com|dzen\.ru|youtube\.com)$/;
const PAID_MEDIUM = /^(cpc|ppc|cpm|cpa|cpv|paid|paid_?search|ads?|display|retargeting|remarketing|banner)$/;

/** Источник простыми словами – по меткам, а без меток по сайту, с которого пришли. */
/** Наши метки площадок (/go/<площадка>/ в scripts/boevaya.py, GO) – подписью, а не «Метка: vk». */
export const UTM_LABELS: Record<string, string> = {
  '2gis': '2ГИС', avito: 'Авито', vk: 'ВКонтакте', telegram: 'Telegram', instagram: 'Instagram', dzen: 'Дзен',
  drive2: 'Drive2', youtube: 'YouTube',
};

export function classify(marks: Record<string, string>, referrer: string, host: string): string {
  const s = (marks.utm_source || '').toLowerCase();
  const medium = (marks.utm_medium || '').toLowerCase();
  const organic = /^(organic|seo)$/.test(medium);
  const paid = !medium || PAID_MEDIUM.test(medium);
  if (/geoadv|yabs/.test(s) || /geoadv|yabs/.test((marks.utm_referer || '').toLowerCase())) return 'Яндекс Бизнес (реклама)';
  if (marks.yclid) return 'Яндекс реклама';
  if (marks.gclid || marks.gbraid || marks.wbraid) return 'Google реклама';
  const yandex = /^(yandex|ya|yadirect)([_.-].*)?$/.test(s) || s === 'direct';
  const google = /^(google|gads|adwords)([_.-].*)?$/.test(s) || s === 'googlemybusiness';
  if (yandex && /map/.test(s)) return 'Яндекс Карты';
  if (google && /map|mybusiness|gmb/.test(s)) return 'Google Карты';
  if (yandex && organic) return 'Яндекс поиск';
  if (google && organic) return 'Google поиск';
  if (yandex && paid) return 'Яндекс реклама';
  if (google && paid) return 'Google реклама';
  if (UTM_LABELS[s]) return UTM_LABELS[s];
  if (s) return `Метка: ${s}`;
  if (medium && PAID_MEDIUM.test(medium)) return 'Реклама: источник не указан';
  const other = Object.values(marks)[0];
  if (other) return `Метка: ${other}`;
  const ref = hostOf(referrer);
  if (!ref || ref === host.replace(/^www\./, '').toLowerCase()) return 'Прямой заход';
  const path = (() => { try { return new URL(referrer).pathname; } catch { return ''; } })();
  // Браузер часто обрезает адрес до домена: тогда переход с Яндекс Карт виден как «Яндекс поиск».
  if (YANDEX_HOST.test(ref)) return path.startsWith('/maps') ? 'Яндекс Карты' : 'Яндекс поиск';
  if (/^maps\.(google\.|app\.goo\.gl$)/.test(ref)) return 'Google Карты';
  if (GOOGLE_HOST.test(ref)) return path.startsWith('/maps') ? 'Google Карты' : 'Google поиск';
  if (SOCIAL_HOST.test(ref)) return `Соцсети: ${ref}`;
  return `Сайт: ${ref}`;
}

function current(): Attribution {
  const marks = marksOf(new URLSearchParams(location.search));
  return { channel: classify(marks, document.referrer, location.hostname), landing: location.pathname, referrer: document.referrer, marks, at: Date.now() };
}

function saved(): Attribution | null {
  try {
    const a = JSON.parse(localStorage.getItem(KEY) || 'null') as Attribution | null;
    return a && Date.now() - a.at < TTL ? a : null;
  } catch { return null; }
}

const isAd = (a: Attribution) => a.channel.includes('реклама') || a.channel.startsWith('Реклама');

/** Новая реклама заменяет всё; другая метка заменяет всё, кроме рекламы; заход с другого сайта заменяет только прямой. */
export function capture(): Attribution {
  const now = current();
  const old = saved();
  const hasMarks = Object.keys(now.marks).length > 0;
  const replace = !old || isAd(now) || (hasMarks && !isAd(old)) || (old.channel === 'Прямой заход' && now.channel !== 'Прямой заход');
  if (!replace) return old as Attribution;
  try { localStorage.setItem(KEY, JSON.stringify(now)); } catch { /* браузер не дал память: источник останется только для этой страницы */ }
  return now;
}

/** Поля для заявки: сюда же можно дописать поля формы. */
export function leadFields(): Record<string, string> {
  const a = capture();
  return { 'Источник': a.channel, 'Страница заявки': location.pathname, 'Страница входа': a.landing, ...a.marks };
}

/** Одной строкой – для приёмников, где под источник одно поле. */
export function sourceLine(): string {
  const a = capture();
  const marks = Object.entries(a.marks).map(([k, v]) => `${k}=${v}`).join(' ');
  return [a.channel, `вход: ${a.landing}`, marks].filter(Boolean).join(' · ');
}

// ---------- Свой приёмник заявок (стандарт site-lead «Заявки и данные», эталон kitaccess) ----------
// Все заявки сайта – формы на коде и родные формы страниц-копий Tilda – уходят только сюда: кабинет admin.teyes-sibir.ru
// сохраняет заявку в базе и шлёт в бот заявок @teyessibir_leads_bot. Tilda заявки не получает (14.12.2026).
// Живёт в этом модуле, а не в forms.ts: страницы-копии Tilda грузят только его (/assets/lead-attribution.js), один файл.
// PUBLIC_LEADS_URL – для стенда: сборка с ним не пишет в боевой приёмник и чат заявок. Без него – бой.
export const LEADS_API: string = (import.meta as { env?: Record<string, string> }).env?.PUBLIC_LEADS_URL || 'https://admin.teyes-sibir.ru/api/leads';
export type LeadItem = { id: string; title: string; path: string; variant: string; addons: string[]; qty: number; price: number };
export type Lead = { form: string; name: string; phone: string; consent: boolean; email?: string; comment?: string; items?: LeadItem[]; total?: number };

/** Заявка в приёмник. true – сервер сохранил. Согласие проверяет и сервер: без него заявку не примет. */
export function postLead(lead: Lead): Promise<boolean> {
  const { 'Источник': source, 'Страница заявки': _page, 'Страница входа': landing, ...marks } = leadFields();
  const utm = Object.entries(marks).map(([k, v]) => `${k}=${v}`).join(' ');
  // Источник – отдельным коротким значением (по нему фильтр кабинета), вход и метки – в комментарий заявки.
  const comment = [lead.comment, `Вход: ${landing}`, utm && `Метки: ${utm}`].filter(Boolean).join('\n').slice(0, 2000);
  try { // старые Safari и Chrome: нет AbortSignal.timeout – отправка без таймаута, а не исключение и зависшая кнопка
    const signal = typeof AbortSignal !== 'undefined' && 'timeout' in AbortSignal ? AbortSignal.timeout(15000) : undefined;
    return fetch(LEADS_API, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, credentials: 'omit', keepalive: true, signal,
      body: JSON.stringify({ ...lead, comment, page: location.pathname, source }),
    }).then((r) => r.ok, () => false);
  } catch { return Promise.resolve(false); }
}

// ---------- Родные формы страниц-копий Tilda ----------
// Проверку полей (обязательные, маска телефона, галочка) делает сам скрипт форм Tilda, затем зовёт tildaForm.send –
// её и подменяем: заявка уходит в свой приёмник, «Спасибо» и переход на страницу благодарности – штатные (successEnd).
type AnyEl = HTMLElement & { tildaSendingStatus?: string };
type TildaForm = { send: (...a: unknown[]) => unknown; successEnd: (f: Element, url: string, cb: string) => void };
type TCart = { products?: { uid?: string | number; name?: string; quantity?: number | string; deleted?: string; price?: number | string; options?: { option?: string; variant?: string }[] }[]; prodamount?: number | string; amount?: number | string };
const node = (x: unknown) => ((x as { jquery?: string })?.jquery ? (x as AnyEl[])[0] : x) as AnyEl | null;
// имя и телефон – в своих полях, а не в комментарии; у форм Tilda бывает и «name» строчными (заявка №9 14.12: «name: Андрей» в комментарии)
const SERVICE = /^(formservices\[\]|tildaspec-|form-spec-comments$|paymentsystem$|tildadelivery|Checkbox$|Name$|Имя$|Phone$|Телефон$|Email$)/i;
const CONSENT = 'Согласен на обработку персональных данных по <a href="/politica/" target="_blank" rel="noopener">политике конфиденциальности</a>';

/** У корзины Tilda галочки согласия нет – ставим пустую, без неё заявку не отправим (стандарт: пустая галочка). */
function ensureConsent(form: HTMLFormElement): HTMLInputElement {
  const have = form.querySelector<HTMLInputElement>('input[type="checkbox"][name="Checkbox"], input[data-lead-consent]');
  if (have) return have;
  const label = document.createElement('label');
  label.className = 't-text t-text_xs';
  label.style.cssText = 'display:flex;gap:8px;align-items:flex-start;margin:12px 0;cursor:pointer';
  label.innerHTML = `<input type="checkbox" data-lead-consent style="margin-top:3px"><span>${CONSENT}</span>`;
  (form.querySelector('.t-form__submit') || form.lastElementChild)?.before(label);
  return label.querySelector('input') as HTMLInputElement;
}

function say(form: HTMLFormElement, text: string) {
  let p = form.querySelector<HTMLElement>('[data-lead-error]');
  if (!p) {
    p = document.createElement('p');
    p.setAttribute('data-lead-error', ''); p.setAttribute('role', 'alert');
    p.className = 't-text t-text_xs'; p.style.cssText = 'color:#e5484d;margin:10px 0';
    (form.querySelector('.t-form__submit') || form.lastElementChild)?.after(p);
  }
  p.textContent = text;
}

async function sendTilda(formNode: unknown, btnNode: unknown) {
  const form = node(formNode) as unknown as HTMLFormElement | null, btn = node(btnNode);
  if (!form) return;
  const release = () => { if (btn) { btn.tildaSendingStatus = '0'; btn.classList.remove('t-btn_sending'); } };
  const consent = ensureConsent(form);
  if (!consent.checked) { release(); say(form, 'Нужно согласие на обработку персональных данных'); return; }
  const data = new FormData(form), get = (...k: string[]) => k.map((x) => String(data.get(x) || '').trim()).find(Boolean) || '';
  const extra: string[] = [];
  data.forEach((v, k) => { if (typeof v === 'string' && v.trim() && !SERVICE.test(k)) extra.push(`${k}: ${v.trim()}`); });
  const cart = form.closest('.t706') ? (window as unknown as { tcart?: TCart }).tcart : undefined;
  // Tilda не убирает товар из tcart.products, а ставит deleted="yes"; бывают и пустые {} – их не берём, как и сама Tilda
  const items = (cart?.products || []).filter((p) => p && p.name && p.deleted !== 'yes' && Number(p.quantity) > 0).slice(0, 50).map((p) => ({ id: String(p.uid || '').slice(0, 40), title: String(p.name || '').slice(0, 300), path: '',
    variant: (p.options || []).map((o) => [o.option, o.variant].filter(Boolean).join(': ')).join('; ').slice(0, 200), addons: [],
    qty: Math.min(99, Math.max(1, Number(p.quantity) || 1)), price: Math.round(Number(p.price) || 0) }));
  const total = Math.round(Number(cart?.prodamount || cart?.amount) || 0) || undefined;
  const title = get('tildaspec-formname') || 'Заявка с сайта'; // у формы без названия – понятное слово, а не её номер
  const ok = await postLead({ form: (cart ? 'Заказ (корзина Tilda)' : title).slice(0, 60), name: (get('Name', 'name', 'Имя', 'имя') || 'без имени').slice(0, 100),
    phone: get('Phone', 'phone', 'Телефон', 'телефон'), email: get('Email', 'email'), consent: true, comment: extra.join('\n'), items, total });
  release();
  if (!ok) {
    const tel = document.querySelector<HTMLAnchorElement>('a[href^="tel:"]')?.getAttribute('href')?.slice(4) || '';
    say(form, `Не получилось отправить заявку. ${tel ? 'Позвоните нам: ' + tel : 'Попробуйте ещё раз или позвоните нам.'}`);
    return;
  }
  form.querySelector('[data-lead-error]')?.remove();
  const tf = (window as unknown as { tildaForm?: TildaForm }).tildaForm;
  tf?.successEnd(form, form.getAttribute('data-success-url') || '', form.getAttribute('data-formsended-callback') || '');
}

/** Подменить отправку форм Tilda, когда её скрипт загрузится (он грузится лениво), и держать подмену 60 секунд. */
export function hookTildaForms() {
  let n = 0;
  const tick = () => {
    const tf = (window as unknown as { tildaForm?: TildaForm }).tildaForm;
    if (tf && typeof tf.send === 'function' && tf.send !== sendTilda) {
      tf.send = sendTilda;
      document.querySelectorAll<HTMLFormElement>('form.js-form-proccess').forEach(ensureConsent);
    }
    if (++n < 300) setTimeout(tick, 200);
  };
  tick();
}

// ---------- Чистый адрес после перехода с площадки ----------
// Артём 14.12: «чтобы UTM осталась, но выглядела так https://teyes-sibir.ru/». Метка /go/<площадка>/ видна в адресе только
// до того, как её записали capture() и Метрика; потом убираем её из адресной строки без перезагрузки. Не загрузилась
// Метрика – метка остаётся: убрать раньше значит потерять источник визита. Пока только Instagram – Артём смотрит;
// остальные площадки из GO (scripts/boevaya.py) – дописать в CLEAN_SOURCES.
export const CLEAN_SOURCES = ['instagram'];
const METRIKA_ID = '99532918';

/** Адрес без меток для наших ссылок /go/<площадка>/ (utm_campaign=profile); null – адрес не трогаем. */
export function cleanUrl(href: string): string | null {
  let u: URL;
  try { u = new URL(href); } catch { return null; }
  const p = u.searchParams;
  if (!CLEAN_SOURCES.includes((p.get('utm_source') || '').toLowerCase()) || p.get('utm_campaign') !== 'profile') return null;
  [...p.keys()].filter((k) => k.toLowerCase().startsWith('utm_')).forEach((k) => p.delete(k));
  const q = p.toString();
  return u.pathname + (q ? `?${q}` : '') + u.hash;
}

/** Убрать метку, когда Метрика засчитала визит: ждём window.yaCounter<ID> до 30 с. Событие yacounter<ID>inited
 *  не годится – Метрика шлёт его только с triggerEvent в init, а у нас его нет (проверено живьём 14.12). */
export function hideMarks() {
  const clean = cleanUrl(location.href);
  if (!clean) return;
  let n = 0;
  const tick = () => {
    if ((window as unknown as Record<string, unknown>)[`yaCounter${METRIKA_ID}`]) {
      setTimeout(() => history.replaceState(history.state, '', clean), 1500);
    } else if (++n < 100) setTimeout(tick, 300);
  };
  tick();
}

if (typeof window !== 'undefined') { capture(); hookTildaForms(); hideMarks(); }
