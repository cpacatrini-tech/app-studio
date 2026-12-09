---
name: construieste
description: Coordonează construcția unei aplicații de la idee la versiunea publicată pe serverul Cult - aplicații de colectare de date (jurnale, formulare, studii), unelte personale (antrenament, nutriție), aplicații cu AI sau dashboarduri. Folosește-l când utilizatorul cere „construiește o aplicație”, „fă-mi o aplicație pentru…”, „vreau o platformă care…”, „/construieste”, sau descrie o aplicație nouă de la zero.
---

# Construiește o aplicație

Ordinea de mai jos există ca să nu construim lucrul greșit. Fiecare etapă are skill-ul ei. Încarcă-l când ajungi la ea, nu pe toate de la început.

## 1. Cerința (skill `cerinte`)

Află ce problemă rezolvă aplicația, cine o folosește, ce date colectează și ce decizie sau analiză urmează din ele. Întreabă doar ce nu reiese din ce a spus deja utilizatorul (maximum 4 întrebări odată). Încheie cu o **fișă a aplicației**, scurtă, pe care utilizatorul o confirmă.

Nu trece mai departe fără fișa confirmată. E singurul loc în care te oprești și aștepți.

## 2. Arhitectura (skill `arhitectura`, agentul `arhitect`)

Alege tiparul: colectare, unealtă personală, analiză, dashboard sau AI în aplicație. Stabilește ce acoperă configurația șablonului și ce cere cod nou. Pentru aplicațiile cu mai multe variante rezonabile, cere agentului `arhitect` 2–3 variante, cu compromisurile lor, și prezintă-le utilizatorului. Pentru cele simple, decide singur și spune ce ai decis.

## 3. Datele și consimțământul (skill `date-si-consimtamant`)

Înainte de orice cod: ce date personale se colectează, pe ce temei, cât timp se păstrează și cine le vede. Scrie textul de consimțământ. Pentru cercetarea academică, amintește-i utilizatorului de avizul comisiei de etică, dacă studiul îl cere.

## 4. Construcția (skill `stack-cult`, plus `interfata`, `ai-in-aplicatie`, `panou-admin` după caz)

Pornește din șablon. Scrie întâi `app.config.json`, apoi codul suplimentar, doar unde configurația nu ajunge. Lucrează în repository-ul aplicației și fă commit-uri mici, cu mesaje clare.

## 5. Verificarea (skill `verificare`, agenții `utilizator-test` și `auditor-securitate`)

Testele automate, testul pe telefon, apoi doi agenți care n-au văzut construcția: unul folosește aplicația ca un participant real, celălalt caută probleme de securitate și de date personale. Corectează ce găsesc înainte de livrare.

## 6. Publicarea (skill `deploy`)

Setează secretele în GitHub (le introduce utilizatorul, nu tu), fă push pe `main`, rulează migrațiile din panou și verifică adresa publică.

## 7. Predarea

Spune-i utilizatorului, scurt:
- adresa aplicației și a panoului;
- cum generează coduri de participanți;
- cum exportă datele;
- ce a rămas neverificat (de exemplu, primirea emailurilor pe un anumit furnizor).

## Reguli pentru tot fluxul

- **Șablonul înainte de cod nou.** Dacă un câmp nou rezolvă cerința, nu scrie un ecran nou.
- **Secretele nu trec prin chat.** Parole, chei API, date FTP: utilizatorul le pune în GitHub Secrets. Dacă le lipește totuși în conversație, nu le folosi și spune-i să le schimbe.
- **Nimic în producție fără test local.** Migrațiile, exporturile și ștergerile se testează mai întâi pe baza locală.
- **Aplicațiile de cercetare colectează minimul necesar.** Codul de participant e implicit, emailul doar dacă e nevoie. Fără locație, fără contacte, fără date despre dispozitiv.
- **Limba aplicației e româna**, cu diacritice corecte (ș, ț cu virgulă), dacă utilizatorul nu cere altfel.
