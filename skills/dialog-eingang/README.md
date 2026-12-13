# dialog-eingang

Bauplan und Abnahme-Skript für einen eigenen mehrstufigen Dialog-, Feedback- und
Abstimmungseingang statt eines klassischen Kontaktformulars.

## Was der Skill baut

- Eine schlanke Web-App im eigenen Stack (Rails, Next.js, Python/FastAPI oder Astro)
  mit vier Tabellen (`flows`, `poll_options`, `submissions`, `reply_templates`).
- Vier bis fünf kurze, spitzer werdende Schritte mit universellen Direktlinks
  (`/f/<slug>?bezug=<beitrag>`) für Artikel, Newsletter und Kurzbeiträge.
- Reibungsarmes Double-Opt-in erst am Schluss plus 180-Tage-Cookie für Stammleser.
- Geschützter `/admin`-Posteingang mit Ein-Klick-Antwortvorlagen, Live-Abstimmungen und
  Flow-Pflege im Browser.
- Acht feste Praxis- und Sicherheits-Regeln (Schutz gegen Mail-Bombing, keine
  GET-Aktionen in Mails, Anti-Enumeration, Secure-Cookies, Nonce-CSP, Handy-Form und
  sicheres SQLite-Online-Backup).

## Voraussetzung

Für die Grundstufe kein Konto und keine fremden Pakete. Lokal reicht `python3` für das
Prüfskript `pruefen.py`.

## Prüfen einer gebauten Instanz

```bash
python3 pruefen.py http://localhost:3125 --flow beispiel-abstimmung
python3 pruefen.py https://dialog.beispiel.de --flow beispiel-abstimmung --https-erzwingen
```

Vollständige Anleitung für den Agenten: [SKILL.md](./SKILL.md).
