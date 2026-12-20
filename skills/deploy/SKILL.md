---
name: deploy
description: Publicarea unei aplicații pe serverul Cult prin GitHub Actions și FTPS - baza de date în cPanel, cont FTP, secretele GitHub, prima instalare, actualizări și probleme frecvente. Folosește-l când o aplicație e gata de publicat, când utilizatorul întreabă „cum o pun pe server”, „deploy-ul a eșuat”, „aplicația dă eroare pe server”.
---

# Publicarea pe serverul Cult

Serverul nu are SSH, așa că publicarea merge așa: push pe `main` → GitHub Actions verifică sintaxa cu PHP 8.1 → generează `config.php` din secrete → urcă `public/` prin FTPS în folderul aplicației.

**Parolele nu trec prin tine.** Utilizatorul le introduce direct în cPanel și în GitHub. Tu îi spui exact unde și ce nume să folosească.

## Prima publicare: pașii utilizatorului

Dă-i lista aceasta, completată cu slug-ul și prefixul aplicației.

### 1. În cPanel

1. **Baza de date** (o singură dată, pentru toate aplicațiile): „Manage My Databases” → creează baza (de exemplu `cultrelp_aicult`) și un utilizator cu parolă generată. Adaugă utilizatorul la bază cu „ALL PRIVILEGES”. Dacă baza există deja, se refolosește, cu prefix diferit pentru fiecare aplicație.
2. **Folderul:** în File Manager, creează `public_html/aicult/<slug>/`.
3. **Cont FTP** dedicat aplicațiilor: „FTP Accounts” → utilizator nou, cu directorul `public_html/aicult`. Contul vede doar acel folder, deci pentru fiecare aplicație `SERVER_DIR` devine `/<slug>/`. Notează serverul FTP afișat de cPanel (de regulă `ftp.cultresearch.ro`).
4. **Emailul** (doar dacă aplicația folosește intrarea cu email): în „Email Deliverability”, verifică că SPF și DKIM sunt valide pentru `cultresearch.ro`. Altfel, codurile ajung în spam.

### 2. În GitHub (repository-ul aplicației → Settings → Secrets and variables → Actions)

**Secrets:**

| Nume | Valoare |
|---|---|
| `FTP_SERVER` | serverul FTP din cPanel |
| `FTP_USERNAME`, `FTP_PASSWORD` | contul FTP de mai sus |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD` | baza de date de mai sus |
| `APP_SECRET` | un șir aleatoriu de minimum 32 de caractere; **nu se mai schimbă** după lansare (ar invalida codurile participanților) |
| `ADMIN_PASSWORD` | parola panoului, lungă |
| `ANTHROPIC_API_KEY` | doar dacă aplicația folosește AI |

**Variables:**

| Nume | Exemplu |
|---|---|
| `TABLE_PREFIX` | `jurnal_` (litere mici, unic pentru fiecare aplicație) |
| `SERVER_DIR` | `/jurnal/` (relativ la folderul contului FTP; trebuie să se termine cu `/`) |
| `MAIL_FROM` | `no-reply@cultresearch.ro` (opțional) |
| `AI_MODEL` | opțional |

Pentru `APP_SECRET`, generează tu un șir cu `openssl rand -hex 32` și spune-i să-l copieze o singură dată. Sau, mai bine, lasă-l să-l genereze singur, cu un generator de parole.

### 3. Publicarea

Push pe `main` (sau Actions → „Deploy pe serverul Cult” → Run workflow). Urmărește rularea cu `gh run watch` sau din pagina Actions.

### 4. După prima publicare

1. Deschide `https://cultresearch.ro/aicult/<slug>/admin/`, intră și apasă „Aplică migrațiile”.
2. Pe pagina „Bază de date”, verifică că totul e verde.
3. Verifică în browser că aceste adrese dau **403 Forbidden**: `…/<slug>/config.php`, `…/<slug>/lib/db.php`, `…/<slug>/storage/`, `…/<slug>/migrations/001_init.sql`. Dacă vreuna se deschide, oprește-te: `.htaccess` nu e respectat și datele nu sunt protejate.
4. Generează un cod de test, parcurge aplicația pe telefon, apoi șterge participantul de test din panou.

## Actualizări

Orice push pe `main` publică din nou. Până când `SERVER_DIR` și `TABLE_PREFIX` sunt setate ca variabile, workflow-ul e sărit, fără erori. Dacă ai adăugat migrații, rulează-le din panou imediat după. Dacă ai schimbat interfața, crește `VERSIUNE` în `sw.js`.

## Probleme frecvente

| Simptom | Cauză probabilă |
|---|---|
| Workflow-ul cade la „Generează config.php” | lipsește un secret sau o variabilă: mesajul spune care |
| Cade la FTP, cu „timeout” sau „certificate” | serverul FTP greșit sau FTPS indisponibil: încearcă `protocol: ftp` doar ca test și spune-i utilizatorului că parola circulă necriptat |
| Pagina albă sau „A apărut o eroare pe server” | vezi `error_log` din folderul aplicației (File Manager) sau „Errors” în cPanel |
| `?` în loc de ș/ț | o tabelă creată fără utf8mb4 sau o conexiune fără `set_charset` |
| Redirecționare la infinit | site-ul e în spatele unui proxy (Cloudflare): `.htaccess` nu vede HTTPS; scoate regula de redirect și lasă proxy-ul să forțeze HTTPS |
| Upload-ul fotografiilor eșuează | `upload_max_filesize` mic pe server (vezi „Select PHP Version” → Options); fotografiile micșorate au de obicei sub 500 KB |
| Pe telefon apare versiunea veche | `VERSIUNE` din `sw.js` nu a fost crescută |
