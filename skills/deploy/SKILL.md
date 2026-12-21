---
name: deploy
description: Publicarea unei aplicații pe serverul Cult prin GitHub Actions și FTPS - baza de date în cPanel, cont FTP, secretele GitHub, prima instalare, actualizări și probleme frecvente. Folosește-l când o aplicație e gata de publicat, când utilizatorul întreabă „cum o pun pe server”, „deploy-ul a eșuat”, „aplicația dă eroare pe server”.
---

# Publicarea pe serverul Cult

Serverul nu are SSH, așa că publicarea merge așa: push pe `main` → GitHub Actions verifică sintaxa cu PHP 8.1 → generează `config.php` din secrete → urcă `public/` prin FTPS în folderul aplicației.

**Parolele nu trec prin tine.** Utilizatorul le introduce direct în cPanel și în GitHub. Tu îi spui exact unde și ce nume să folosească.

## Ce există deja (configurat în decembrie 2026)

Infrastructura comună tuturor aplicațiilor e gata. **Nu o crea din nou.**

- baza de date `cultrelp_aicult`, cu utilizatorul `cultrelp_aicult` (toate aplicațiile o folosesc, fiecare cu prefixul ei de tabele);
- contul FTP `deploy@cultresearch.ro` pe `ftp.cultresearch.ro`, cu rădăcina în `public_html/aicult` (vede doar aplicațiile);
- prima aplicație publicată: `jurnal-sarbatori`, la `https://cultresearch.ro/aicult/sarbatori/`.

## O aplicație nouă: ce faci tu și ce face utilizatorul

1. **Tu**, în `.github/workflows/deploy.yml` al aplicației, la `env:`, completezi `TABLE_PREFIX` (de exemplu `jurnal_`) și `SERVER_DIR` (de exemplu `/jurnal/`, relativ la rădăcina contului FTP, cu `/` la final). Restul valorilor sunt deja cele bune. Nu sunt secrete, așa că pot sta în fișier.
2. **Utilizatorul** adaugă în GitHub (repository → Settings → Secrets and variables → Actions → New repository secret) **4 secrete**:

| Secret | Valoare |
|---|---|
| `FTP_PASSWORD` | parola contului `deploy@cultresearch.ro` (aceeași pentru toate aplicațiile) |
| `DB_PASSWORD` | parola utilizatorului `cultrelp_aicult` (aceeași pentru toate aplicațiile) |
| `ADMIN_PASSWORD` | parola panoului acestei aplicații |
| `APP_SECRET` | minimum 16 caractere aleatorii, unic pentru aplicație; **nu se mai schimbă** după lansare (ar invalida codurile participanților) |

   Opțional: `ANTHROPIC_API_KEY`, dacă aplicația folosește AI.

   Din sesiunea Claude **nu se pot seta secrete sau variabile GitHub**: proxy-ul blochează API-ul Actions pentru secrete. Nu încerca, dă-i direct lista. Pentru `APP_SECRET`, recomandă Password Generator din cPanel, la lungime maximă, ori 4–5 cuvinte la întâmplare legate prin cratime.

3. Până nu există toate cele 4 secrete, workflow-ul se termină cu succes, fără să publice nimic, și lasă o notă: deci nu produce erori.

## Publicarea

Push pe `main`. Urmărește rularea cu `gh run list -R <repo>` și `gh run view <id> --log-failed`. Comenzile de citire merg prin proxy.

Dacă urcarea FTP dă „Timeout when trying to open data connection”, e o problemă trecătoare a serverului: workflow-ul reîncearcă singur o dată. Dacă eșuează și a doua oară, un commit gol (`git commit --allow-empty`) pornește din nou publicarea.

## După prima publicare

1. Utilizatorul deschide `https://cultresearch.ro/aicult/<slug>/admin/`, intră cu `ADMIN_PASSWORD` și apasă „Aplică migrațiile”.
2. Pe pagina „Bază de date” totul trebuie să fie verde.
3. Verifică cu WebFetch (din terminal, cultresearch.ro nu e accesibil) că `…/api/index.php?r=config` întoarce configurația și că `…/config.php`, `…/lib/db.php` și `…/migrations/001_init.sql` dau eroare de acces (4xx). Verificat pe 21 decembrie 2026: `.htaccess` e respectat pe acest server.
4. Generează un cod de test, parcurge aplicația pe telefon, apoi șterge participantul de test din panou.
5. Dacă aplicația are notificări push (`reminder.push`): utilizatorul copiază comanda din panou, pagina „Notificări”, în cPanel → **Cron Jobs**, cu frecvența „Once Per Hour”. Un singur Cron Job pentru fiecare aplicație. Apoi pornește notificările pe telefonul lui și apasă „Trimite testul” în panou.

## Actualizări

Orice push pe `main` publică din nou. Dacă ai adăugat migrații, rulează-le din panou imediat după. Dacă ai schimbat interfața, crește `VERSIUNE` în `sw.js`.

## Probleme frecvente

| Simptom | Cauză probabilă |
|---|---|
| Workflow-ul cade la „Generează config.php” | un secret e prea scurt sau greșit: mesajul spune care |
| Cade la FTP, cu „timeout” sau „certificate” | serverul FTP greșit sau FTPS indisponibil: încearcă `protocol: ftp` doar ca test și spune-i utilizatorului că parola circulă necriptat |
| Pagina albă sau „A apărut o eroare pe server” | vezi `error_log` din folderul aplicației (File Manager) sau „Errors” în cPanel |
| `?` în loc de ș/ț | o tabelă creată fără utf8mb4 sau o conexiune fără `set_charset` |
| Redirecționare la infinit | site-ul e în spatele unui proxy (Cloudflare): `.htaccess` nu vede HTTPS; scoate regula de redirect și lasă proxy-ul să forțeze HTTPS |
| Upload-ul fotografiilor eșuează | `upload_max_filesize` mic pe server (vezi „Select PHP Version” → Options); fotografiile micșorate au de obicei sub 500 KB |
| Pe telefon apare versiunea veche | `VERSIUNE` din `sw.js` nu a fost crescută |
