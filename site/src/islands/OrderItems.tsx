// Состав корзины на странице заказа: вариант, опции, количество, удаление. Общий для заказа заявкой (Order) и через кабинет (OrderLk).
import { cart, removeFromCart, setQty } from '../lib/store';

const rub = (n: number) => new Intl.NumberFormat('ru-RU').format(Math.round(n)) + ' ₽';
const BASE = import.meta.env.BASE_URL.replace(/\/$/, ''); // в корзине адрес товара – как на сайте, без подпапки копии

export default function OrderItems() {
  return (
    <ul class="drawer__list">
      {cart.value.map((i) => (
        <li class="line">
          {i.image && <img src={i.image} alt="" width="72" height="72" loading="lazy" />}
          <div class="line__body">
            <p class="line__title"><a href={BASE + i.path + '/'}>{i.title}</a></p>
            {i.variant && <p class="line__meta">{i.variant}</p>}
            {i.addons.length > 0 && <p class="line__meta">+ {i.addons.join(', ')}</p>}
            <div class="line__row">
              <div class="buy__qty" role="group" aria-label="Количество">
                <button type="button" aria-label="Меньше" onClick={() => setQty(i.key, i.qty - 1)}>−</button>
                <span>{i.qty}</span>
                <button type="button" aria-label="Больше" onClick={() => setQty(i.key, i.qty + 1)}>+</button>
              </div>
              <b>{rub(i.price * i.qty)}</b>
            </div>
          </div>
          <button type="button" class="line__del" aria-label={`Убрать ${i.title}`} onClick={() => removeFromCart(i.key)}>×</button>
        </li>
      ))}
    </ul>
  );
}
