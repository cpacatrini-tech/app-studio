---
name: cerinte
description: Clarifică cerința unei aplicații înainte de construcție și produce fișa aplicației. Folosește-l la începutul oricărei aplicații noi, când cerința e vagă („o aplicație pentru studiul meu”, „ceva pentru antrenament”), sau când utilizatorul întreabă „ce trebuie să știi ca s-o faci?”.
---

# Cerința și fișa aplicației

Scopul e o fișă scurtă pe care utilizatorul o poate confirma sau corecta în două minute. Nu e un caiet de sarcini.

## Ce trebuie aflat

Răspunsurile vin întâi din ce a spus deja utilizatorul, din fișierele atașate și din aplicațiile lui anterioare de pe GitHub (`cpacatrini-tech`). Întreabă doar ce lipsește, cu `AskUserQuestion` dacă e disponibil (maximum 4 întrebări, fiecare cu variante de răspuns).

1. **Cine o folosește?** Doar utilizatorul, participanți recrutați, clienți, colegi? Câți? Pe ce dispozitiv?
2. **Ce face un utilizator în ea, concret?** Primele 3 acțiuni, în ordine („deschide, notează masa, face o poză la bon”).
3. **Ce date rezultă?** Ce câmpuri, cât de des, cât timp. Ce se face apoi cu ele: analiză statistică, codare calitativă, un dashboard, decizii personale?
4. **Ce e obligatoriu din prima zi** și ce poate veni mai târziu?
5. **Restricții:** termen, buget pentru API-ul Claude, aviz de etică, cerințe ale unui client.

## Semnale de urmărit

- **„Și să vadă și…”, „și să poată și…”** Aplicația crește prea mult. Propune o primă versiune mică și notează restul ca etape următoare.
- **Date sensibile** (sănătate, alimentație legată de boli, emoții, copii): marchează-le pentru skill-ul `date-si-consimtamant`.
- **„Ca aplicația X”**: întreabă ce anume din X contează. Nu copia aplicația întreagă.
- **O aplicație anterioară a utilizatorului face deja o parte** (de exemplu `Antrenament-acasa`): refolosește logica, dar mut-o pe stack-ul Cult dacă trebuie să colecteze date pe server.

## Fișa aplicației

```
Aplicația: <nume> (slug: <slug>)
Pentru cine: <cine, câți, pe ce dispozitiv>
Ce face utilizatorul: <2–4 pași>
Date colectate: <tipuri de înregistrări și câmpurile principale>
Ce se face cu datele: <analiză / export / dashboard / decizie>
Intrare: cod de participant | email
AI: nu | da, pentru <ce anume>
Prima versiune include: <listă scurtă>
Mai târziu: <listă scurtă>
Deschis: <întrebări rămase, dacă există>
```

Prezintă fișa și cere confirmarea. După confirmare, salvează fișa în repository-ul aplicației, ca `docs/fisa.md`.
