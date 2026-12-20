# Referință: app.config.json

Fișierul `public/app.config.json` definește tot ce e specific unei aplicații: textele, consimțământul, tipurile de înregistrări și câmpurile lor. Interfața construiește formularele din el, API-ul validează după el, iar panoul de administrare exportă după el. De obicei, o aplicație nouă înseamnă un `app.config.json` nou, nu cod nou.

Fișierul e public (interfața îl citește), deci nu pune în el nimic secret.

## Structura

```json
{
  "app":     { ... },
  "auth":    { "mode": "code" },
  "consent": { ... },
  "entry_types": [ ... ],
  "ai":      { "enabled": false }
}
```

### app

| Cheie | Obligatoriu | Ce face |
|---|---|---|
| `slug` | da | identificator scurt, litere mici; apare în numele fișierelor exportate |
| `name` | da | numele afișat în aplicație și în panou |
| `intro` | nu | o frază pe ecranul de intrare |
| `add_label` | nu | titlul secțiunii cu butoanele de adăugare (implicit „Adaugă”) |
| `period` | nu | `{"start": "2026-12-22", "end": "2027-01-07"}`: perioada studiului. Ecranul principal arată „Ziua 3 din 17”, înainte de start „Jurnalul începe pe…”, după final „Perioada jurnalului s-a încheiat”. |

### auth.mode

- `code`: participantul primește un cod de 12 caractere generat din panou. Nu se colectează email. E varianta implicită pentru cercetare (minimizarea datelor).
- `email`: participantul primește pe email un cod de 6 cifre. Se stochează emailul.
- `both`: ambele variante pe ecranul de intrare.

### consent

| Cheie | Ce face |
|---|---|
| `version` | text scurt („1”, „2026-12”). Dacă îl schimbi, toți participanții trebuie să-și dea din nou acordul. |
| `title` | titlul ecranului |
| `text` | textul informării; paragrafele se separă cu o linie goală (`\n\n`) |
| `checkbox_label` | textul bifei de acord |

### entry_types[]

| Cheie | Ce face |
|---|---|
| `id` | litere mici, cifre, `_`; nu-l schimba după ce au venit date |
| `label`, `icon`, `description` | cum apare butonul pe ecranul principal |
| `intro` | text deasupra formularului |
| `save_label`, `thanks` | textul butonului și mesajul după salvare |
| `count_label` | `["masă", "mese"]`: cum se numără înregistrările în rezumatul de pe ecranul principal („Ai notat până acum: 1 masă, 3 notițe”) |
| `fields[]` | câmpurile, în ordinea afișării |

### fields[]

Chei comune: `id` (nu-l schimba după lansare), `label`, `type`, `required`, `help` (text mic sub etichetă), `hidden` (true = nu mai apare în formular, dar rămâne în export), `show_if` (vezi mai jos).

**Întrebări condiționate (`show_if`).** `"show_if": {"field": "vazut", "in": [1]}` face câmpul vizibil doar când câmpul `vazut`, aflat **mai sus** în același formular, are una dintre valorile din `in` (la `multi`: oricare dintre ele). Un câmp ascuns nu e cerut, chiar dacă are `required`, iar serverul ignoră orice răspuns trimis pentru el. Folosește-l pentru „Azi nimic” (restul întrebărilor dispar) sau pentru „Ce s-a schimbat?” doar dacă s-a schimbat ceva.

**Dictare (`voice`).** `"voice": true` pe un câmp `text` sau `longtext` adaugă butonul „Dictează”: browserul transformă vorbirea în text, iar pe server ajunge doar textul, fără sunet. Funcționează în Chrome (Android, desktop) și în Safari pe iPhone; acolo unde nu e disponibilă, aplicația sugerează microfonul de pe tastatură. Transcrierea o face serviciul telefonului (Google sau Apple): spune asta în textul de consimțământ.

| type | Chei în plus | Ce se salvează | În export |
|---|---|---|---|
| `text` | `max_length` (500), `placeholder`, `voice` | text | text |
| `longtext` | `max_length` (5000), `placeholder`, `voice` | text | text (A5000) |
| `number` | `min`, `max`, `step` | număr | numeric |
| `scale` | `min` (1), `max` (5), `scale_labels` `{"1": "...", "5": "..."}` | întreg | numeric cu etichete |
| `choice` | `options` `[{"value": 1, "label": "..."}]` | valoarea opțiunii | numeric cu etichete dacă valorile sunt întregi |
| `multi` | `options` (valori text scurte sau întregi) | listă de valori | o variabilă 0/1 pentru fiecare opțiune (`camp_valoare`) |
| `boolean` | — | true/false | 0/1 cu etichete Nu/Da |
| `date` | `default_now` (true) | `YYYY-MM-DD` | text |
| `datetime` | `default_now` (true) | ISO în UTC | text, convertit în ora României |
| `photo` | `max_photos` (3), `button`, `capture` (true) | ID-uri de fișiere | numărul de fotografii; fotografiile se văd în panou |

Pentru `choice`, folosește valori întregi (1, 2, 3…) când datele merg în SPSS: ies ca variabile numerice cu etichete. Pentru `multi`, valorile devin parte din numele variabilelor (`surse_social`), deci folosește cuvinte scurte, fără diacritice.

### ai

```json
"ai": {
  "enabled": true,
  "label": "Întreabă",
  "placeholder": "Scrie întrebarea ta",
  "system_prompt": "Ești un asistent...",
  "max_tokens": 800,
  "max_per_day": 20
}
```

Funcția apare doar dacă `enabled` e true și dacă există secretul `ANTHROPIC_API_KEY`. Vezi skill-ul `ai-in-aplicatie`.

## Reguli de schimbare după lansare

- Poți adăuga câmpuri și tipuri oricând: datele vechi rămân valabile, câmpul nou lipsește la ele.
- Nu schimba `id`-urile câmpurilor, tipurilor sau valorile opțiunilor existente: datele vechi ar rămâne legate de numele vechi.
- Dacă schimbi sensul unei întrebări, adaugă un câmp nou și marchează-l pe cel vechi cu `"hidden": true`. Așa nu amesteci două întrebări în aceeași variabilă, iar datele vechi rămân în export. Nu șterge câmpul din listă: ar dispărea din export.
- Dacă schimbi textul consimțământului pe fond, crește `version`.
