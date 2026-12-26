"""Карта страниц «сигнализация с автозапуском на марку и модель» (решение Артёма 26.12.2026: поднимаем все 129).

Марка: адрес | латиницей | «сигнализация на …» | марка в базе StarLine | марка в каталоге Pandora
Модель: марка/адрес | латиницей | «сигнализация на …» | имена в базе StarLine (регулярка целиком) | имена Pandora (начало)
Факты по обеим базам собирает fakty.py, тексты – data/signalizacii/teksty/, страницу – sobrat.py.
"""
MARKI = """
toyota|Toyota|Тойоту|Toyota|Toyota
nissan|Nissan|Ниссан|Nissan|Nissan
honda|Honda|Хонду|Honda|Honda
lada|Lada|Ладу|Lada|Lada
subaru|Subaru|Субару|Subaru|Subaru
mercedes|Mercedes-Benz|Мерседес|Mercedes-Benz|Mercedes
suzuki|Suzuki|Сузуки|Suzuki|Suzuki
bmw|BMW|БМВ|BMW|BMW
kia|Kia|Киа|KIA|Kia
renault|Renault|Рено|Renault|Renault
hyundai|Hyundai|Хендай|Hyundai|Hyundai
volkswagen|Volkswagen|Фольксваген|Volkswagen|Volkswagen
mazda|Mazda|Мазду|Mazda|Mazda
audi|Audi|Ауди|Audi|Audi
ford|Ford|Форд|Ford|Ford
lexus|Lexus|Лексус|Lexus|Lexus
geely|Geely|Джили|Geely|Geely
haval|Haval|Хавал|HAVAL|Haval
chery|Chery|Чери|Chery|Chery
tenet|Tenet|Тенет|Tenet|Tenet
chevrolet|Chevrolet|Шевроле|Chevrolet|Chevrolet
skoda|Skoda|Шкоду|Skoda|Skoda
mitsubishi|Mitsubishi|Мицубиси|Mitsubishi|Mitsubishi
opel|Opel|Опель|Opel|Opel
infiniti|Infiniti|Инфинити|Infiniti|Infiniti
changan|Changan|Чанган|Changan|Changan
solaris|Solaris|Солярис|Solaris|Solaris
peugeot|Peugeot|Пежо|Peugeot|Peugeot
daihatsu|Daihatsu|Дайхатсу|Daihatsu|Daihatsu
tank|Tank|Танк|Tank|TANK
belgee|Belgee|Белджи|Belgee|Belgee
datsun|Datsun|Датсун|Datsun|Datsun
jetour|Jetour|Джетур|Jetour|Jetour
volvo|Volvo|Вольво|Volvo|Volvo
uaz|УАЗ|УАЗ|УАЗ|UAZ
citroen|Citroen|Ситроен|Citroen|Citroen
omoda|Omoda|Омоду|Omoda|Omoda
moskvich|Москвич|Москвич|Москвич|Moskvich
gac|GAC|ГАК|GAC|GAC
exeed|Exeed|Эксид|Exeed|Exeed
jetta|Jetta|Джетту|Jetta|JETTA
porsche|Porsche|Порше|Porsche|Porsche
"""
MODELI = """
lada/vesta|Lada Vesta|Ладу Весту|Vesta.*|Vesta
lada/granta|Lada Granta|Ладу Гранту|Granta.*|Granta
lada/largus|Lada Largus|Ладу Ларгус|Largus.*|Largus
honda/fit|Honda Fit|Хонду Фит|Fit|Fit(?! Shuttle)
honda/freed|Honda Freed|Хонду Фрид|Freed.*|Freed
honda/stepwgn|Honda Stepwgn|Хонду Степвагон|Stepwgn|Step
honda/accord|Honda Accord|Хонду Аккорд|Accord|Accord
honda/civic|Honda Civic|Хонду Цивик|Civic.*|Civic
honda/shuttle|Honda Shuttle|Хонду Шаттл|(Fit )?Shuttle|(Fit )?Shuttle
honda/vezel|Honda Vezel|Хонду Везел|Vezel|Vezel
honda/cr-v|Honda CR-V|Хонду СРВ|CR-V|CR-V
honda/n-wgn|Honda N-WGN|Хонду N-WGN|N-WGN|N-?WGN
honda/odyssey|Honda Odyssey|Хонду Одиссей|Odyssey|Odyssey
toyota/corolla|Toyota Corolla|Тойоту Короллу|Corolla( Axio| Fielder| Rumion)?|Corolla(?! Cross)
toyota/tank-roomy|Toyota Tank и Roomy|Тойоту Танк и Руми|Tank|Roomy|(Tank|Roomy)
toyota/camry|Toyota Camry|Тойоту Камри|Camry|Camry
toyota/wish|Toyota Wish|Тойоту Виш|Wish|Wish
toyota/raize|Toyota Raize|Тойоту Райз|Raize|Raize
toyota/rav4|Toyota RAV4|Тойоту РАВ4|RAV4( Prime)?|RAV-?4
toyota/passo|Toyota Passo|Тойоту Пассо|Passo|Passo
toyota/vitz-yaris|Toyota Vitz и Yaris|Тойоту Витц и Ярис|Vitz|Yaris|(Vitz|Yaris)(?! Cross)
toyota/harrier-venza|Toyota Harrier и Venza|Тойоту Харриер и Венза|Harrier|Venza|(Harrier|Venza)
toyota/avensis|Toyota Avensis|Тойоту Авенсис|Avensis|Avensis
toyota/sienta|Toyota Sienta|Тойоту Сиенту|Sienta|Sienta
toyota/allion-premio|Toyota Allion и Premio|Тойоту Аллион и Премио|Allion|Premio|(Allion|Premio)
nissan/x-trail|Nissan X-Trail|Ниссан Х-Трейл|X-Trail|X-Trail
nissan/almera|Nissan Almera|Ниссан Альмера|Almera|Almera
nissan/qashqai|Nissan Qashqai|Ниссан Кашкай|Qashqai(\\+2)?( \\(CN\\))?|Qashqai
nissan/note|Nissan Note|Ниссан Ноут|Note|Note
nissan/tiida|Nissan Tiida|Ниссан Тиида|Tiida.*|Tiida
nissan/teana|Nissan Teana|Ниссан Теана|Teana|Teana
nissan/primera|Nissan Primera|Ниссан Примера|Primera|Primera
nissan/ad-wingroad|Nissan AD и Wingroad|Ниссан АД и Вингроуд|AD|Wingroad|(AD\\b|Wingroad)
nissan/juke|Nissan Juke|Ниссан Жук|Juke|Juke
nissan/murano|Nissan Murano|Ниссан Мурано|Murano|Murano
ford/focus|Ford Focus|Форд Фокус|Focus|Focus
kia/rio|Kia Rio|Киа Рио|Rio|Rio
kia/sportage|Kia Sportage|Киа Спортейдж|Sportage.*|Sportage
kia/ceed|Kia Ceed|Киа Сид|Ceed( SW)?|Cee'?d
mazda/3-axela|Mazda 3 и Axela|Мазду 3 и Аксела|3|Axela|(3\\b|Axela)
mazda/6-atenza|Mazda 6 и Atenza|Мазду 6 и Атенза|6|Atenza|(6\\b|Atenza)
mazda/cx-5|Mazda CX-5|Мазду СХ-5|CX-5|CX-5\\b
mazda/demio|Mazda Demio|Мазду Демио|Demio|2|Demio|2\\b
chery/tiggo-4|Chery Tiggo 4|Чери Тигго 4|Tiggo 4( Pro)?|Tiggo 4
chery/tiggo-7-pro|Chery Tiggo 7 и 7 Pro|Чери Тигго 7 и 7 Про|Tiggo 7.*|Tiggo 7
subaru/forester|Subaru Forester|Субару Форестер|Forester|Forester
subaru/impreza-xv|Subaru Impreza и XV|Субару Импреза и XV|Impreza.*|XV|(Impreza|XV)
subaru/legacy-outback|Subaru Legacy и Outback|Субару Легаси и Аутбек|Legacy.*|Outback|(Legacy|Outback)
subaru/levorg|Subaru Levorg|Субару Леворг|Levorg|Levorg
suzuki/grand-vitara|Suzuki Grand Vitara|Сузуки Гранд Витара|Grand Vitara|Escudo|(Grand Vitara|Escudo)
suzuki/solio|Suzuki Solio|Сузуки Солио|Solio|Solio
suzuki/jimny|Suzuki Jimny|Сузуки Джимни|Jimny|Jimny
suzuki/sx4|Suzuki SX4|Сузуки SX4|SX4|SX-?4
renault/logan|Renault Logan|Рено Логан|Logan|Logan
renault/scenic|Renault Scenic|Рено Сценик|Scenic|Scenic
renault/duster|Renault Duster|Рено Дастер|Duster.*|Duster
renault/sandero|Renault Sandero|Рено Сандеро|Sandero|Sandero
renault/arkana|Renault Arkana|Рено Аркана|Arkana.*|Arkana
haval/jolion|Haval Jolion|Хавал Джолион|Jolion|Jolion
haval/dargo|Haval Dargo|Хавал Дарго|Dargo|Dargo
hyundai/solaris|Hyundai Solaris|Хендай Солярис|Solaris|Solaris
hyundai/tucson|Hyundai Tucson|Хендай Туссан|Tucson|Tucson
hyundai/creta|Hyundai Creta|Хендай Крета|Creta|Creta
volkswagen/polo|Volkswagen Polo|Фольксваген Поло|Polo.*|Polo
volkswagen/passat|Volkswagen Passat|Фольксваген Пассат|Passat.*|Passat
volkswagen/touareg|Volkswagen Touareg|Фольксваген Туарег|Touareg|Touareg
audi/q5|Audi Q5|Ауди Q5|Q5|Q5
audi/q3|Audi Q3|Ауди Q3|Q3|Q3
bmw/x5|BMW X5|БМВ Х5|X5|X5
lexus/rx|Lexus RX|Лексус РХ|RX|RX
geely/monjaro|Geely Monjaro|Джили Монжаро|Monjaro.*|(Monjaro|Xingyue L)
geely/coolray|Geely Coolray|Джили Кулрей|Coolray|(Coolray|Binyue)
geely/atlas|Geely Atlas и Atlas Pro|Джили Атлас и Атлас Про|Atlas( Pro)?|(Atlas|Boyue)
tenet/t4|Tenet T4|Тенет Т4|T4L?|T4
tenet/t7|Tenet T7|Тенет Т7|T7|T7
opel/astra|Opel Astra|Опель Астра|Astra.*|Astra
skoda/octavia|Skoda Octavia|Шкоду Октавию|Octavia|Octavia
chevrolet/niva|Chevrolet Niva|Шевроле Ниву|Niva|Niva
chevrolet/lacetti|Chevrolet Lacetti|Шевроле Лачетти|Lacetti|Lacetti
chevrolet/aveo|Chevrolet Aveo|Шевроле Авео|Aveo|Aveo
omoda/c5|Omoda C5|Омоду С5|C5|C5
peugeot/308|Peugeot 308|Пежо 308|308.*|308
"""
KOREN = '/services/alarm_installation'


def marki():
    out = []
    for l in MARKI.strip().splitlines():
        s, en, ru, sl, p = l.split('|')
        out.append(dict(tip='marka', slug=s, put=f'{KOREN}/{s}', en=en, ru=ru, sl_marka=sl, p_marka=p))
    return out


def modeli():
    out, m = [], {x['slug']: x for x in marki()}
    for l in MODELI.strip().splitlines():
        s, en, ru, *r = l.split('|')
        # регулярки с «|» внутри: последняя скобочная группа или последний кусок – Pandora, всё до неё – StarLine
        i = next((k for k in range(1, len(r)) if r[k].startswith('(') and k > 0), len(r) - 1)
        if s == 'mazda/demio':
            i = 2
        b = m[s.split('/')[0]]
        out.append(dict(tip='model', slug=s, put=f'{KOREN}/{s}', en=en, ru=ru, marka=b['slug'], sl_marka=b['sl_marka'],
                        p_marka=b['p_marka'], sl='|'.join(r[:i]), p='|'.join(r[i:])))
    return out


if __name__ == '__main__':
    print(len(marki()), len(modeli()))
    for x in modeli():
        print(x['slug'], '  SL:', x['sl'], '  P:', x['p'])
