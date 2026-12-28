#!/usr/bin/env python3
"""Переобход после выкладки: карты сайта и страницы – в Яндекс и Google. Bing и другие – IndexNow на claude-vps (сам, раз в несколько часов).

  python3 scripts/pereobhod.py --status                      – квота Яндекса, карты в Яндексе и Google
  python3 scripts/pereobhod.py --karty                       – отправить три карты сайта в Яндекс и Google
  python3 scripts/pereobhod.py --stranitsy /services/alarm_installation   – страницы живой карты с этим началом в очередь Яндекса
Ключи: ~/.config/yandex/token, ~/.config/gsc/teyes-sa.json; в вывод не попадают. Google по API принимает только карту сайта:
Indexing API – для вакансий и трансляций, обычные страницы через него слать нельзя.
"""
import base64, json, os, pathlib, re, ssl, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
SITE = 'https://teyes-sibir.ru'
KARTY = [f'{SITE}/{n}' for n in ('sitemap.xml', 'sitemap-store.xml', 'sitemap-feeds.xml')]
H = pathlib.Path.home()
CTX = ssl.create_default_context(cafile='/etc/ssl/cert.pem' if os.path.exists('/etc/ssl/cert.pem') else None)  # у Python на маке своих корневых нет
YA = 'https://api.webmaster.yandex.net/v4/user/1860914175/hosts/' + urllib.parse.quote('https:teyes-sibir.ru:443', safe='')


def zapros(u, telo=None, metod=None, zag=None):
    d = telo if isinstance(telo, bytes) else json.dumps(telo).encode() if telo is not None else None
    r = urllib.request.Request(u, data=d, method=metod, headers={'Content-Type': 'application/json', **(zag or {})})
    for n in range(3):
        try:
            with urllib.request.urlopen(r, timeout=40, context=CTX) as o:
                return o.status, json.loads(o.read() or b'{}')
        except urllib.error.HTTPError as e:
            t = e.read().decode('utf-8', 'replace')
            if e.code < 500 or n == 2:
                return e.code, t[:300]
        except OSError as e:
            if n == 2:
                return 0, str(e)[:200]
        time.sleep(3)


def ya(put, telo=None):
    return zapros(YA + put, telo, zag={'Authorization': 'OAuth ' + (H / '.config/yandex/token').read_text().strip()})


def google():
    k = json.loads((H / '.config/gsc/teyes-sa.json').read_text())
    b = lambda x: base64.urlsafe_b64encode(x).rstrip(b'=')
    t = int(time.time())
    m = b(b'{"alg":"RS256","typ":"JWT"}') + b'.' + b(json.dumps(dict(iss=k['client_email'], scope='https://www.googleapis.com/auth/webmasters', aud=k['token_uri'], iat=t, exp=t + 900)).encode())
    with tempfile.NamedTemporaryFile('w') as f:  # файл 0600, живёт только на время подписи
        f.write(k['private_key'])
        f.flush()
        p = subprocess.run(['openssl', 'dgst', '-sha256', '-sign', f.name], input=m, capture_output=True, check=True).stdout
    s, d = zapros(k['token_uri'], urllib.parse.urlencode({'grant_type': 'urn:ietf:params:oauth:grant-type:jwt-bearer', 'assertion': (m + b'.' + b(p)).decode()}).encode(),
                  zag={'Content-Type': 'application/x-www-form-urlencoded'})
    assert s == 200, f'Google не дал токен: {s}'
    a = {'Authorization': 'Bearer ' + d['access_token']}
    s, d = zapros('https://www.googleapis.com/webmasters/v3/sites', zag=a)
    r = next(x['siteUrl'] for x in d['siteEntry'] if 'teyes-sibir.ru' in x['siteUrl'])
    return a, 'https://www.googleapis.com/webmasters/v3/sites/' + urllib.parse.quote(r, safe='') + '/sitemaps'


def status():
    print('Яндекс, квота:', *ya('/recrawl/quota'))
    for u in ('/user-added-sitemaps?limit=20', '/sitemaps?limit=20'):
        s, d = ya(u)
        print('Яндекс', u.split('?')[0], s, [(x['sitemap_url'], x.get('last_access_date', '')[:10], x.get('urls_count')) for x in d['sitemaps']] if s == 200 else d)
    a, u = google()
    s, d = zapros(u, zag=a)
    print('Google', s, [(x['path'], x.get('lastSubmitted', '')[:16], x.get('lastDownloaded', '')[:16], x.get('errors'), x.get('contents')) for x in d.get('sitemap', [])] if s == 200 else d)


def karty():
    a, u = google()
    for k in KARTY:
        print('Яндекс', k, *ya('/user-added-sitemaps', {'url': k}))
        print('Google', k, *zapros(u + '/' + urllib.parse.quote(k, safe=''), b'', 'PUT', a))


def stranitsy(nachalo):
    x = ''.join(urllib.request.urlopen(k, timeout=60, context=CTX).read().decode() for k in KARTY)   # работы и статьи лежат в sitemap-feeds.xml
    ps = [p for p in re.findall(r'<loc>([^<]+)</loc>', x) if p[len(SITE):].startswith(nachalo)]
    ok, net = 0, []
    for p in ps:
        s, d = ya('/recrawl/queue', {'url': p})
        if s in (200, 202):
            ok += 1
        else:
            net.append((p, s, d))
            if s == 429 or 'QUOTA' in str(d):
                break
    print(f'Яндекс, переобход: в карте {len(ps)}, принято {ok}, не принято {len(net)}', *net[:5], sep='\n  ')
    print('остаток квоты:', *ya('/recrawl/quota'))
    return not net


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--status']:
        status()
    elif a[:1] == ['--karty']:
        karty()
    elif a[:1] == ['--stranitsy'] and len(a) == 2:
        sys.exit(not stranitsy(a[1]))
    else:
        sys.exit(__doc__)
