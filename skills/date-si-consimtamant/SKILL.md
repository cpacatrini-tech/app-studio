---
name: date-si-consimtamant
description: Date personale, GDPR și consimțământ pentru aplicațiile care colectează date de la utilizatori - ce se colectează, textul de informare, păstrare, anonimizare, drepturile participanților, fotografii. Folosește-l înainte de a construi orice aplicație care colectează date de la alte persoane, când utilizatorul întreabă de GDPR, acord, etică sau anonimizare, sau când se adaugă un câmp sensibil.
---

# Date personale și consimțământ

Nu ești jurist. Prezintă aceste reguli ca practică bună, nu ca aviz juridic. Pentru studii academice, avizul comisiei de etică a universității are întâietate.

## Ce face deja șablonul

- **Intrare cu cod de participant**, fără email: în baza de date nu apare numele nimănui. Codul în clar nu se stochează (doar un hash), iar cercetătorul vede doar pseudonimul (P0012).
- **Consimțământ versionat:** fără acord la versiunea curentă, API-ul refuză orice înregistrare. Se păstrează data acordului și a retragerii.
- **Participantul își descarcă datele** (JSON) și **le șterge definitiv** din „Datele mele”: înregistrări, fotografii, sesiuni.
- **Exportul cuprinde doar participanții cu acord activ.** Cine își retrage acordul iese din export.
- **Fotografiile se recodează în telefon:** dispar datele EXIF, inclusiv locația GPS. Pe server stau într-un folder blocat din browser.
- **Jurnalul de administrare** notează exporturile, ștergerile și codurile generate.
- **IP-urile nu se stochează în clar:** limitarea de cereri folosește un hash.
- **Notificările push nu conțin date**: pe server se păstrează doar adresa de abonament a browserului (Google, Apple, Mozilla), care se șterge la ștergerea contului sau când expiră. Mementoul pleacă doar celor care l-au cerut, o dată pe zi.
- **Dictarea (`voice`) nu stochează sunet**, doar textul corectat de participant. Transcrierea trece însă prin serviciul de dictare al telefonului (Google sau Apple): menționează asta în textul de informare.

## Ce decizi pentru fiecare aplicație

1. **Minimizare.** Pentru fiecare câmp: ce analiză îl folosește? Dacă niciuna, scoate-l. Fără vârstă exactă dacă ajunge grupa de vârstă, fără localitate dacă ajunge mediul (urban/rural).
2. **Date sensibile** (GDPR art. 9: sănătate, inclusiv diete medicale și tulburări de alimentație, origine etnică, religie, viață sexuală): cer consimțământ explicit, menționat ca atare în text. Dacă aplicația nu are nevoie de ele, nu le cere, nici în câmpuri text libere (adaugă o notă de tipul „nu scrie aici date despre sănătate”).
3. **Fotografii.** Spune în textul de informare ce să nu apară în ele: fețe, alte persoane, documente, numere de card. La bonuri fiscale, numele magazinului și produsele sunt utile, dar uneori apar și numele casierului sau ultimele cifre ale cardului: avertizează.
4. **Păstrare.** Cât timp stau datele pe server după încheierea colectării? Recomandare pentru cercetare: exportul se mută în arhiva studiului, iar datele de pe server se șterg la final (din panou, participant cu participant, sau cu o rută de ștergere în masă adăugată atunci).
5. **Cine vede datele.** Cine are parola panoului? Dacă sunt mai mulți cercetători, fiecare cu parola lui e mai bine decât o parolă comună (necesită extinderea panoului).
6. **Minori.** Sub 16 ani, consimțământul trebuie dat de părinte. Dacă aplicația poate ajunge la minori, ridică problema înainte de construcție.

## Textul de informare (`consent.text`)

Scurt, în limbaj obișnuit, în ordinea în care oamenii se întreabă:

1. cine face studiul și de ce (o frază);
2. ce vei face în aplicație și cât durează;
3. ce date se colectează (inclusiv fotografii, dacă e cazul) și ce nu;
4. unde stau datele (serverul Cult Research din România), cine le vede, cât timp se păstrează;
5. cum apar în rezultate (agregat, sub pseudonim);
6. că poți retrage acordul și șterge datele oricând, din „Datele mele”;
7. contact pentru întrebări (și responsabilul cu protecția datelor, dacă există).

Dacă textul se schimbă pe fond după lansare, crește `consent.version`: toți participanții vor fi rugați să accepte din nou.

## Semnale de oprire

Oprește-te și întreabă utilizatorul înainte de a continua dacă aplicația:
- colectează date despre persoane care nu și-au dat acordul (de exemplu, fotografii cu alte persoane, sau date despre membrii familiei);
- urmărește locația, contactele sau activitatea din alte aplicații;
- trimite date personale către un serviciu terț (inclusiv către Claude API: vezi `ai-in-aplicatie`);
- vizează minori.
