// Заявки и заказы уходят только на свой сервер – приёмник кабинета admin.teyes-sibir.ru (/api/leads): заявка сохраняется
// в базе кабинета и рассылается в Telegram-бот заявок @teyessibir_leads_bot. Tilda не участвует (14.12.2026, стандарт
// site-lead «Заявки и данные»; эталон – kitaccess src/lib/forms.ts). Успех – только когда сервер ответил «принято».
export { LEADS_API, postLead as sendLead } from './attribution';
export type { LeadItem } from './attribution';

/** Телефон: 10–11 цифр (с 8 или +7 в начале). */
export const phoneOk = (v: string) => /^(\+?7|8)?\d{10}$/.test(v.replace(/[\s()-]/g, ''));
