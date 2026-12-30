export interface ShopProduct {
    id: string;
    title: string;
    priceRub: number;
}
export interface LoyaltyLevel {
    id: string;
    title: string;
    /** С какой суммы покупок за всё время, ₽. */
    fromRub: number;
    /** Сколько процентов от оплаченного деньгами возвращается баллами. */
    percent: number;
}
export interface LoyaltyProgram {
    /** Баллов за регистрацию в кабинете. */
    signupBonus: number;
    /** Какую долю заказа можно оплатить баллами, %. */
    maxRedeemPercent: number;
    levels: LoyaltyLevel[];
    /** Сколько дней заказ ждёт оплату, потом отменяется сам (1–7). */
    paymentDays: number;
    /** Через сколько дней после доставки баллы за заказ становятся доступны. */
    returnDays: number;
}
export interface Line {
    productId: string;
    qty: number;
}
export interface Profile {
    email: string;
    name: string;
    phone: string;
    birthday: string;
    newsConsent: boolean;
    /** Пароль задан – можно входить по почте и паролю; нет – только по коду (задать – кодом из письма, verify с password). */
    hasPassword: boolean;
}
export interface HistoryRow {
    at: string;
    /** Плюс – пришли, минус – ушли; 0 – смена состояния (например, «стали доступны»). */
    points: number;
    text: string;
    orderId: string | null;
}
export interface OrderView {
    id: string;
    /** Номер заказа на сайте (то, что видит флорист). */
    externalNum: string | null;
    placedAt: string;
    status: string;
    statusTitle: string;
    totalRub: number;
    pointsSpent: number;
    pointsEarn: number;
    lines: {
        title: string;
        qty: number;
        amountRub: number;
    }[];
    canCancel: boolean;
    /** Можно оплатить (путь Б: ждёт оплаты, исход прошлой попытки известен); демо – не задаёт. */
    canPay?: boolean;
    /** Что можно сделать демо-кнопками (в пути Б – действия магазина). */
    demo: {
        canMarkPaid: boolean;
        canMarkDelivered: boolean;
        canPassDay: boolean;
    };
}
export interface Account {
    profile: Profile;
    balance: {
        available: number;
        pending: number;
        held: number;
    };
    level: {
        title: string;
        percent: number;
    };
    next: {
        title: string;
        percent: number;
        leftRub: number;
    } | null;
    spentRub: number;
    levels: LoyaltyLevel[];
    history: HistoryRow[];
    orders: OrderView[];
}
export interface QuoteView {
    subtotalRub: number;
    /** Сколько баллов можно списать в этом заказе. */
    maxPoints: number;
    pointsUsed: number;
    payRub: number;
    earn: number;
    percent: number;
    /** Скидка по коду друга, ₽ (уже в payRub). Только путь Б с включённой программой «Приведи друга». */
    friendRub?: number;
    /** Скидка по промокоду, ₽ (уже в payRub). Только путь Б, когда код передан в quote. */
    promoRub?: number;
}
/** Код клиента и итоги «Приведи друга» – числами, без имён и заказов друзей. */
export interface ReferralView {
    code: string;
    /** Готовая ссылка: главная сайта с ?ref=КОД – сайт сам запоминает код и подставляет его в корзину. */
    link: string;
    /** Сколько друзей указали код. */
    invited: number;
    /** Баллов начислено за друзей (за вычетом возвратов). */
    earned: number;
    /** Баллов придёт, когда оплаченные первые заказы друзей завершатся. */
    pending: number;
    /** Условия программы сейчас; null – задано иначе (процентом, баллами). У старого сервера поля нет. */
    terms?: {
        friendRub: number | null;
        minSubtotalRub: number;
        inviterPercent: number | null;
    };
}
/**
 * Подходит ли код друга. Отказ: unknown – нет такого кода, self – свой, already – другой код уже указан, not_new – не
 * первый заказ, unavailable – скидка временно выключена, off – программы в магазине нет; message – текст покупателю.
 * Гостю отвечает только «есть ли код»: новый ли он покупатель, решает оформление – по телефону и почте.
 */
export type ReferralCheck = {
    valid: true;
    discountRub?: number;
    discountPercent?: number;
    minSubtotalRub?: number;
    combineWithBonuses?: boolean;
    points?: number;
} | {
    valid: false;
    reason: "unknown" | "self" | "already" | "not_new" | "unavailable" | "off";
    message: string;
};
/** Способ доставки для витрины: курьер магазина или служба с пунктами выдачи. */
export interface DeliveryMethodView {
    id: string;
    title: string;
    kind: "service" | "shop";
}
export type DeliveryService = "cdek" | "yandex";
/**
 * Выбор покупателя в заказе. Службой – город и пункт из ответов `delivery.locate` / `delivery.points`; цену сервер
 * спросит у службы сам. Курьер магазина – адрес и прочее строками, как раньше.
 */
export type DeliveryChoice = {
    method: DeliveryService;
    location: string;
    point: string;
} | ({
    method: "shop";
} & Record<string, string>);
export interface ShopApi {
    requestCode(email: string): Promise<{
        demoCode?: string;
    }>;
    /**
     * consent – согласия при первом входе (регистрация на сервере требует согласия на обработку ПДн; демо – не нужно).
     * Галочка не стоит – consent не передаётся (не { pdn: false }): вошедший раньше войдёт и без неё.
     * friendCode (путь Б) – код друга: скидка на первый заказ. Не подошёл – вход всё равно состоялся, причина – в
     * referral; программа выключена или кода не было – referral нет.
     */
    verify(email: string, code: string, consent?: {
        pdn: true;
        marketing?: boolean;
    }, password?: string, friendCode?: string): Promise<{
        referral?: {
            attached: boolean;
            reason?: string;
            message?: string;
        };
    }>;
    /**
     * Вход по почте и паролю. Неверно или пароля нет – ошибка «Неверная почта или пароль…». Задать, сменить, сбросить
     * пароль – verify(почта, код из письма, согласие, новый пароль): прежние входы закрываются.
     */
    loginPassword(email: string, password: string): Promise<void>;
    logout(): Promise<void>;
    /** Кто вошёл – лёгкий запрос для шапки; null – гость. */
    me(): Promise<{
        email: string;
        name: string;
    } | null>;
    /** null – не вошёл. */
    account(): Promise<Account | null>;
    /** Процент кешбэка вошедшего, для гостя – первого уровня. */
    rate(): Promise<number>;
    /**
     * null – не вошёл или корзина пуста (после отбрасывания товаров, которых нет в каталоге). Только чтение – на копии
     * данных в памяти: ни записей, ни событий (иначе острова, пересчитывающие корзину по subscribe, зациклились бы, в том
     * числе две вкладки с разным выбором баллов). Больше 99 штук одного товара – ошибка.
     */
    /** points – сколько баллов списать (целое ≥ 0); без него при usePoints – максимум. Больше доступного и доли списания не спишется. Путь Б – так же, режет сервер. */
    /** friendCode (путь Б) – код друга из поля корзины; указан при регистрации – скидка в расчёте и без него. Не подходит – ошибка с текстом. */
    /** promoCode (путь Б) – промокод: баллы считаются от суммы после его скидки. Вместе с friendCode – ошибка. */
    quote(input: {
        lines: Line[];
        usePoints: boolean;
        points?: number;
        friendCode?: string;
        promoCode?: string;
    }): Promise<QuoteView | null>;
    /**
     * delivery службой требует recipient (имя и телефон получателя); payRub – с доставкой. Демо доставку не знает.
     * idempotencyKey (путь Б) – ключ одной попытки оформления: повтор после обрыва связи с тем же ключом и тем же заказом
     * вернёт уже созданный заказ, а не второй. Без него – новый ключ на каждый вызов.
     * friendCode (путь Б) – код друга: скидка новому покупателю на первый заказ (в promoRub). Вместе с promoCode – ошибка.
     */
    placeOrder(input: {
        lines: Line[];
        usePoints: boolean;
        points?: number;
        meta: {
            externalNum: string;
            attribution?: {
                source: string;
                page: string;
                landing: string;
                marks: Record<string, string>;
            };
        };
        delivery?: DeliveryChoice;
        recipient?: {
            name: string;
            phone: string;
        };
        idempotencyKey?: string;
        promoCode?: string;
        friendCode?: string;
    }): Promise<{
        orderId: string;
        pointsUsed: number;
        earn: number;
        payRub: number;
        promoCode?: string | null;
        promoRub?: number;
    }>;
    cancelOrder(orderId: string): Promise<void>;
    updateProfile(patch: Partial<Omit<Profile, "email">>): Promise<void>;
    /** Изменения в этой вкладке (демо – и в соседних: общее хранилище); возвращает отписку. */
    subscribe(fn: () => void): () => void;
    /** Только путь Б: способы доставки, город и пункты службы, цена и срок до пункта (подсказка – итог считает сервер). */
    delivery?: {
        methods(): Promise<DeliveryMethodView[]>;
        locate(service: DeliveryService, q: string): Promise<{
            id: string;
            title: string;
            region: string;
        }[]>;
        points(service: DeliveryService, location: string): Promise<{
            code: string;
            address: string;
            work: string;
        }[]>;
        quote(service: DeliveryService, location: string, qty: number): Promise<{
            priceRub: number;
            daysMin: number;
            daysMax: number;
        }>;
    };
    /**
     * Только путь Б вне боя: оплатить тестовым банком (стенд – покупатель проходит путь до «оплачен»; в бою сервер
     * отвечает «нет такого адреса»). outcome – исход банка, по умолчанию успех.
     */
    pay?(orderId: string, outcome?: "success" | "declined.funds" | "declined.card" | "declined.3ds" | "unknown"): Promise<{
        result: string;
    }>;
    /**
     * Только путь Б: оплата картой (ЮKassa). available – подключена ли (нет у сервера такого адреса – нет); start – начать
     * оплату заказа вошедшего покупателя, сайт уводит его по confirmationUrl (https) на страницу ЮKassa; status – итог для
     * страницы возврата: paid – оплачен, pending – проверяем (не платить повторно), declined – не прошла (можно ещё раз),
     * none – оплаты нет; message – текст сервера для покупателя.
     */
    payments?: {
        available(): Promise<{
            card: boolean;
        }>;
        start(orderId: string): Promise<{
            confirmationUrl: string;
        }>;
        status(orderId: string): Promise<{
            state: "pending" | "paid" | "declined" | "none";
            message: string;
        }>;
    };
    /**
     * Только путь Б: «Приведи друга». mine – код и итоги вошедшего; null – не вошёл или программы в магазине нет.
     * В демо раздела нет: у него один покупатель на браузер, приглашать некого.
     */
    referral?: {
        mine(): Promise<ReferralView | null>;
        check(code: string): Promise<ReferralCheck>;
    };
    /** Только путь А: то, что в бою делает магазин. */
    demo?: {
        markPaid(orderId: string): Promise<void>;
        markDelivered(orderId: string): Promise<void>;
        passDays(days: number): Promise<void>;
    };
}
export interface DemoShopInput {
    products: ShopProduct[];
    program: LoyaltyProgram;
    /** Префикс ключей localStorage – свой, не пересекается с ключами сайта (сброс стирает всё по префиксу). */
    storagePrefix: string;
    /** Для тестов: своё хранилище, случайные байты и часы. */
    kv?: {
        get(key: string): string | null;
        set(key: string, value: string): void;
        remove(key: string): void;
        keys(): string[];
    };
    random?: (n: number) => Uint8Array;
    now?: () => Date;
}
export declare function createDemoShop(input: DemoShopInput): ShopApi;
export declare class ShopApiError extends Error {
    readonly status: number;
    readonly code: string;
    constructor(status: number, code: string, message: string);
}
/** `base` – адрес API без хвоста ("" – тот же хост, что сайт). `fetchImpl` – для тестов. */
export declare function createApiShop(base?: string, fetchImpl?: typeof fetch): ShopApi;
