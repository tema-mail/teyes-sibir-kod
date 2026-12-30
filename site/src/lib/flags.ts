// Что включено в сборке. Без переменных – как в бою; стенд включает всё (deploy/stend/magazin, docs/sostoyanie.md 30.12.2026).
/** Поиск в шапке, сравнение товаров /compare/ и подбор по авто /store/by-car/: Артём 30.12.2026 – не в бой, только стенд. */
export const POISK = import.meta.env.PUBLIC_POISK === '1';
/** Поле «Промокод» в заказе: Артём 30.12.2026 – промокоды не нужны; кодов нет – нет и поля. Код друга – отдельно (FriendField). */
export const PROMO = import.meta.env.PUBLIC_PROMO === '1';
