# app-studio

Plugin Claude pentru construcția aplicațiilor web găzduite pe serverul Cult Research: aplicații de colectare de date pentru cercetare, unelte personale, aplicații cu AI și dashboarduri.

Pluginul are două părți:

- **un șablon tehnic testat** (`skills/stack-cult/starter-app/`): PHP 8.1 + MariaDB + interfață pentru telefon, cu intrare pe bază de cod, consimțământ GDPR, formulare generate din configurație, fotografii, lucru fără internet, panou de administrare cu export CSV și SPSS și deploy automat prin GitHub Actions;
- **skill-uri și agenți** care conduc construcția: cerința, arhitectura, datele personale, construcția, verificarea și publicarea.

## Cum se folosește

În Claude Code, cu pluginul instalat:

```
/app-studio:construieste
```

sau, simplu, „construiește-mi o aplicație pentru…”. Claude pornește cu fișa aplicației, o confirmați împreună și apoi construiește, testează și pregătește publicarea.

## Instalare în Claude Code

```
/plugin marketplace add cpacatrini-tech/app-studio
/plugin install app-studio@cpacatrini-tech
```

## Conținut

| Skill | Rol |
|---|---|
| `construieste` | coordonează tot fluxul, de la idee la publicare |
| `cerinte` | clarifică cerința și scrie fișa aplicației |
| `arhitectura` | alege tiparul: colectare, unealtă, analiză, dashboard, AI |
| `date-si-consimtamant` | GDPR, textul de informare, minimizarea datelor, fotografii |
| `stack-cult` | ce rulează pe server, șablonul, testarea locală |
| `interfata` | ecrane pentru telefon, identitate vizuală, offline |
| `ai-in-aplicatie` | Claude API din PHP, prompturi, costuri, codare cu validare umană |
| `panou-admin` | panoul cercetătorului, exportul, extinderi |
| `deploy` | cPanel, secrete GitHub, publicare, probleme frecvente |
| `verificare` | teste automate, test pe telefon, verificare independentă |

| Agent | Rol |
|---|---|
| `arhitect` | propune 2–3 variante de construcție, cu costuri și riscuri |
| `utilizator-test` | folosește aplicația ca un participant real, pe telefon emulat |
| `auditor-securitate` | caută probleme de securitate și de date personale |

## Serverul

Găzduire partajată cPanel (gazduire.ro): PHP 8.1, MariaDB 10.6, Apache, fără SSH. Aplicațiile se publică la `https://cultresearch.ro/aicult/<aplicatie>/`. Detalii și limite în `skills/stack-cult/SKILL.md`.
