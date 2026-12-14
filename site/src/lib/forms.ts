// Отправка форм в приёмник Tilda – те же получатели (formservices), что у корзины и попапа записи живого
// teyes-sibir.ru (сняты с форм сайта 14.10.2026), поэтому заказы и заявки приходят туда же, куда сейчас.
// Как в milovini-samara: приёмник не отдаёт CORS-заголовки, запрос no-cors – ответ не читается,
// успехом считается то, что запрос ушёл без сетевой ошибки. Живой заявкой не проверено (нужно «да» владельца).
import { leadFields } from './attribution';

// forms.tildaapi.com – как у родных форм Tilda на живом сайте. forms.tildacdn.com перестал отвечать (14.12.2026: 15 с тишины,
// заказы висели на «Отправляем…» и не доходили) – не возвращать.
export const FORM_ACTION = 'https://forms.tildaapi.com/procces/';
const SEND_TIMEOUT_MS = 12000; // зависший приёмник не держит покупателя: ошибка с телефоном + копия в кабинет
export const FORM_SERVICES = ['bc183f93007c8e91fb51bb54640dd4ac', '831db808dab445004d50692285e8f8b0'];
export const TILDA = { projectId: '10257003', pageId: '65129687', formsKey: '6587a4c1f594936a29b6b24310257003' };

export async function sendForm(formName: string, fields: Record<string, string>): Promise<boolean> {
  const body = new URLSearchParams();
  FORM_SERVICES.forEach((s) => body.append('formservices[]', s));
  body.append('tildaspec-formname', formName);
  body.append('tildaspec-projectid', TILDA.projectId);
  body.append('tildaspec-pageid', TILDA.pageId);
  body.append('tildaspec-formskey', TILDA.formsKey);
  body.append('tildaspec-referer', location.href);
  for (const [k, v] of Object.entries({ ...fields, ...leadFields() })) if (v) body.append(k, v);
  try {
    await fetch(FORM_ACTION, { method: 'POST', mode: 'no-cors', body, signal: AbortSignal.timeout(SEND_TIMEOUT_MS) });
    return true;
  } catch {
    return false;
  }
}

/** Копия заявки – в приёмник кабинета (SEO-админка, сервер с паролем): у сайта нет своего хранилища заявок,
 *  а Tilda шлёт их только в Telegram и на почту. Отсюда их видит вкладка «Заявки» кабинета /admin/leads/.
 *  Не мешает основной отправке: ошибка приёмника не считается ошибкой заказа. */
export const LEADS_API = 'https://admin.teyes-sibir.ru/api/leads';
export type LeadItem = { id: string; title: string; path: string; variant: string; addons: string[]; qty: number; price: number };
export function sendLead(lead: { form: string; name: string; phone: string; email?: string; comment?: string; items?: LeadItem[]; total?: number }) {
  const { 'Источник': source, 'Страница заявки': _page, 'Страница входа': landing, ...marks } = leadFields();
  const utm = Object.entries(marks).map(([k, v]) => `${k}=${v}`).join(' ');
  // Источник – отдельным коротким значением (по нему фильтр кабинета), вход и метки – в комментарий заявки.
  const comment = [lead.comment, `Вход: ${landing}`, utm && `Метки: ${utm}`].filter(Boolean).join('\n').slice(0, 2000);
  return fetch(LEADS_API, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, credentials: 'omit', keepalive: true,
    body: JSON.stringify({ ...lead, comment, page: location.pathname, source }),
  }).then((r) => r.ok, () => false);
}

/** Телефон: 10–11 цифр (с 8 или +7 в начале). */
export const phoneOk = (v: string) => /^(\+?7|8)?\d{10}$/.test(v.replace(/[\s()-]/g, ''));
