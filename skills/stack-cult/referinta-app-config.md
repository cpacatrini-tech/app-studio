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

### auth

`code_length` (6–16, implicit 12): lungimea codului de participant. 6 caractere (`K7Q-4MP`) sunt destule pentru studii mici, cu limita de încercări activă; pentru date sensibile sau sute de participanți, rămâi la 12.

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

### reminder (opțional, cere `app.period`)

```json
"reminder": {"time": "20:00", "title": "Jurnalul", "text": "Un minut pentru azi.", "button": "Pune un memento zilnic în calendar"}
```

Pe ecranul principal apare un buton care deschide un fișier de calendar (`api/index.php?r=reminder.ics`): un eveniment zilnic, cu alarmă, la ora dată (ora României), pe toată perioada studiului. Merge pe orice telefon, fără notificări push.

Butonul de calendar se poate ascunde cu `"calendar": false` (de exemplu când folosești doar notificările).

**Notificări push** (`"push": true`, opțional `"contact": "email@…"` pentru semnătura VAPID). Pe ecranul principal apare butonul „Vreau un memento seara”. Mementoul pleacă o dată pe zi, după `time`, în perioada studiului, doar către cei cu acord activ care **n-au notat nimic în ziua respectivă**. Notificările nu au conținut (fără criptarea mesajului): telefonul primește semnalul, iar service worker-ul afișează `title` și `text`. Cheile VAPID se generează singure pe server, în `storage/vapid.php`, protejat de două ori. Trimiterea o face un Cron Job din cPanel, care apelează din oră în oră `api/index.php?r=cron&key=…`; comanda exactă apare în panou, la „Notificări”, unde există și un buton de test. Pe iPhone, notificările merg doar cu aplicația adăugată pe ecranul principal (iOS 16.4+); aplicația explică asta singură. Verificat pe serverul Cult (decembrie 2026): openssl cu prime256v1 există.

### profile (opțional)

Profilul participantului, calculat în telefon din propriile înregistrări (nimic nou nu pleacă spre server). Pe ecranul principal apare un card care îl deschide. Până la finalul perioadei arată `draft_text`, apoi `final_text`.

```json
"profile": {"title": "Profilul tău", "subtitle": "...", "draft_text": "...", "final_text": "...",
  "items": [
    {"kind": "count", "type": "masa", "label": "Mese descrise"},
    {"kind": "top", "field": "masa.emotii", "label": "Emoțiile tale", "n": 5},
    {"kind": "avg", "field": "seara.ziua", "label": "Cum au fost zilele"},
    {"kind": "list", "field": "masa.localitate", "label": "Unde ai fost", "n": 10}]}
```

`top` merge pe `choice` și `multi` (bare cu cele mai dese valori), `avg` pe `scale` și `number`, `list` pe text (fără repetiții). Pentru adolescenți sau teme sensibile, nu pune în profil nimic care judecă (greutate, „sănătos”).

### Instalarea pe telefon

Imediat după acord apare, o singură dată, ecranul „Încă un pas”, cu instalarea pe telefon și pornirea mementoului (dacă `reminder.push`). Pe iPhone mai apare o dată în aplicația instalată, unde notificările chiar funcționează. Ambele se pot schimba ulterior din „Datele mele”. Cardul de instalare arată: pe Android, un buton care o instalează cu o atingere (evenimentul `beforeinstallprompt`); pe iPhone, pașii din Safari; în alte browsere, indicația din meniu. Nu cere nicio configurare.

### Tema aplicației

`assets/theme.css` și `assets/theme.js` sunt goale în șablon și se încarcă după `app.css` și `app.js`. Acolo intră aspectul propriu al unei aplicații (culori, fonturi, animații), fără să atingi codul comun. `app.js` trimite evenimentul `app:saved` (cu `detail.type`) după fiecare salvare. Exemplu complet: tema de iarnă din `jurnal-sarbatori`. Animațiile se opresc sub `prefers-reduced-motion`.

### fields[]

Chei comune: `id` (nu-l schimba după lansare), `label`, `type`, `required`, `rows` (la `text` și `longtext`: câte rânduri are câmpul; `text` cu `rows` ≥ 2 devine zonă de text), `help` (text mic sub etichetă), `hidden` (true = nu mai apare în formular, dar rămâne în export), `show_if` (vezi mai jos).

**Întrebări condiționate (`show_if`).** `"show_if": {"field": "vazut", "in": [1]}` face câmpul vizibil doar când câmpul `vazut`, aflat **mai sus** în același formular, are una dintre valorile din `in` (la `multi`: oricare dintre ele). Un câmp ascuns nu e cerut, chiar dacă are `required`, iar serverul ignoră orice răspuns trimis pentru el. Folosește-l pentru „Azi nimic” (restul întrebărilor dispar) sau pentru „Ce s-a schimbat?” doar dacă s-a schimbat ceva.

**Dictare (`voice`).** `"voice": true` pe un câmp `text` sau `longtext` adaugă butonul „Dictează”: browserul transformă vorbirea în text, iar pe server ajunge doar textul, fără sunet. Funcționează în Chrome (Android, desktop) și în Safari pe iPhone; acolo unde nu e disponibilă, aplicația sugerează microfonul de pe tastatură. Transcrierea o face serviciul telefonului (Google sau Apple): spune asta în textul de consimțământ.

| type | Chei în plus | Ce se salvează | În export |
|---|---|---|---|
| `text` | `max_length` (500), `placeholder`, `voice` | text | text |
| `longtext` | `max_length` (5000), `placeholder`, `voice` | text | text (A5000) |
| `number` | `min`, `max`, `step` | număr | numeric |
| `scale` | `min` (1), `max` (5), `scale_labels` `{"1": "...", "5": "..."}` | întreg | numeric cu etichete |
| `choice` | `options` `[{"value": 1, "label": "..."}]`, `default_by_date` `{"12-24": 1, "*": 8}` (propune o variantă după ziua de azi), `default_hint` | valoarea opțiunii | numeric cu etichete dacă valorile sunt întregi |
| `multi` | `options` (valori text scurte sau întregi); o opțiune cu `"exclusive": true` (de ex. „Nimic”) le debifează pe celelalte | listă de valori | o variabilă 0/1 pentru fiecare opțiune (`camp_valoare`) |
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

### `app.home_recent`

Implicit, prima pagină arată ultimele 30 de înregistrări. Cu `"home_recent": "today"` arată doar ce s-a notat azi, sub titlul „Ce ai notat azi”, iar secțiunea dispare când nu e nimic. Potrivit pentru jurnale zilnice, unde capitolele colorate spun deja ce s-a completat.

### `app.badge`

Cu `"badge": "remaining_today"`, iconița aplicației instalate primește o bulină cu numărul de capitole necompletate azi, iar mementoul de seară pune un punct pe iconiță. Funcționează pe iPhone (aplicație adăugată pe ecranul principal, cu notificări permise) și pe Windows/macOS; Android nu afișează bulina pentru aplicații web.

### Scurtături pe iconiță

În `manifest.webmanifest`, câmpul `shortcuts` cu adrese de forma `./#nou=<id_tip>` deschide direct formularul acelui tip (Android: apăsare lungă pe iconiță). Dacă participantul nu a dat încă acordul, formularul se deschide după acord.

Widget-uri pe ecranul telefonului nu se pot face dintr-o aplicație web; progresul se arată pe prima pagină și prin bulină.

### Notare rapidă și completare pe părți (`sections`)

Un tip de înregistrare cu `"sections": [{"id", "title", "hint", "fields": [...], "prefill_last": true}]` se notează întâi doar cu prima parte (de exemplu o fotografie și două întrebări), apoi se poate completa pe părți. Serverul primește completarea ca `update: true` pe același `client_uuid` și o acceptă doar în 36 de ore de la creare. Fiecare parte se deschide pe ecranul ei, dintr-o „hartă” care arată ce e bifat și un rezumat.
- `prefill_last: true` propune răspunsurile ultimei înregistrări de același tip („Completezi la fel ca la cina de ieri?”).
- `title_field` + `"art"` pe opțiuni dau titlul înregistrării („prânzul de azi”); `title_default` e rezerva.
- Texte: `home_eyebrow`, `home_title`, `home_note`, `home_today`, `quick_title`, `quick_eyebrow`, `quick_intro`, `quick_continue`, `quick_save`, `quick_again`, `map_title`, `map_intro`, `map_note`.
- `mirror`: fraze după salvare, din datele participantului: `[{"field": "unde", "text": "Cele mai multe mese au fost {label} ({n} din {total}).", "min": 2}]`; `mirror_first` și `mirror_count` (cu `{n}`) sunt rezervele.
- Câmpurile obligatorii ar trebui să fie doar în prima parte.

### Prima pagină `"home": "modern"`

Cu `app.home = "modern"` și `app.primary = "<id>"`: ziua din perioadă cu segmente, un buton mare pentru tipul principal, înregistrările de azi ale lui (cu „Adaugă” dacă mai sunt părți), celelalte tipuri ca plăci (`short_label`), activitatea pe 7 zile și profilul cu un cerc (procentul zilelor cu cel puțin o înregistrare).

### Revederea zilei (`review_today`)

Un tip cu `"review_today": true` arată, deasupra întrebărilor, ce s-a notat azi (doar azi, fără nimic din zilele trecute). `form_title` schimbă titlul formularului.

### Fotografii: cameră și galerie

Un câmp `photo` are două butoane: „Fă o fotografie” (deschide direct camera) și „Alege din telefon” (galeria). Cu `"camera": false` rămâne doar galeria, de exemplu pentru capturi de ecran. `button` și `button_gallery` schimbă textele.

### Mai multe notificări pe zi (`reminder.slots`)

`"slots": [{"id": "pranz", "time": "13:00", "text": "…", "skip": "none"}, {"id": "seara", "time": "20:00", "text": "…", "skip": "type:seara"}]`. `skip`: `none` = tuturor, `any` = doar celor care n-au notat nimic azi, `type:<id>` = doar celor fără o înregistrare de acel tip azi. Fiecare pleacă o singură dată pe zi, în 3 ore de la ora ei (cron din oră în oră; tabela `push_sent`, migrarea 004). Telefonul alege textul după ora la care primește notificarea. `summary` e textul de sub butonul de pornire.
