---
name: verificare
description: Verificarea unei aplicații înainte de publicare și după fiecare schimbare importantă - teste automate, test pe telefon, verificare independentă de utilizare și de securitate. Folosește-l înainte de orice deploy al unei aplicații noi, după schimbări în API, export sau ștergere, și când utilizatorul întreabă „e gata?”, „merge?”, „e sigur?”.
---

# Verificarea

O aplicație e gata când toate punctele de mai jos sunt bifate. Spune-i utilizatorului ce ai verificat și ce nu.

## 1. Teste automate (obligatoriu)

- Toate fișierele PHP trec `php -l`, iar codul nu folosește funcții din PHP 8.2+.
- `python3 tests/smoke_test.py` trece integral, pe o bază MariaDB pornită cu `--character-set-server=latin1`, ca pe server.
- Pentru fiecare rută nouă: un test pentru cazul bun, unul pentru date invalide și unul pentru **alt utilizator** (nu trebuie să vadă sau să modifice datele altcuiva).
- Dacă ai atins exportul: deschide CSV-ul și rulează sintaxa SPSS cu PSPP (`apt-get install pspp`, apoi `pspp fisier.sps`). Fără erori, cu etichetele aplicate.

## 2. Pe telefon (obligatoriu)

Playwright, 390×844, `is_mobile=True`, `has_touch=True`:
- intrare → consimțământ → fiecare tip de înregistrare, completat întâi greșit, apoi corect → ecranul principal;
- o înregistrare fără internet (`context.set_offline(True)`), apoi reconectare: coada se golește;
- „Datele mele”: descărcare și ștergere;
- zero erori în consolă.

Uită-te la capturi (nu doar la teste): nimic nu iese din ecran, nimic nu se suprapune, diacriticele se văd.

## 3. Verificare independentă (aplicații noi și schimbări mari)

Lansează în paralel doi agenți. Niciunul n-a văzut construcția:
- **`utilizator-test`**: primește adresa locală, un cod și fișa aplicației. Folosește aplicația ca un participant real și raportează ce e neclar, greu sau stricat.
- **`auditor-securitate`**: primește calea către codul aplicației. Caută acces la datele altcuiva, scurgeri de date personale, injecții și secrete expuse.

Corectează ce găsesc. Ce nu corectezi îi spui utilizatorului, cu motivul.

## 4. După publicare (obligatoriu)

Pașii din skill-ul `deploy` → „După prima publicare”, mai ales verificarea că `config.php`, `lib/`, `storage/` și `migrations/` dau 403.

## Ce spui la final

Un paragraf scurt: ce a trecut, ce a găsit verificarea independentă și cum a fost rezolvat, plus ce a rămas neverificat. De exemplu: emailul nu a putut fi testat local; comportamentul pe iPhone a fost verificat doar în emulare.
