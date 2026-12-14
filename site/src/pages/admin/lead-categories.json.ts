// Категории товаров для раздела «Заявки» кабинета admin.teyes-sibir.ru (сервер кабинета, seo_admin/ev/leads_routes.py):
// раздел каталога → название, товар без раздела Tilda → раздел. Раньше эти же данные получал остров Leads.tsx.
// Только названия разделов публичного каталога – заявок и персональных данных здесь нет.
import { ALL_PRODUCTS, SECTIONS, sectionName } from '../../lib/catalog';

export function GET() {
  const sections = Object.fromEntries(SECTIONS.map((s) => [s.slug, sectionName(s.slug)]));
  const extra = Object.fromEntries(ALL_PRODUCTS.filter((p) => !/^\/store\/catalog\/[^/]+\/tproduct\//.test(p.path)).map((p) => [p.id, p.section]));
  return new Response(JSON.stringify({ sections, extra }), { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
}
