---
name: stack-cult
description: Stack-ul tehnic standard pentru aplicațiile găzduite pe serverul Cult Research (cPanel, PHP 8.1, MariaDB) și șablonul de pornire. Folosește-l când pornești o aplicație nouă, când scrii cod de backend pentru serverul Cult, când ceva merge local dar nu pe server, sau când utilizatorul întreabă „ce putem rula pe server”, „ce stack folosim”, „pornește o aplicație din șablon”.
---

# Stack-ul Cult și șablonul de pornire

Aplicațiile se construiesc dintr-un șablon testat (`starter-app/`, în folderul acestui skill), nu de la zero. Fiecare aplicație e un repository separat pe GitHub, iar codul ajunge pe server automat, la fiecare push.

## Serverul: ce există și ce nu

Găzduire partajată la gazduire.ro (server `grem01`, CloudLinux, cPanel 110), constatat în decembrie 2026:

| Există | Nu există / nu e verificat |
|---|---|
| Apache 2.4 cu `.htaccess` | acces SSH (nu apare în cPanel) |
| PHP 8.1.34, cu `mysqli` (mysqlnd), `curl`, `mbstring` | Docker, root, procese care rulează permanent |
| MariaDB 10.6, cu setul de caractere implicit **latin1** | Node.js / Python ca server (neverificat) |
| `sendmail` pentru `mail()` | Composer pe server |
| phpMyAdmin, File Manager, FTP | GD, `fileinfo`, `intl` (neverificate: nu te baza pe ele) |

Aplicațiile se publică la `https://cultresearch.ro/aicult/<slug>/`.

**Consecințe pentru cod.** Încălcarea oricăreia strică aplicația doar pe server:

1. **Doar PHP 8.1.** Nu folosi `json_validate()`, clase `readonly`, tipuri DNF, constante tipate în clase, `#[\Override]` sau `Random\Randomizer`. Testează sintaxa cu PHP 8.1 (workflow-ul de deploy o face oricum).
2. **utf8mb4 peste tot.** Fiecare `CREATE TABLE` are `DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`, iar conexiunea face `set_charset('utf8mb4')`. Altfel, ș și ț devin `?`.
3. **Fără rescrieri de URL pentru rute.** API-ul primește ruta în `?r=`, deci nu depinde de `mod_rewrite`.
4. **Fără antetul `Authorization`.** Pe găzduirea partajată e adesea eliminat. Sesiunea merge în `X-Session-Token`.
5. **Fără dependențe Composer.** Ar trebui urcate cu tot cu `vendor/`. Scrie direct cu funcțiile standard PHP, ca în șablon.
6. **Fără procese de fundal.** Totul se întâmplă într-o cerere HTTP. Pentru sarcini programate (de exemplu memento-uri), întreabă utilizatorul dacă are „Cron Jobs” în cPanel, înainte să le proiectezi.
7. **Streamlit, Flask sau Node nu rulează pe acest server.** Aplicațiile de analiză sunt pagini statice care citesc API-ul, sau se găzduiesc separat (vezi skill-ul `arhitectura`).

## Ce conține șablonul

```
starter-app/
├── public/                    ← tot ce se urcă pe server
│   ├── index.html, assets/    ← interfața PWA (JS simplu, fără build)
│   ├── app.config.json        ← definiția aplicației (vezi referinta-app-config.md)
│   ├── api/index.php          ← API JSON
│   ├── admin/                 ← panoul cercetătorului: participanți, înregistrări, export CSV + SPSS
│   ├── lib/                   ← bootstrap, db, auth, validare, ștergeri, AI
│   ├── migrations/            ← SQL cu {P} = prefixul tabelelor
│   ├── storage/               ← fotografiile (blocat din browser prin .htaccess)
│   ├── manifest.webmanifest, sw.js
│   └── .htaccess              ← HTTPS obligatoriu, fișiere protejate, antete de securitate
├── scripts/make-config.php    ← scrie config.php din GitHub Secrets, la deploy
├── tests/smoke_test.py        ← 48 de verificări ale fluxului complet
└── .github/workflows/deploy.yml
```

Ce oferă deja, fără cod în plus: intrare cu cod de participant sau email, consimțământ versionat, formulare generate din configurație (10 tipuri de câmpuri, întrebări condiționate, dictare cu păstrarea doar a textului), perioada studiului cu ziua curentă pe ecranul principal, memento zilnic în calendarul telefonului și prin notificări push (cu Cron Jobs), profilul participantului, temă proprie pe aplicație (`assets/theme.css`, `theme.js`), fotografii micșorate în telefon (fără date EXIF/GPS), lucru fără internet cu sincronizare ulterioară, ștergere și export de către participant, panou cu export CSV (UTF-8 cu BOM) și sintaxă SPSS cu etichete, jurnal al acțiunilor de administrare și, opțional, întrebări către Claude.

## Pornirea unei aplicații noi

1. **Repository.** Utilizatorul creează pe `cpacatrini-tech` un repository gol, cu numele aplicației (litere mici, cratime). Atașează-l cu `add_repo` (acces push) și clonează-l.
2. **Copiază șablonul** în rădăcina repository-ului: `cp -r <folderul skill-ului>/starter-app/. <repo>/`. Include `.github/` și `.gitignore`.
3. **Personalizează:**
   - `public/app.config.json`: textele, consimțământul și tipurile de înregistrări, după referință;
   - `public/manifest.webmanifest`: `name` și `short_name`;
   - `public/index.html`: `<title>`;
   - `public/assets/app.css`: variabilele de culoare din `:root`;
   - iconițele din `public/assets/`.
4. **Logică în plus**, doar dacă aplicația are nevoie de ceva ce configurația nu acoperă (calcule, recomandări, ecrane speciale):
   - rute noi în `api/index.php`, cu `require_user()` și `require_consent()`;
   - tabele noi într-o migrație nouă (`002_...sql`);
   - ecrane noi în `app.js`.
   Nu modifica tabelele existente în migrațiile vechi: adaugă o migrație nouă.
5. **Testează local** (secțiunea următoare).
6. **Deploy**: urmează skill-ul `deploy`.

## Testarea locală (în sesiunea Claude)

```bash
apt-get install -y php-cli php-mysql php-mbstring php-curl mariadb-server   # dacă lipsesc
mkdir -p /run/mysqld && (mariadbd --user=root --character-set-server=latin1 &) ; sleep 5   # latin1, ca pe server
mariadb -uroot -e "CREATE DATABASE t; CREATE USER 'u'@'localhost' IDENTIFIED BY 'p'; GRANT ALL ON t.* TO 'u'@'localhost';"
DB_NAME=t DB_USER=u DB_PASSWORD=p TABLE_PREFIX=test_ APP_SECRET=$(openssl rand -hex 32) ADMIN_PASSWORD=admin-test-123 php scripts/make-config.php
sed -i "s#'db_host' => 'localhost'#'db_host' => '127.0.0.1'#" public/config.php
(cd public && php -S 127.0.0.1:8099 &)
python3 tests/smoke_test.py http://127.0.0.1:8099 admin-test-123
```

Pentru logica nouă, adaugă verificări în `tests/smoke_test.py`. Verifică interfața pe telefon cu Playwright (390×844, `is_mobile=True`): ecranele principale, un formular completat greșit și apoi corect, modul fără internet. Fișierul `public/config.php` de test nu intră în git (e în `.gitignore`).

## Bază de date

Toate aplicațiile pot folosi aceeași bază MariaDB, fiecare cu prefixul ei (`TABLE_PREFIX`, de exemplu `jurnal_`). Bazele și utilizatorii din cPanel au prefixul contului (`cultrelp_`). Migrațiile rulează din panou, la pagina „Bază de date”. Pentru inspectare manuală există phpMyAdmin în cPanel.
