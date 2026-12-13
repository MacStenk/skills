---
name: dialog-eingang
description: "Einen eigenen mehrstufigen Dialog-, Feedback- und Abstimmungseingang statt eines klassischen Kontaktformulars bauen, absichern und automatisch gegenprüfen: 4 bis 5 spitzer werdende Schritte, universelle Direktlinks mit Bezug, Double-Opt-in mit Stammleser-Cookie, 1-Klick-Rückmeldungen im Admin und gehärtete Header. Verwenden, wenn jemand eine eigene Seite für Abstimmungen, Leser-Feedback, Ideen oder Projektanfragen bauen oder absichern will. / Build, harden and verify a self-hosted multi-step dialog, feedback and voting intake instead of a plain contact form: 4 to 5 narrowing steps, universal shareable deep links with context parameters, double opt-in with returning-reader cookie, one-click admin replies and strict security headers. Use when someone wants to build or audit an owned app for polls, reader feedback, ideas or collaboration requests."
---

# Einen eigenen Dialog-Eingang bauen

Ein klassisches Kontaktformular bringt fast immer dasselbe: leere Einzeiler, Spam und
Anfragen ohne Zusammenhang. Wer stattdessen für Abstimmungen, Feedback, Ideen oder
Projektanfragen externe Formular-Dienste mietet, zahlt jeden Monat und gibt Daten aus
der Hand.

Dieser Skill baut ein kleines, eigenes Werkzeug in dem Stack, den der Nutzer schon
beherrscht. Fünf kurze Schritte spitzen das Anliegen ein, ein einziger Link passt unter
jeden Newsletter, Artikel oder Kurzbeitrag, und im Admin-Eingang reicht ein Klick für
eine ehrliche Rückmeldung. Am Ende zählt das beiliegende Skript `pruefen.py` nach, ob
Sicherheit, Bestätigung und mobile Form wirklich tragen.

## Was du brauchst

Für die Grundstufe **kein externes Konto und keine fremden Pakete**. Die App läuft lokal
mit SQLite und schreibt Bestätigungsmails in einen lokalen Ordner (zum Beispiel
`tmp/mails/`), inklusive einem Test-Link im Entwicklungsmodus.

Zum Prüfen reicht `python3` (nur Standardbibliothek).

Für den späteren Live-Betrieb (Ausbaustufe am Ende): ein eigener Server oder
Cloud-Dienst, ein Mail-Versender (Resend, Cloudflare Email Sending oder SMTP) und
optional ein Bot-Schutz wie Cloudflare Turnstile.

## Ablauf in vier Phasen

1. **Vier kurze Fragen klären**, bevor die erste Zeile Code entsteht.
2. **Dünne, vollständige Fassung bauen** (Datenmodell, Schritte, Double-Opt-in, Admin).
3. **Die acht Praxis-Regeln einbauen** (Sicherheit, Datenschutz, Handy-Bedienung).
4. **Automatisch abnehmen** mit `python3 pruefen.py <adresse> --flow <slug>`. Erst wenn
   alle Pflichtprüfungen grün sind, gilt das Werkzeug als fertig.

## Phase 1: Erst klären, dann bauen

Frage den Nutzer kurz nach vier Punkten. Wenn er einen offen lässt, nimm den
Standardwert in Klammern:

1. **Stack:** Was läuft schon im Projekt oder auf dem Server? (Standard: das vorhandene
   Framework wie Rails, Next.js, Python/FastAPI oder Astro mit Datenbank; lokal SQLite).
2. **Start-Wege:** Welche Anliegen sollen rein? (Standard: vier Wege: Abstimmung,
   Feedback zu einem Beitrag, Idee oder eigene Hürde, gemeinsames Projekt).
3. **Erwartungs-Ansage:** Wie klar soll vorab gesteuert werden? (Standard: „Ich lese
   jeden bestätigten Eintrag selbst. Eine Zusage für ein Gespräch oder Projekt kann ich
   nicht garantieren, eine echte Rückmeldung zum Stand bekommst du aber immer.“)
4. **Design und Betrieb:** Soll das Werkzeug das Aussehen einer bestehenden Website
   übernehmen, und bleibt es erst lokal oder geht es direkt auf eine eigene Subdomain?

## Phase 2: Der stack-unabhängige Bauplan

### Vier Tabellen reichen

Halte das Datenmodell schlank. Keine Formular-Engine mit zwanzig Tabellen:

1. `flows`: jeder Weg und jede einzelne Abstimmung (`slug` eindeutig, `kind` in
   `poll | feedback | idea | project`, `title`, `short_label`, `description`,
   `expectation_note`, `steps_config` als JSON für Schritt 2 bis 4, `active`,
   `featured_on_home`, `show_results`, `position`).
2. `poll_options`: wählbare Antworten bei `kind = poll` (`flow_id`, `label`, `position`).
   Bei kleinen Textänderungen im Admin bestehende Optionen behutsam abgleichen, damit
   bereits gezählte Stimmen erhalten bleiben.
3. `submissions`: jeder abgeschickte Durchlauf (`flow_id`, `poll_option_id` optional,
   `context_ref`, Antworten aus Schritt 2 bis 4, `public_permission` in
   `anonymous | named | private`, `sender_name`, `sender_email`, `email_hash` als
   SHA-256, optionales Newsletter-Häkchen, `status` in
   `pending_doi | confirmed | noted | declined | replied | archived`, `confirmed_at`,
   `responded_at`, `last_reply_subject`, `last_reply_body`, `admin_note`).
   Ein eindeutiger partieller Index auf `(flow_id, email_hash)` für bestätigte
   Abstimmungen erzwingt auf Datenbank-Ebene eine Stimme je bestätigter Adresse.
4. `reply_templates`: drei bis fünf eigene Antwort-Vorlagen im eigenen Ton (`slug`,
   `label`, `subject`, `body` mit Platzhaltern wie `{{name}}` und `{{thema}}`,
   `target_status`, `position`).

### Die Schritte und universelle Links

- **Startseite (`/`):** Zeigt Schritt 1 (Auswahl der aktiven Kacheln mit
  `featured_on_home = true`). Unterstützt `/?weg=<slug>&bezug=<post-name>` als
  Weiterleitung.
- **Direktlink (`/f/<slug>?bezug=<post-name>`):** Passt unter jeden Artikel, jeden
  Newsletter und jeden Kurzbeitrag. Setzt eigene Open-Graph-Tags (`og:title`,
  `og:description`) für saubere Link-Vorschauen und springt direkt in die erste
  inhaltliche Frage.
- **Saubere Zählung:** Wer über `/` einsteigt, sieht `Schritt 2 von 5`. Wer über einen
  Direktlink `/f/<slug>` landet, sieht `Schritt 1 von 4`, weil er die Weiche nie gesehen
  hat.
- **Kein Datenmüll bei Abbrechern:** Zwischenschritte bleiben bis zum letzten Schritt in
  einer verschlüsselten Sitzung. Erst beim Absenden landet ein Eintrag in der Datenbank.
- **Ruhige Oberfläche ohne Textwand:** Über der Karte steht nur eine schmale Zeile mit
  Typ, Titel und optionalem Bezug. Alle Erklärungen (Erwartung, Ablauf, warum
  E-Mail-Bestätigung) sitzen zugeklappt in nativen `<details>`-Dropdowns unter der
  Karte. Auf dem Handy müssen Frage und Optionen ohne Scrollen sichtbar sein.
- **Fünf klare Stufen:**
  1. Weiche (Richtung wählen, bei Direktlink übersprungen).
  2. Kontext oder Abstimmungs-Optionen plus optionales kurzes Zusatzfeld.
  3. Eine spitze Kernfrage (bei Abstimmungen optional, sonst Pflichtfeld, zum Beispiel
     „Was hast du schon probiert und wo klemmt es?“ oder „Was bringst du mit?“).
  4. Umgang und Öffentlichkeit (gewünschtes Ergebnis plus Auswahl: anonym aufgreifen,
     mit Namen oder privat).
  5. Name, E-Mail und Double-Opt-in ganz am Schluss. Wer vier Schritte geklickt hat,
     bestätigt deutlich zuverlässiger als bei einer E-Mail-Abfrage am Anfang.
- **Optionales Diktieren im Browser:** Ein dezenter Knopf „Einsprechen“ über dem
  Textfeld (`Web Speech API`, `de-DE`) senkt die Hürde auf dem Handy. Nur anzeigen, wenn
  der Browser `SpeechRecognition` unterstützt, und Datenschutz-Blockaden (wie bei Brave
  Desktop) mit einem klaren Hinweis abfangen.

### Reibungsarmes Double-Opt-in und Admin-Eingang

- **Erstbesucher:** Bekommen eine kurze Mail mit signiertem Bestätigungslink (48 Stunden
  gültig). Erst der Klick schaltet den Eintrag auf `confirmed`, zählt bei Abstimmungen
  die Stimme, zeigt das aktuelle Balken-Ergebnis und benachrichtigt den Betreiber.
- **Stammleser:** Der Klick auf den Bestätigungslink setzt ein signiertes
  `HttpOnly`-Cookie (zum Beispiel 180 Tage). Beim nächsten Besuch zeigt der letzte
  Schritt die maskierte Adresse (`ma***@beispiel.de`) mit „Ändern“-Knopf. Ein Klick
  reicht ohne neue Bestätigungsmail.
- **Ein-Klick-Rückmeldung im geschützten `/admin`:** Posteingang mit Filtern (`Offen`,
  `Alle bestätigten`, `Wartet auf DOI`, nach Typ). Auf der Detailseite stehen die
  Vorlagen als Knöpfe („Danke, nehme ich mit“, „Passt zeitlich gerade nicht“,
  „Spannend, lass uns sprechen“) plus ein freies Antwortfeld. Versand setzt Status und
  Zeitstempel automatisch.
- **Flows im Browser pflegen:** Neue Abstimmungen und themenspezifische Fragen ohne
  JSON-Tippen anlegen, bestehende Flows duplizieren, Direktlink mit einem Klick
  kopieren. Ein Schalter „Auf Startseite zeigen“ erlaubt versteckte Sonder-Abstimmungen
  nur für einzelne Beiträge.

## Phase 3: Die acht Praxis-Regeln (nicht weglassen)

Diese acht Punkte sind keine Theorie, sondern konkrete Fehler aus dem echten Betrieb:

1. **Keine Zustandsänderung per GET-Link in Admin-Mails.** Mail-Virenscanner und
   Link-Vorschauen rufen GET-Links in eingehenden Mails automatisch ab. Benachrichtigungen
   an den Betreiber dürfen nur auf die geschützte Detailseite zeigen; der echte Versand
   einer Vorlage passiert immer per `POST` nach Login.
2. **Kein Mail-Bombing über Double-Opt-in.** Zusätzlich zum allgemeinen Anfrage-Limit ein
   eigenes Limit für Bestätigungsmails einbauen: höchstens 5 Mails je 10 Minuten pro IP
   und höchstens 3 Mails je 30 Minuten an dieselbe Ziel-Adresse (als Hash im Cache).
   Dazu ein unsichtbares Honeypot-Feld, das Bots still schluckt.
3. **Keine E-Mail-Enumeration bei Doppelstimmen.** Wenn eine fremde, frei eingetippte
   Adresse in einer Abstimmung erneut abgesendet wird, darf das Formular nicht verraten,
   ob diese Adresse schon abgestimmt hat. Einfach neutral auf die Bestätigungsseite
   leiten und die Doppelstimme erst beim Klick auf den Link im eigenen Postfach
   freundlich abfangen.
4. **Cookies mit `Secure`, `HttpOnly` und `SameSite=Lax`.** Hinter einem Reverse-Proxy
   fällt `Secure` bei manchen Frameworks still weg, wenn es nicht ausdrücklich auf dem
   Session-Store und eigenen Cookies gesetzt wird. Am Ende im echten Antwort-Header
   nachsehen.
5. **Strenge Browser-Header.** Aktivieren: `Content-Security-Policy` mit Einmal-Nonce
   für Skripte, `frame-ancestors 'none'`, `object-src 'none'`, `X-Content-Type-Options:
   nosniff`, `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Resource-Policy:
   same-origin`, `Permissions-Policy` (Kamera/Ort aus, `microphone=(self)` nur bei
   Diktierknopf) und `Strict-Transport-Security` auf HTTPS. Server-Versionsnummer
   ausblenden.
6. **Bot-Widgets sauber bei Teilseiten-Navigation laden.** Wenn der Trichter ohne vollen
   Seitenwechsel arbeitet (Turbo Frames, HTMX, SPA), wird `<head>` zwischen Schritt 4
   und 5 nicht neu geladen. Ein Bot-Widget wie Turnstile deshalb explizit beim Betreten
   des letzten Schritts per Skript initialisieren und beim Verlassen wieder entfernen.
7. **Angriffsfläche klein halten und Daten aufräumen.** Bei einem Ein-Personen-Admin
   keine öffentliche Passwort-Reset-Route ins Netz stellen (Passwort-Reset per Konsole
   auf dem Server). Ein täglicher Job löscht unbestätigte `pending_doi`-Entwürfe älter
   als 7 Tage automatisch.
8. **Handy-Pflicht und sichere Backups.** Eingabefelder mindestens `16px` groß setzen
   (verhindert automatisches Reinzoomen in iOS Safari), Klickflächen mindestens `48px`
   hoch, Aktionsknöpfe unter `600px` Bildschirmbreite vollbreit stapeln („Weiter“ oben).
   Bei SQLite kein rohes Kopieren im laufenden Betrieb, sondern tägliches Online-Backup
   mit `sqlite3 ... ".backup ..."` und `PRAGMA integrity_check`. Hinter nginx mit
   Container-Namen einen dynamischen DNS-Resolver setzen, damit Neustarts keine
   hängenden `502`-Fehler lassen.

## Phase 4: Automatisch abnehmen mit `pruefen.py`

Nach dem Bauen (und nach jedem Live-Ausrollen) die laufende App mit dem beiliegenden
Prüfskript testen:

```bash
python3 pruefen.py http://localhost:3000 --flow <erster-slug>
```

Für eine Live-Adresse unter HTTPS zusätzlich `--https-erzwingen` übergeben:

```bash
python3 pruefen.py https://dialog.beispiel.de --flow <erster-slug> --https-erzwingen
```

Das Skript trennt **Fehler** (Exit-Code 1, müssen behoben werden) von **Hinweisen**
(Ausbaupunkte):

- **Fehler:** Startseite oder Direktlink liefert nicht `200`, `/admin` antwortet ohne
  Anmeldung mit `200` statt Umleitung/`401`/`403`, `/passwords/new` ist öffentlich
  erreichbar, `CSP` ohne `frame-ancestors 'none'` oder `object-src 'none'`, fehlendes
  `X-Content-Type-Options: nosniff`, fehlendes `HttpOnly` oder `SameSite` am Cookie,
  fehlende `og:title`-Vorschau auf dem Direktlink. Mit `--https-erzwingen` zusätzlich:
  fehlendes `Strict-Transport-Security` oder fehlendes `Secure`-Flag am Cookie.
- **Hinweise:** Fehlendes `COOP`/`CORP`/`Permissions-Policy`, sichtbare
  Server-Versionsnummer, fehlendes `<details>`-Dropdown, fehlender `?bezug=`-Bezug auf
  dem Direktlink, kein erkennbares Bot-Widget auf der Live-Seite.

## Bedienung ins Ergebnis schreiben

Lege in der erzeugten App immer eine kurze `README.md` an, in der genau vier Dinge
stehen: wie man die App lokal startet, wie die Tests laufen, wo das Backup liegt und
wie ein neues Update ausgerollt wird. Nach vier Wochen weiß sonst niemand mehr den
Ablauf.

## Ausbaustufen (erst nach der Grundstufe)

- **Echter Mailversand:** Über die HTTPS-API eines Anbieters wie Resend oder Cloudflare
  Email Sending (umgeht gesperrte SMTP-Ports wie 465 bei vielen Hostern). Absender-Domain
  sauber mit SPF und DKIM prüfen.
- **Freiwillige Newsletter-Brücke:** Ein nicht vorangehaktes Feld im letzten Schritt, das
  erst nach bestätigtem Double-Opt-in synchronisiert wird. Zeitstempel in der Datenbank
  als Nachweis aufheben.
- **Bot-Schutz:** Cloudflare Turnstile im Modus „Verwaltet“ (sperrt VPN-Nutzer nicht
  still aus und verlangt kein Zusatz-Addendum).
- **Wachhund:** Den `/up`-Endpunkt von außen alle 5 Minuten prüfen lassen.

## Bewährter Praxis-Fall (Stand Dezember 2026)

Dieser Bauplan wurde vor der Aufnahme an einem vollständigen Produktivsystem mit vier
Flows (Abstimmung, Feedback, Idee, Projekt) auf SQLite umgesetzt und gegen echte
Sicherheitswerkzeuge geprüft: 14 Integrationstests grün, statische Code-Prüfung ohne
Warnung, Paket-Audit ohne offene Schwachstelle, alle acht Praxis-Regeln live über HTTPS
und Mobilgerät verifiziert.
