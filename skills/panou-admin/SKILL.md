---
name: panou-admin
description: Panoul cercetătorului din aplicațiile Cult - participanți, coduri, înregistrări, export CSV și SPSS, extinderi (grafice, filtre, codare, agregări). Folosește-l când utilizatorul vrea să vadă sau să exporte datele colectate, cere o pagină nouă în panou, întreabă „cum văd ce au trimis participanții”, „exportul în SPSS”, „vreau un grafic cu…”.
---

# Panoul de administrare

Se află la `<adresa aplicației>/admin/` și se intră cu parola din secretul `ADMIN_PASSWORD`. Sesiunea expiră după 8 ore de inactivitate. Toate formularele au protecție CSRF, iar intrarea are limită de încercări.

## Paginile existente

| Pagina | Ce face |
|---|---|
| Prezentare | participanți, acorduri active, activi în ultimele 7 zile, înregistrări pe tipuri, activitatea pe 14 zile |
| Participanți | generează coduri (afișate o singură dată, descărcabile CSV, cu grup opțional), listă cu acord și activitate, ștergerea datelor unui participant |
| Înregistrări | ultimele 200 pe fiecare tip, cu fotografiile ca miniaturi |
| Export | CSV pe tip (UTF-8 cu BOM, ora României) + sintaxă SPSS cu etichete de variabile și valori; JSON complet |
| Bază de date | migrații de aplicat, verificarea `app.config.json`, verificarea folderului de fotografii |
| Jurnal admin | exporturi, ștergeri, coduri generate |

## Formatul exportului

- un rând pentru fiecare înregistrare; coloanele fixe `id, participant, grup, data_ora, primit_la`;
- `choice` cu valori întregi și `scale`: numerice, cu etichete de valori în SPSS;
- `multi`: o variabilă 0/1 pentru fiecare opțiune (`camp_optiune`);
- `photo`: numărul de fotografii (fotografiile se văd în panou);
- `datetime`: text `YYYY-MM-DD HH:MM`, în ora României.

Sintaxa SPSS a fost verificată cu PSPP: se citește fără erori, iar etichetele se aplică. Utilizatorul schimbă doar linia `CD` cu folderul lui.

## Extinderi frecvente

Toate merg în `admin/index.php`, ca un `case` nou în `switch ($page)`, cu link în `layout()`:

- **Filtru pe grup sau pe interval de date** în Înregistrări și Export: parametri GET validați, adăugați în `WHERE`.
- **Grafice:** fără biblioteci externe și fără stiluri inline (CSP). Folosește `<meter>` sau `<progress>`, ori SVG generat în PHP. Pentru grafice complexe, fă un dashboard separat (skill `arhitectura`).
- **Agregări pentru un model teoretic** (scoruri pe dimensiuni, medii pe grupuri): calculează în SQL sau PHP, afișează tabel. Verifică cifrele, o dată, față de același calcul făcut în Python pe export.
- **Mai mulți cercetători:** tabel `admins` (migrație nouă) cu email și `password_hash`, intrare cu email + parolă și jurnal cu numele celui care a exportat.
- **Ștergere în masă la finalul studiului:** pagină cu confirmare scrisă („șterge tot”), care apelează `delete_user_data()` pentru fiecare participant.

## Reguli

- Orice acțiune care modifică date se face prin POST, cu `csrf()` în formular. Orice ștergere cere confirmare explicită.
- Orice export sau ștergere trece prin `admin_log()`.
- Tot ce vine din baza de date se afișează prin `h()`.
- Panoul nu se leagă din aplicația participanților și are `noindex`.

## Pagina „Analiză” (fără AI)

În panou, „Analiză” are cinci vederi, toate doar cu participanții care au acord activ:
- **Completare**: participanți × zilele perioadei, cu numărul de înregistrări pe zi și pe tipuri; galben = fără nimic de 2 zile.
- **Pe ocazii și răspunsuri**: distribuția fiecărei întrebări cu variante; un clic pe un răspuns (de exemplu „Crăciunul”) filtrează toate celelalte întrebări doar pe acele înregistrări.
- **Fotografii**: galeria, cu participantul, data, ocazia și descrierea.
- **Texte**: toate răspunsurile scrise, pe întrebări, cu cuvintele care se repetă.
- **Un participant**: cronologia lui, zi cu zi.
- **Exportul de texte** (CSV, un rând pe răspuns: participant, dată, oră, tip, ocazie, moment, întrebare, text) se importă în NVivo, MAXQDA sau Atlas.ti. Analiza cu AI se face pe export, în afara aplicației.

## Toate datele într-un singur fișier Excel

La Export, „Toate datele, un singur fișier Excel” descarcă un .xlsx (fără biblioteci externe) cu o foaie „Participanți” (răspunsurile tipurilor `setup` și câte înregistrări are fiecare), câte o foaie pe capitol (cu etichete, nu coduri; scalele rămân numere) și o foaie „Texte”, un rând pe răspuns scris. Doar participanții cu acord activ.

## Codurile participanților

Codurile se păstrează de două ori: ca amprentă (pentru intrare) și criptate cu o cheie derivată din `app_secret` (migrarea 003), ca administratorul să le vadă oricând la „Participanți”. Fiecare cod are o stare: Liber, Dat (marcat de mână când îl trimiți) sau A intrat (automat, după prima intrare). Codurile libere se pot descărca în CSV; cele nefolosite se pot șterge. Codurile generate înainte de migrarea 003 nu se mai pot afișa.
