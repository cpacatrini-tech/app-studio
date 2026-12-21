---
name: interfata
description: Interfața aplicațiilor Cult pentru telefon - ecrane, formulare, accesibilitate, identitate vizuală, lucru offline și instalare ca aplicație. Folosește-l când construiești sau modifici ecrane, când utilizatorul spune „arată urât”, „e greu de folosit pe telefon”, „schimbă culorile”, sau când adaugi un ecran nou în app.js.
---

# Interfața

Aplicațiile se folosesc pe telefon, adesea cu o mână, în magazin, la masă sau în mers. Fiecare decizie de interfață pornește de aici.

## Principii

- **O singură acțiune principală pe ecran.** Butonul principal e mare, jos sau la final de formular.
- **Ținte de atingere de minimum 44 px.** Opțiunile de tip `choice` sunt rânduri întregi, nu bulinele mici ale browserului.
- **Cât mai puțin de scris.** Alegeri în loc de text liber unde se poate. Textul liber, opțional și scurt. Data și ora se completează singure.
- **Formulare scurte.** Peste 7–8 câmpuri, împarte-le în două tipuri de înregistrare sau fă câmpurile opționale. Un jurnal care durează mai mult de un minut nu mai e completat după prima săptămână.
- **Erorile spun ce e de făcut** („Mai ai de completat: Cu cine erai?”) și marchează câmpul.
- **Româna corectă:** ș și ț cu virgulă dedesubt, ghilimele „…”, formulări de tipul „Ce ai mâncat?”, nu „Introduceți alimentele consumate”.

## Ce face deja șablonul

- formulare generate din `app.config.json`, cu toate tipurile de câmpuri;
- scale ca butoane mari (1–5), cu etichete la capete;
- fotografii din cameră, micșorate în telefon, cu previzualizare și ștergere;
- coadă offline: înregistrarea se salvează în telefon și pleacă singură când revine internetul;
- instalare pe ecranul principal (PWA): `manifest.webmanifest` + `sw.js`;
- mesaje scurte (toast) după salvare, cu numărul de înregistrări de acel tip („Ai notat până acum 3 mese”) dacă tipul are `count_label`;
- capitolele cu înregistrări azi apar colorate pe ecranul principal, cu „✓ azi: n”;
- în formular: bară de salvare mereu vizibilă jos, cu contorul „8 din 18 răspunse”, și ciornă păstrată automat dacă formularul e închis la jumătate (fără fotografii);
- politică de securitate strictă (CSP): **fără `<script>` inline, fără `style="…"`, fără `onclick="…"` în HTML.** Totul trece prin `app.js` și `app.css`.

## Identitate vizuală

Culorile se schimbă din variabilele `:root` din `assets/app.css` (`--principal`, `--accent`, `--text`, `--fond`). Pentru aplicațiile Cult Research: mov `#4b2a7b`, navy `#1d2340`, coral `#ef6f5e`. Pentru aplicațiile personale, folosește culorile alese de utilizator. Schimbă și `theme_color` din manifest și `<meta name="theme-color">`.

Iconițele (`icon-192.png`, `icon-512.png`, `icon.svg`) se înlocuiesc pentru fiecare aplicație. Iconița de 512 trebuie să arate bine și decupată în cerc (`maskable`): păstrează simbolul în zona centrală de 80%.

## Ecrane noi în app.js

- Construiește elementele cu `el(tag, attrs, ...copii)`. Textul venit de la utilizator sau de la server intră **mereu** ca text (`text:` sau copil string), niciodată prin `innerHTML`.
- Un ecran nou = o funcție `showX()` care setează `S.view` și apelează `screen(...)`, cu `header(titlu, înapoi)`.
- Erorile API trec prin `handleError(e)`: trimite la intrare dacă sesiunea a expirat și la consimțământ dacă lipsește acordul.
- După fiecare modificare a fișierelor din interfață, crește `VERSIUNE` în `sw.js`. Altfel, telefoanele păstrează versiunea veche.

## Verificare

Testează cu Playwright la 390×844, `is_mobile=True`, și uită-te la capturi: nimic nu iese din ecran pe orizontală, butoanele nu se suprapun, textele lungi se rup frumos. Verifică și cu tastatura (Tab), și cu textul mărit la 200% (`page.evaluate("document.documentElement.style.fontSize='200%'")`).
