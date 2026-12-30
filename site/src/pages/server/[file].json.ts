// Файлы для сервера магазина, а не для покупателя: каталог с ценами и правила программы. Выкладка берёт их из сборки,
// отдаёт командам shop-cli и на сайт не выкладывает (deploy/stend/deploy.sh). Без кабинета – не собираются.
import { PRODUCTS, sectionName, type Product } from '../../lib/catalog';
import { serverCatalog } from '../../lib/lk/server-catalog';
import { serverSettings } from '../../lib/lk/program';
import { isKit, modelLabel } from '../../lib/sections';
import program from '../../data/loyalty.json';

/** Метки для промокодов «только на раздел»: раздел магазина и серия магнитолы. */
const groupsOf = (p: Product) => [isKit(p.section) ? 'Комплекты Teyes' : sectionName(p.section), ...(p.model ? [modelLabel(p.path, p.model)] : [])];
const FILES: Record<string, () => unknown> = {
  catalog: () => serverCatalog(PRODUCTS, groupsOf),
  loyalty: () => ({ ...serverSettings(program), friendDiscountRub: program.friend.discountRub }),
};
export const getStaticPaths = () => (import.meta.env.PUBLIC_LOYALTY === 'api' ? Object.keys(FILES).map((file) => ({ params: { file } })) : []);
export const GET = ({ params }: { params: { file: string } }) => new Response(JSON.stringify(FILES[params.file]()));
