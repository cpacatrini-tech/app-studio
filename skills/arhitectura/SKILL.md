---
name: arhitectura
description: Alege arhitectura unei aplicații pe stack-ul Cult - ce rezolvă configurația șablonului, ce cere cod nou, unde rulează analiza și vizualizarea, când merită AI. Folosește-l după fișa aplicației, când utilizatorul întreabă „cum o construim”, „ce variantă alegem”, „merge pe serverul Cult?”, sau când o cerință nu se potrivește evident șablonului.
---

# Arhitectura

## Tiparele

| Tipar | Exemple | Cum se construiește |
|---|---|---|
| **Colectare** | jurnal alimentar, jurnal de cumpărături, studiu de tip diary, formular de feedback | șablonul aproape neschimbat: un `app.config.json` cu tipurile de înregistrări |
| **Unealtă personală cu date pe server** | antrenament, nutriție, obiceiuri | șablonul plus ecrane și logică proprii în `app.js`; datele utilizatorului ca înregistrări |
| **Analiză** | codarea înregistrărilor, scoruri, segmentare, comparații între grupuri | depinde de mărime (vezi mai jos) |
| **Vizualizare / dashboard** | rezultate pentru client, monitorizarea unui studiu în desfășurare | pagină statică pe serverul Cult care citește un endpoint de agregare, sau artefact Claude de tip dashboard |
| **AI în aplicație** | feedback la o înregistrare, rezumat, clasificare, asistent | ruta `ai` din șablon sau o rută dedicată (skill `ai-in-aplicatie`) |

Multe aplicații combină două tipare: de exemplu, colectare plus un dashboard pentru cercetător.

## Unde rulează analiza

Serverul Cult rulează doar PHP, în cereri scurte. De aici trei variante:

1. **Agregări simple** (numărători, medii, distribuții pe grupuri): rută nouă de API, în PHP + SQL, protejată ca panoul de administrare. Bună pentru dashboarduri care se actualizează singure.
2. **Analiză statistică** (scoruri compuse, alpha Cronbach, K-means, regresii): exportul CSV + sintaxa SPSS, analizate în SPSS sau în Python în sesiunea Claude. Rezultatele (de exemplu centroizii unei segmentări) se pot pune înapoi în aplicație, ca fișier JSON citit de PHP.
3. **Codare calitativă cu AI** a textelor din înregistrări: un script care rulează în sesiunea Claude pe export, nu pe server. Rezultatul codării se importă înapoi. Validarea umană pe un eșantion e obligatorie (skill `ai-in-aplicatie`).

Streamlit, Flask, Node sau R nu rulează pe acest server. Dacă o aplicație chiar are nevoie de așa ceva, spune-o deschis și propune: un artefact Claude, o pagină statică, sau găzduire separată, cu costul și riscurile ei.

## Dashboarduri

- **Pentru public sau client, cu date agregate:** pagină statică în `public/` (sau aplicație separată), cu un endpoint care întoarce doar agregate. Niciodată înregistrări individuale. Aplică un prag minim pe celulă (de exemplu, nimic afișat sub 5 răspunsuri), ca nimeni să nu poată fi identificat.
- **Pentru cercetător:** extinde panoul de administrare (skill `panou-admin`).
- **Raport punctual:** artefact Claude din export, cu numerele calculate în cod.

## Decizii de luat explicit

Spune-le utilizatorului într-o propoziție fiecare, ca să le poată contesta:

- intrarea: cod sau email;
- cu sau fără lucru offline (șablonul îl are; pentru unelte în timp real nu e necesar);
- cu sau fără fotografii (cresc spațiul pe server și sensibilitatea datelor);
- AI: da/nu, pe ce date, cu ce cost estimat pe lună;
- o bază de date comună cu prefix sau o bază separată (comună, implicit).

## Când chemi agentul `arhitect`

Când există cel puțin două variante rezonabile cu costuri diferite. De exemplu: o aplicație de analiză care ar putea fi dashboard pe server sau raport periodic, sau o funcție AI care ar putea rula la fiecare înregistrare sau o dată pe săptămână, pe export. Dă-i fișa aplicației și cere 2–3 variante cu compromisuri.
