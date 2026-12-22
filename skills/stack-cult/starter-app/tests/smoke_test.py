#!/usr/bin/env python3
"""Test de fum pentru șablon: parcurge fluxul complet al unui participant și al cercetătorului.

Rulare (cu serverul pornit: cd public && php -S 127.0.0.1:8099):
    python3 tests/smoke_test.py http://127.0.0.1:8099 PAROLA_ADMIN

Fără dependențe externe. Nu-l rula pe serverul de producție: creează și șterge date de test.
"""
import http.cookiejar
import io
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

BASE = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else 'http://127.0.0.1:8099'
ADMIN_PASSWORD = sys.argv[2] if len(sys.argv) > 2 else 'admin-test-123'

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
results = []


def check(name, cond, detail=''):
    results.append((name, bool(cond)))
    print(('OK   ' if cond else 'EȘEC ') + name + (f'  [{detail}]' if detail and not cond else ''))


def req(path, data=None, headers=None, method=None, form=None):
    headers = dict(headers or {})
    body = None
    if form is not None:
        body = urllib.parse.urlencode(form).encode()
        headers['Content-Type'] = 'application/x-www-form-urlencoded'
    elif data is not None:
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        headers.setdefault('Content-Type', 'application/json')
    r = urllib.request.Request(BASE + path, data=body, headers=headers, method=method)
    try:
        with opener.open(r) as res:
            return res.status, res.read(), dict(res.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers)


def api(route, data=None, token=None, method=None):
    h = {'X-Session-Token': token} if token else {}
    status, body, _ = req('/api/index.php?r=' + route, data, h, method)
    try:
        return status, json.loads(body)
    except ValueError:
        return status, {'raw': body[:200]}


def csrf_from(html):
    m = re.search(rb'name="csrf" value="([a-f0-9]+)"', html)
    return m.group(1).decode() if m else ''


# ---- Cercetătorul: intrare, migrații, coduri ----
s, html, _ = req('/admin/index.php?p=login')
check('admin: pagina de intrare', s == 200 and b'Parola' in html)
s, html, _ = req('/admin/index.php?p=login', form={'csrf': csrf_from(html), 'parola': 'gresit'})
check('admin: parola greșită e refuzată', b'Parol\xc4\x83 gre\xc8\x99it\xc4\x83' in html)
s, html, _ = req('/admin/index.php?p=login')
s, html, _ = req('/admin/index.php?p=login', form={'csrf': csrf_from(html), 'parola': ADMIN_PASSWORD})
check('admin: intrare reușită', s == 200 and ('Bază de date'.encode() in html or b'Prezentare' in html))
s, html, _ = req('/admin/index.php?p=baza')
if b'Aplic\xc4\x83 migra' in html:
    s, html, _ = req('/admin/index.php?p=baza', form={'csrf': csrf_from(html), 'actiune': 'migreaza'})
check('admin: migrațiile au rulat', b'Baza de date e la zi' in html or b'Aplicate' in html)
check('admin: app.config.json valid', 'app.config.json e în regulă'.encode() in html)

s, html, _ = req('/admin/index.php?p=participanti')
s, html, _ = req('/admin/index.php?p=participanti', form={'csrf': csrf_from(html), 'actiune': 'coduri', 'numar': '2', 'grup': 'test'})
codes = re.findall(rb'<code class="cod">([A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4})</code>', html)
check('admin: 2 coduri generate', len(codes) == 2, html[:300])
s, html2, _ = req('/admin/index.php?p=participanti')
check('admin: codurile se văd și la o nouă deschidere', all(c in html2 for c in codes))
code = codes[0].decode() if codes else ''

# ---- Participantul ----
s, cfg = api('config')
check('api: config public', s == 200 and cfg['app']['slug'] and 'admin_password_hash' not in json.dumps(cfg))
s, r = api('auth/code', {'code': 'AAAA-BBBB-CCCC'})
check('api: cod greșit refuzat', s == 401)
s, r = api('auth/code', {'code': code.lower().replace('-', ' ')})
check('api: intrare cu cod (litere mici, spații)', s == 200 and len(r.get('token', '')) == 64, r)
tok = r.get('token')

s, r = api('entries', token=tok)
check('api: fără acord nu se văd date', s == 403 and r.get('need_consent'))
s, r = api('consent', {'version': 'versiune-veche', 'accept': True}, tok)
check('api: acord pe versiune greșită refuzat', s == 400)
s, r = api('consent', {'version': cfg['consent']['version'], 'accept': True}, tok)
check('api: acord dat', s == 200)
s, me = api('me', token=tok)
check('api: me arată acordul curent', me.get('consent', {}).get('current') is True)

# Fotografie: un JPEG minim, valid.
try:
    from PIL import Image
    buf = io.BytesIO()
    Image.new('RGB', (40, 30), (75, 42, 123)).save(buf, 'JPEG')
    jpeg = buf.getvalue()
except ImportError:
    jpeg = bytes.fromhex('ffd8ffe000104a46494600010100000100010000ffdb004300' + '01' * 64 + 'ffc0000b080001000101011100ffc4001f0000010501010101010100000000000000000102030405060708090a0bffda0008010100003f00d2cf20ffd9')
boundary = 'x' + uuid.uuid4().hex
mp = (f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="a.jpg"\r\nContent-Type: image/jpeg\r\n\r\n').encode() + jpeg + f'\r\n--{boundary}--\r\n'.encode()
s, body, _ = req('/api/index.php?r=upload', mp, {'X-Session-Token': tok, 'Content-Type': f'multipart/form-data; boundary={boundary}'})
photo = json.loads(body)
check('api: fotografie urcată', s == 201 and photo.get('id'), body[:200])

mp_bad = (f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="a.php"\r\nContent-Type: image/jpeg\r\n\r\n<?php echo 1;\r\n--{boundary}--\r\n').encode()
s, body, _ = req('/api/index.php?r=upload', mp_bad, {'X-Session-Token': tok, 'Content-Type': f'multipart/form-data; boundary={boundary}'})
check('api: fișier care nu e imagine refuzat', s == 415)

uid = str(uuid.uuid4())
entry = {'client_uuid': uid, 'type': 'moment', 'created_at': '2026-12-09T10:00:00Z',
         'data': {'cand': '2026-12-09T10:00:00Z', 'ce': 'Am mâncat ciorbă de perișoare cu bunica; țuică, șnițel.',
                  'cu_cine': 2, 'stare': 4, 'foto': [photo.get('id')], 'camp_necunoscut': 'x'}}
s, r = api('entries', entry, tok)
check('api: înregistrare salvată', s == 201, r)
s, r = api('entries', entry, tok)
check('api: retrimiterea nu dublează (offline sync)', s == 200 and r.get('duplicate'))

s, r = api('entries', {'client_uuid': str(uuid.uuid4()), 'type': 'moment', 'data': {'ce': 'x', 'cu_cine': 99}}, tok)
check('api: validare (câmp obligatoriu, opțiune invalidă)', s == 422 and 'cand' in r.get('fields', {}) and 'cu_cine' in r.get('fields', {}))
s, r = api('entries', {'client_uuid': str(uuid.uuid4()), 'type': 'moment', 'data': {'cand': '2026-12-09T11:00:00Z', 'ce': '=HYPERLINK("http://rau")', 'cu_cine': 1}}, tok)
check('api: text care arată ca o formulă e acceptat', s == 201)
s, r = api('entries', {'client_uuid': str(uuid.uuid4()), 'type': 'zi', 'data': {'data': '2026-12-09', 'surse': ['social', 'tv'], 'ore_ecran': 3.5, 'a_fost_obisnuita': True}}, tok)
check('api: al doilea tip (multi, number, boolean)', s == 201, r)
s, r = api('entries', {'client_uuid': str(uuid.uuid4()), 'type': 'moment', 'data': {'cand': '2026-12-09', 'ce': 'x', 'cu_cine': 1, 'foto': [999999]}}, tok)
check('api: fotografia altcuiva refuzată', s == 400)
s, r = api('entries', {'client_uuid': str(uuid.uuid4()), 'type': 'zi', 'data': {'data': '2026-12-10', 'a_fost_obisnuita': True, 'ce_a_fost_altfel': 'nu trebuia'}}, tok)
s2, r2 = api('entries', {'client_uuid': str(uuid.uuid4()), 'type': 'zi', 'data': {'data': '2026-12-11', 'a_fost_obisnuita': False, 'ce_a_fost_altfel': 'am fost la bunici'}}, tok)
s3, lst = api('entries', token=tok)
zi = {e['data'].get('data'): e['data'] for e in lst.get('entries', []) if e['type'] == 'zi'}
check('show_if: răspunsul la o întrebare ascunsă e ignorat', s == 201 and 'ce_a_fost_altfel' not in zi.get('2026-12-10', {'ce_a_fost_altfel': 1}))
check('show_if: răspunsul la o întrebare vizibilă se păstrează', s2 == 201 and zi.get('2026-12-11', {}).get('ce_a_fost_altfel') == 'am fost la bunici')

s, r = api('entries', token=tok)
ents = r.get('entries', [])
check('api: diacriticele se păstrează', any('perișoare' in (e['data'].get('ce') or '') and 'țuică' in e['data']['ce'] for e in ents))
check('api: câmpurile necunoscute ignorate', all('camp_necunoscut' not in e['data'] for e in ents))

# Al doilea participant nu vede datele primului.
s, r2 = api('auth/code', {'code': codes[1].decode()})
tok2 = r2.get('token')
api('consent', {'version': cfg['consent']['version'], 'accept': True}, tok2)
s, r = api('entries', token=tok2)
check('api: participanții nu văd datele altora', s == 200 and r['entries'] == [])
s, body, _ = req(f'/api/index.php?r=file&id={photo.get("id")}', headers={'X-Session-Token': tok2})
check('api: fotografia altcuiva nu poate fi citită', s == 404)

# ---- Export ----
s, html, h = req('/admin/index.php?p=export&tip=moment&format=csv')
csv_text = html.decode('utf-8-sig')
check('export: CSV cu BOM și diacritice', html.startswith(b'\xef\xbb\xbf') and 'perișoare' in csv_text, csv_text[:200])
check('export: formulele Excel sunt neutralizate', '\'=HYPERLINK' in csv_text and ',=HYPERLINK' not in csv_text and '"=HYPERLINK' not in csv_text)
check('export: coloane din schemă', 'cu_cine' in csv_text.splitlines()[0] and 'foto_nr' in csv_text.splitlines()[0])
s, html, h = req('/admin/index.php?p=export&tip=zi&format=csv')
line0 = html.decode('utf-8-sig').splitlines()[0]
check('export: multi devine variabile 0/1', 'surse_social' in line0 and 'surse_tv' in line0)
s, sps, h = req('/admin/index.php?p=export&tip=moment&format=sps')
sps = sps.decode()
check('export: sintaxă SPSS cu etichete', 'VALUE LABELS cu_cine' in sps and "'Cu familia'" in sps and 'GET DATA' in sps)

# ---- Drepturile participantului ----
s, body, _ = req('/api/index.php?r=me/export', headers={'X-Session-Token': tok})
check('api: participantul își descarcă datele', s == 200 and 'perișoare' in body.decode())
s, r = api('consent/withdraw', {}, tok)
s, html, _ = req('/admin/index.php?p=export&tip=moment&format=csv')
check('export: fără acord, datele nu mai intră în export', 'perișoare' not in html.decode('utf-8-sig'))
api('consent', {'version': cfg['consent']['version'], 'accept': True}, tok)
s, r = api('me/delete', {'confirm': 'nu'}, tok)
check('api: ștergerea cere confirmare', s == 400)
s, r = api('me/delete', {'confirm': 'STERGE'}, tok)
check('api: ștergere completă', s == 200)
s, r = api('me', token=tok)
check('api: după ștergere sesiunea nu mai merge', s == 401)
s, r = api('auth/code', {'code': code})
check('api: după ștergere codul nu mai merge', s == 401)

# ---- Securitate ----
s, html, _ = req('/admin/index.php?p=participanti', form={'csrf': 'gresit', 'actiune': 'coduri', 'numar': '1'})
check('admin: formular fără CSRF refuzat', s == 400)
s, r = api('nu-exista')
check('api: rută necunoscută → 404', s == 404)

# ---- Memento și configurația publică ----
s, body, h = req('/api/index.php?r=reminder.ics')
ics = body.decode()
check('memento: fișier de calendar valid', s == 200 and 'text/calendar' in h.get('Content-Type', '') and 'RRULE:FREQ=DAILY' in ics and 'BEGIN:VALARM' in ics and '\r\n' in ics)
s, cfg2 = api('config')
check('config: profilul și mementoul sunt publice, fără secrete', s == 200 and cfg2.get('profile') and cfg2.get('reminder') and 'admin_password_hash' not in json.dumps(cfg2))

# ---- Notificări push ----
s, r = api('push/key')
check('push: cheia publică VAPID (65 de octeți)', s == 200 and len(r.get('key', '')) == 87, r)
s, tok3 = api('auth/code', {'code': codes[1].decode()})
s, r = api('push/subscribe', {'endpoint': 'https://atacator.example.com/x', 'keys': {}}, tok3.get('token'))
check('push: abonament către un server străin refuzat', s == 400)
s, r = api('cron&key=gresit')
check('cron: cheie greșită refuzată', s == 403)
s, html, _ = req('/admin/index.php?p=notificari')
m = re.search(rb'r=cron&amp;key=([a-f0-9]{24})', html)
check('panou: comanda pentru Cron Jobs', s == 200 and m is not None)
if m:
    s, r = api('cron&key=' + m.group(1).decode())
    check('cron: rulează cu cheia corectă', s == 200 and 'azi' in r and 'trimise' in r, r)
s, body, _ = req('/storage/vapid.php')
check('cheia privată nu se vede din browser', b'private' not in body)

failed = [n for n, ok in results if not ok]
print(f'\n{len(results) - len(failed)}/{len(results)} verificări trecute.')
sys.exit(1 if failed else 0)
