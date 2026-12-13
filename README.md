# Skills

Werkzeuge für KI-Agenten, auf Deutsch. Jeder Skill hier löst eine Aufgabe, die
oft genug wiederkehrt, dass sie eine Anleitung verdient.

Gebaut und im Alltag benutzt von [Steven Noack](https://stevennoack.de).
Weitere Werkzeuge, Baupläne und Prompts: [stevennoack.de/werkzeuge](https://stevennoack.de/werkzeuge).

## Installieren

```bash
npx skills add MacStenk/skills
```

Einen einzelnen Skill:

```bash
npx skills add https://github.com/MacStenk/skills/tree/main/skills/ki-sichtbarkeit
```

Läuft mit Claude Code, OpenCode, Codex, Cursor und weiteren Agenten.

## Was drin ist

### ki-sichtbarkeit

Herausfinden, bei welchen Fragen die eigene Website in KI-Antworten und
Suchtreffern nicht vorkommt, und daraus eine Liste fehlender Beiträge machen.

Misst in zwei Schritten: Findet die Websuche die eigene Seite überhaupt, und
wenn nicht, wer steht stattdessen dort. Aus den Treffern leitet sich ab, womit
man an dieser Stelle ankommt: Wo Videos dominieren, hilft kein weiterer Text.
Wo Foren stehen, gewinnt eine vollständige Antwort. Wo Herstellerseiten stehen,
muss die Frage enger gefasst werden.

**Braucht kein Konto und kein kostenpflichtiges Werkzeug.** Websuche und
Schreibzugriff auf einen Ordner genügen. Wer Zugänge hat, kann den Ablauf
günstiger und schärfer fahren; das steht am Ende der Anleitung.

### telegram-kanal

Einen Telegram-Kanal über die Bot-Schnittstelle bespielen: Beiträge in Telegram-HTML setzen,
Länge und Auszeichnungen nachzählen, senden und über die öffentliche Vorschau gegenlesen.

Rendern, Prüfen und Gegenlesen laufen ohne Konto. Wer senden will, braucht einen Bot von
@BotFather. Vor dem Absenden zählt das Skript nach: sichtbare Zeichen, unbekannte
Auszeichnungen, unmaskierte Klammern, Länge der Kopfzeile. Ohne diese Zählung weist die
Schnittstelle einen Beitrag mit `can't parse entities` komplett ab, und niemand merkt, warum.

### linkedin-posts

LinkedIn-Posts auf Deutsch in drei Versionen schreiben: zu einem Angebot, das du verkaufst,
oder als Fakten-Post zu deinem Fachthema. Du gibst Fakten und Belege einmal in einer Datei
vor, der Skill schreibt nur daraus und erfindet nichts dazu. Hast du für ein
Thema noch keine Fakten, schlägt er dir welche aus Primärquellen vor, mit wörtlichem
Zitat. Du wählst aus.

Jede Version wird zweimal geprüft. Ein Skript zählt Wortzahl, Floskeln, Gedankenstriche und
Schlusszeile nach, bei Fakten-Posts auch, ob eine Quelle mit Jahr genannt ist. Danach liest
ein zweiter Agent, der den Text nicht geschrieben hat, jede Aussage gegen deine Datei.
Braucht nur `python3`, kein Konto.

### dialog-eingang

Einen eigenen mehrstufigen Dialog-, Feedback- und Abstimmungseingang statt eines
klassischen Kontaktformulars bauen, im eigenen Stack des Nutzers. Vier bis fünf kurze
Schritte spitzen das Anliegen ein, Direktlinks mit Bezug passen unter jeden Beitrag,
Double-Opt-in mit Stammleser-Cookie hält Spam draußen, und im Admin reicht ein Klick
für eine ehrliche Rückmeldung.

Statt vergänglichem Framework-Code liefert der Skill das Datenmodell, den Ablauf und
acht feste Sicherheits- und Praxis-Regeln aus dem Echtbetrieb. Am Ende prüft das
beiliegende Skript `pruefen.py` die gebaute Seite über echte HTTP-Anfragen auf
Schutzheader, Cookie-Flags, Admin-Abschottung und Link-Vorschau. Grundstufe läuft lokal
ohne Konto, braucht zum Prüfen nur `python3`.

## Warum auf Deutsch

Die Beispiele, Suchbegriffe und Bewertungen in vergleichbaren Werkzeugen sind
englisch. Wer für den deutschsprachigen Raum arbeitet, misst damit das Falsche:
andere Fragen, andere Konkurrenz, andere Trefferlisten. Diese Skills sind für
deutschsprachige Arbeit gebaut.

## Mitmachen

Fehler gefunden oder eine Anleitung, die bei dir anders läuft? Issue oder Pull
Request sind willkommen. Bei Skills zählt vor allem, ob die Schritte in der
Praxis tragen.

## Lizenz

MIT
