// Каталог для поиска, подбора и сравнения – одним файлом, грузится, только когда покупатель начал искать.
// Строки-массивы вместо объектов: 3 400 товаров, лишние имена полей весили бы вдвое больше. Разбор – lib/index-file.ts.
import { PRODUCTS, toCard } from '../../lib/catalog';
import { fitsOf, type CarBrand } from '../../lib/cars';
import cars from '../../data/cars.json';

const BRANDS = cars as unknown as CarBrand[];
export const GET = () => {
  const items = PRODUCTS.map((p) => {
    const c = toCard(p);
    const kit = !['accessories', 'camera', 'teyes'].includes(p.section);
    return [c.id, c.path, c.title, c.price, c.priceOld, c.priceCard, c.from ? 1 : 0, c.mark, c.model, c.image.split('/').pop() || '', c.brand, p.section, kit ? fitsOf(p.title, BRANDS, p.section) : []];
  });
  // Характеристики – только у аксессуаров: у магнитол сравнение идёт по таблице серий (data/card-details.ts)
  const specs = Object.fromEntries(PRODUCTS.filter((p) => (p.section === 'accessories' || p.section === 'camera') && p.characteristics.length)
    .map((p) => [p.id, p.characteristics.map((x) => [x.title, x.value])]));
  return new Response(JSON.stringify({ items, specs, brands: BRANDS }), { headers: { 'content-type': 'application/json; charset=utf-8' } });
};
