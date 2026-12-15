"""Тесты дерева страниц кабинета: python3 -m unittest scripts/test_derevo_stranits.py"""
import pathlib, sys, unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import derevo_stranits as d

MENU = {'menus': {
    'services': {'sections': [
        {'title': 'Установка Teyes', 'href': '/teyes-sibir-kod/services/installation_teyes/', 'groups': [
            {'name': 'Япония', 'items': [{'name': 'Honda', 'href': '/teyes-sibir-kod/multimedia_teyes/honda/'}]}]},
        {'title': 'Сигнализации', 'href': '/teyes-sibir-kod/services/alarm_installation/', 'groups': [
            {'name': 'Охрана', 'items': [{'name': 'Установка сигнализаций', 'href': '/teyes-sibir-kod/services/alarm_installation/'},
                                         {'name': 'StarLine', 'href': '/teyes-sibir-kod/services/starline/'}]}]},
        {'title': 'Тонировка и защита', 'groups': [{'name': 'Плёнки', 'items': [{'name': 'Тонировка', 'href': '/tinting/'}]}]}]},
    'store': {'sections': [
        {'title': 'Магнитолы Teyes', 'href': '/teyes-sibir-kod/store/catalog_teyes/'},
        {'title': 'Комплекты Teyes', 'href': '/teyes-sibir-kod/store/catalog/', 'groups': [
            {'name': 'Япония', 'items': [{'name': 'Honda', 'href': '/teyes-sibir-kod/store/catalog/honda/'}]},
            {'name': 'Другие', 'items': []}]},
        {'title': 'Автозвук', 'href': '/teyes-sibir-kod/store/autosound/'}]}}}

PAGES = {p: ('', '') for p in [
    '/', '/services', '/services/installation_teyes', '/services/alarm_installation', '/services/starline', '/tinting',
    '/atermal', '/multimedia_teyes', '/multimedia_teyes/honda', '/multimedia_teyes/honda/vezel', '/store',
    '/store/catalog', '/store/catalog/honda', '/store/catalog/acura', '/store/catalog/155839305982-signalizatsiya',
    '/store/catalog/honda/teyes-cc3-honda-fit', '/store/catalog/teyes-cc4-volvo-s80', '/blog', '/blog/teyesnsk',
    '/works', '/works/honda', '/work/honda/ustanovka-fit', '/teyes_cc3_2k_honda_fit', '/work/haval_h9',
    '/teyes_ux_one_toyota_raize_daihatsu_rocky', '/contacts', '/politica']}
PAGES['/store/catalog/acura'] = ('Штатные магнитолы Teyes Acura', '')
PRODUCTS = [{'id': '1', 'path': '/store/catalog/honda/teyes-cc3-honda-fit', 'title': 'Teyes CC3 Honda Fit', 'price': 30000,
             'editions': [{'price': 25000}, {'price': 0}], 'images': ['a.webp']},
            {'id': '2', 'path': '/store/catalog/teyes-cc4-volvo-s80', 'title': 'Teyes CC4 Volvo S80', 'price': 40000, 'images': []},
            {'id': '3', 'path': '/store/catalog/honda/skryt', 'title': 'Скрытый', 'price': 1, 'hidden': True, 'images': []}]
WORKS = {'honda': 'Honda', 'toyota': 'Toyota', 'daihatsu': 'Daihatsu', 'haval': 'Haval'}


def find(tree, u):
    return next((n for n in d.walk(tree) if n['u'] == u), None)


def parent(tree, u):
    return next((n for n in d.walk(tree) if any(c['u'] == u for c in n['c'])), None)


class Derevo(unittest.TestCase):
    def setUp(self):
        self.t = d.build(PAGES, PRODUCTS, MENU)

    def test_razdely_po_poryadku(self):
        self.assertEqual([n['n'] for n in self.t],
                         ['Главная', 'Сервис', 'Магазин', 'Блог', 'Наши работы', 'Компания', 'Юридические', 'Технические'])

    def test_vse_stranitsy_na_meste(self):
        u = {n['u'] for n in d.walk(self.t)}
        self.assertFalse(set(PAGES) - u)
        self.assertFalse([n['u'] for n in d.walk(self.t) if n['k'] == 'Не разобрано'])

    def test_marki_vnutri_komplektov(self):
        honda = find(self.t, '/store/catalog/honda')
        self.assertEqual(parent(self.t, '/store/catalog/honda')['n'], 'Япония')
        self.assertEqual({c['u'] for c in honda['c']}, {'/store/catalog/honda/teyes-cc3-honda-fit', '/store/catalog/honda/skryt'})
        # «Комплекты Teyes» – выбор марки: своих товаров нет, товар без марки – в группе «Без марки»
        kompl = find(self.t, '/store/catalog')
        self.assertFalse([c for c in kompl['c'] if c['k'] == 'Карточка товара'])
        self.assertEqual(parent(self.t, '/store/catalog/teyes-cc4-volvo-s80')['n'], 'Без марки')

    def test_pustoy_katalog_i_marka_vne_menyu(self):
        self.assertIsNotNone(find(self.t, '/store/autosound'))  # пустой каталог тоже в дереве
        acura = find(self.t, '/store/catalog/acura')
        self.assertEqual((acura['n'], parent(self.t, '/store/catalog/acura')['n']), ('Acura', 'Другие'))
        self.assertEqual(parent(self.t, '/store/catalog/155839305982-signalizatsiya')['n'], 'Старые разделы Tilda')

    def test_tovar(self):
        p = find(self.t, '/store/catalog/honda/teyes-cc3-honda-fit')
        self.assertEqual((p['id'], p['price'], p['img'], p['hidden']), ('1', 25000, 'a.webp', False))
        self.assertTrue(find(self.t, '/store/catalog/honda/skryt')['hidden'])

    def test_servis(self):
        self.assertEqual(parent(self.t, '/multimedia_teyes/honda/vezel')['u'], '/multimedia_teyes/honda')
        self.assertEqual(parent(self.t, '/multimedia_teyes')['u'], '/services/installation_teyes')
        self.assertEqual(parent(self.t, '/atermal')['u'], '/tinting')
        # пункт меню с адресом раздела не дублируется
        alarm = find(self.t, '/services/alarm_installation')
        self.assertEqual(sum(1 for n in d.walk(self.t) if n['u'] == '/services/alarm_installation'), 1)
        self.assertIsNotNone(find([alarm], '/services/starline'))

    def test_raboty_po_markam(self):
        honda = find(self.t, '/works/honda')
        self.assertEqual(parent(self.t, '/works/honda')['n'], 'Наши работы')
        self.assertEqual({c['u'] for c in honda['c']}, {'/work/honda/ustanovka-fit', '/teyes_cc3_2k_honda_fit'})
        self.assertEqual(find(self.t, '/work/haval_h9')['k'], 'Работа')

    def test_marka_ta_chto_ranshe(self):
        self.assertEqual(d.brand_of('/teyes_ux_one_toyota_raize_daihatsu_rocky', WORKS), 'toyota')
        self.assertEqual(d.brand_of('/cc4pro_lexus_rx350', {'lexus': 'Lexus'}), 'lexus')
        self.assertEqual(d.brand_of('/work/infinity/x', {}), 'infiniti')
        self.assertIsNone(d.brand_of('/certificates', WORKS))

    def test_yur_i_kompaniya(self):
        self.assertEqual(parent(self.t, '/politica')['n'], 'Юридические')
        self.assertEqual(parent(self.t, '/contacts')['n'], 'Компания')


if __name__ == '__main__':
    unittest.main()
