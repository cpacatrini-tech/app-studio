# Lucrul în acest repository

Acesta e codul pluginului `app-studio`, nu o aplicație. Aplicațiile construite cu el au fiecare repository-ul lor.

- Skill-urile și agenții sunt în română, cu diacritice corecte (ș, ț cu virgulă).
- Șablonul din `skills/stack-cult/starter-app/` trebuie să rămână compatibil cu PHP 8.1 și cu MariaDB pornit cu `latin1` implicit.
- După orice schimbare în șablon, rulează testele (pașii din `skills/stack-cult/SKILL.md` → „Testarea locală”). Toate verificările din `tests/smoke_test.py` trebuie să treacă.
- Dacă schimbi comportamentul șablonului, actualizează și skill-urile care îl descriu (`stack-cult`, `referinta-app-config.md`, `panou-admin`, `deploy`).
- Crește `version` în `.claude-plugin/plugin.json` la fiecare schimbare publicată.
- Nu pune în repository secrete, `config.php` sau date reale de participanți.
