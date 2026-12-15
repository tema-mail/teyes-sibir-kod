// Блок цены по способу оплаты (Артём 15.12, образец – скрин карточки BMW E46): одна крупная цена – наличными,
// под чертой – «За безналичный расчёт» со значком СБП и «В рассрочку от … ₽/мес.» со значком Т-Банка.
// На всех товарах с 15.12 (Артём: «да, вводи на всех»); откат – сборка с PUBLIC_PAY_BLOCK=0.
import { CashHint } from './ProductBuy';

/** Рассрочка – одна сумма на всех товарах, калькулятор позже (Артём 15.12: «везде от 2500 рублей в месяц»). */
export const INSTALLMENT_FROM = 2500;
/** Дешевле этой цены строку рассрочки не показываем: платёж 2 500 ₽/мес. за кабель в 900 ₽ – бессмыслица. */
export const INSTALLMENT_MIN_PRICE = 5000;

const rub = (n: number) => new Intl.NumberFormat('ru-RU').format(Math.round(n)) + ' ₽';

// Знак СБП – рисунок своими силами по фирменным цветам, без внешних файлов
const Sbp = () => (
  <svg class="pay__ico" viewBox="0 0 25 32" width="22" height="28" aria-hidden="true">
    <path fill="#5B57A2" d="M0 8.6l3.66 6.53v3.99L0 25.63z" />
    <path fill="#D90751" d="M14.05 12.76l3.43-2.1 7.02-.01-10.45 6.4z" />
    <path fill="#FAB718" d="M14.03 8.56l.02 8.65-3.67-2.25V2z" />
    <path fill="#ED6F26" d="M24.5 10.65l-7.02.01-3.45-2.1L24.5 2z" />
    <path fill="#63B22F" d="M14.05 25.71v-4.2l-3.67-2.2.01 12.94z" />
    <path fill="#1487C9" d="M17.47 23.62L3.66 15.13 0 8.6l24.48 15z" />
    <path fill="#017F36" d="M10.39 31.25l3.66-5.54 3.42-2.09 7.01-.01z" />
    <path fill="#984995" d="M0 25.63l10.42-6.32-3.5-2.15-3.26 1.96z" />
  </svg>
);

// Знак Т-Банка – жёлтый щит с буквой Т
const Tbank = () => (
  <svg class="pay__ico" viewBox="0 0 32 32" width="28" height="28" aria-hidden="true">
    <path fill="#FFDD2D" d="M2 2h28v14.4c0 3.7-2 7.1-5.2 8.9L16 30.2l-8.8-4.9C4 23.5 2 20.1 2 16.4z" />
    <path fill="#333" d="M9 9.2h14v4.4h-4.8v10h-4.4v-10H9z" />
  </svg>
);

/** card – безналичная цена; 0, если у товара её нет: тогда без строки безнала и без «со скидкой за наличный». */
export default function PayBlock({ cash, card }: { cash: number; card: number }) {
  const hasCard = card > cash;
  const hasInstallment = cash >= INSTALLMENT_MIN_PRICE;
  return (
    <div class="pay">
      {hasCard && <span class="pay__lead">Цена указана со скидкой за наличный расчёт <CashHint /></span>}
      <b class="pay__cash">{rub(cash)}</b>
      {(hasCard || hasInstallment) && (
        <div class="pay__rows">
          {hasCard && <div class="pay__row"><Sbp /><span>За безналичный расчёт:</span><b>{rub(card)}</b></div>}
          {hasInstallment && <div class="pay__row"><Tbank /><span>В рассрочку:</span><b>от {rub(INSTALLMENT_FROM)} / мес.</b></div>}
        </div>
      )}
    </div>
  );
}
