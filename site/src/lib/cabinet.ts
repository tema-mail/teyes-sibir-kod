// Где открыта админка: в кабинете (admin.teyes-sibir.ru или его запасной адрес) или в копии на GitHub Pages.
// Решения Артёма 14.12.2026: кабинет живёт в корне своего домена (не /admin/); один вход на весь кабинет – никаких
// вторых паролей на разделах; запасной адрес ведёт себя так же, как боевой.
import { u } from './site';

/** Сервер кабинета. В кабинете – тот же адрес, с которого открыта страница (вход браузера прикладывается сам, второй
 *  пароль не нужен, запасной адрес работает так же); в копии на GitHub Pages – боевой кабинет. */
export const API_BASE = typeof location !== 'undefined' && !location.hostname.endsWith('github.io') ? '' : 'https://admin.teyes-sibir.ru';
/** Страница открыта в кабинете: вход уже пройден на сервере, свой пароль раздел не спрашивает. */
export const IN_CABINET = typeof location !== 'undefined' && !location.hostname.endsWith('github.io');

/** Сборка для кабинета (boy.yml: PUBLIC_ADMIN_ROOT=1): разделы лежат в корне – /products/, а не /admin/products/. */
export const ADMIN_ROOT = Boolean(import.meta.env.PUBLIC_ADMIN_ROOT);
/** Ссылка на раздел админки: '/admin/products/' → '/products/' в кабинете, с базой копии – на GitHub Pages. */
export const adminHref = (path: string) => (ADMIN_ROOT ? path.replace(/^\/admin(?=\/|$)/, '') || '/' : u(path));
