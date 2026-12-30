#!/usr/bin/env python3
"""Сторож магазина teyes-sibir.ru (claude-vps, раз в 15 минут, без нейросетей): кабинет и корзина отвечают за сайтом, админка магазина
открывается, копия базы не старше 30 часов, писем с кодом входа осталось больше 20 (тариф – 100 в месяц, Артём 30.12.2026).

Сломалось – строка в аварии бота Евы (Секретарь берёт в отчёт дня) и одно сообщение Артёму; ночью 01:00–07:00 НСК сообщение ждёт утра.
Починилось – одно «починено». Одна неудача – ещё не авария: сеть моргает, ждём вторую проверку через 2 минуты.
Образец – сторож сквозной аналитики. Ставит deploy/boy/magazin/naruzhu.sh storozh.
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

SAYT = "https://teyes-sibir.ru"
ADMINKA = "https://shop.teyes-sibir.ru"
PISEM_MALO = 20
BOT = os.path.expanduser("~/.config/koordinator-bot")
AVARII = os.path.expanduser("~/koordinator-bot/data/avarii")
SOST = os.path.expanduser("~/.local/state/teyes-shop-storozh.json")


def kod(adres):
    try:
        with urllib.request.urlopen(adres, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def proverit():
    try:
        for adres, zhdem, chto in ((SAYT + "/api/account", 401, "кабинет покупателя"), (SAYT + "/api/rate", 200, "корзина и заказы"),
                                   (ADMINKA + "/", 200, "админка магазина")):
            k = kod(adres)
            if k != zhdem:
                return f"{chto} не отвечает (код {k}) – контейнеры teyes-shop на firstvds-msk"
        with urllib.request.urlopen(ADMINKA + "/zdorovye.json", timeout=20) as r:
            z = json.load(r)
    except Exception as e:  # noqa: BLE001
        return f"магазин не отвечает ({type(e).__name__})"
    if time.time() - z["v"] > 3600:
        return "сводка здоровья не обновлялась больше часа – таймер teyes-shop-zdorovye на firstvds-msk"
    if not z["api"]:
        return "движок магазина не отвечает – контейнер teyes-shop-api на firstvds-msk"
    if not 0 <= z["kopiya_ch"] <= 30:
        return "нет свежей копии базы заказов – таймер teyes-shop-backup на firstvds-msk"
    if z["pisem"] < 0:
        return "RuSender не отдаёт остаток писем – коды входа в кабинет могут не уходить"
    if z["pisem"] <= PISEM_MALO:
        return f"писем с кодом входа осталось {z['pisem']} из 100 на месяц – кончатся, и новые покупатели не войдут"
    return ""


def otpravit(tekst):
    try:
        token, chat = (open(os.path.join(BOT, x)).read().strip() for x in ("token", "owner_id"))
        telo = urllib.parse.urlencode({"chat_id": chat, "text": tekst}).encode()
        urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data=telo, timeout=30)
        return True
    except Exception as e:  # noqa: BLE001 – токен в вывод не попадает: печатаем только тип
        print("telegram:", type(e).__name__, file=sys.stderr)
        return False


def zapisat(seychas, tekst):
    os.makedirs(AVARII, exist_ok=True)
    with open(os.path.join(AVARII, f"{seychas.date()}.md"), "a", encoding="utf-8") as f:
        f.write(f"- {seychas:%H:%M} **Магазин TEYES**: {tekst}\n")


def main():
    seychas = dt.datetime.now(ZoneInfo("Asia/Novosibirsk"))
    try:
        byl = json.load(open(SOST))
    except (OSError, ValueError):                              # первого запуска ещё не было или файл битый – начинаем с чистого
        byl = {}
    p = proverit()
    if p and not byl.get("problema"):
        time.sleep(120)
        p = proverit()
    if p:
        if not byl.get("problema"):
            zapisat(seychas, p)
        skazano = byl.get("skazano") or (not 1 <= seychas.hour < 7 and otpravit(f"Ева ⚠ Магазин TEYES: {p}."))
        byl = {"problema": p, "skazano": skazano}
    elif byl.get("problema"):
        zapisat(seychas, "починено, магазин отвечает")
        if byl.get("skazano"):
            otpravit("Ева ✅ Починено: магазин TEYES снова в порядке.")
        byl = {}
    print(p or "ок")
    os.makedirs(os.path.dirname(SOST), exist_ok=True)
    with open(SOST, "w") as f:
        json.dump(byl, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
