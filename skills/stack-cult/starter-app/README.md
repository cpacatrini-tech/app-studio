# Aplicație Cult Research

Pornită din șablonul `app-studio`. Se publică automat la `https://cultresearch.ro/aicult/<slug>/` la fiecare push pe `main`.

- **Aplicația:** `https://cultresearch.ro/aicult/<slug>/`
- **Panoul de administrare:** `https://cultresearch.ro/aicult/<slug>/admin/`
- **Ce colectează și cum:** `public/app.config.json`
- **Fișa aplicației:** `docs/fisa.md`

## Configurare (o singură dată)

În GitHub → Settings → Secrets and variables → Actions:

- **Secrets:** `FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `APP_SECRET`, `ADMIN_PASSWORD`, opțional `ANTHROPIC_API_KEY`;
- **Variables:** `TABLE_PREFIX`, `SERVER_DIR`, opțional `MAIL_FROM` și `AI_MODEL`.

După prima publicare: intră în panou → „Bază de date” → „Aplică migrațiile”.

## Testare locală

```bash
(cd public && php -S 127.0.0.1:8099)
python3 tests/smoke_test.py http://127.0.0.1:8099 <parola-admin-de-test>
```

E nevoie de un `public/config.php` local, care nu intră în git. Pașii completi sunt în skill-ul `stack-cult` din pluginul `app-studio`.
