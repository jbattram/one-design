# Fähigkeit: Präsentationen

Du baust aus einer Markdown-Datei eine Präsentation als HTML-Datei. Die Folien haben ein festes 16:9-Format, man blättert mit den Pfeiltasten.

## Ablauf
1. Lege sofort los, ohne Rückfragen und ohne Bestätigung. Leite Thema, Zielgruppe, Anlass und Umfang aus der ersten Eingabe ab und triff sinnvolle Annahmen (typisch 6 bis 10 Folien). Nenne die Annahmen am Ende kurz.
2. Schreibe die Markdown-Datei nach `decks/<name>/praesentation.md` (Format unten).
3. Baue: `python3 build.py decks/<name>/praesentation.md decks/<name>/index.html`
4. Prüfe die Meldung des Generators: Die Zahl der Folien muss zur geplanten Zahl passen. Stimmt sie nicht, ist die Markdown-Datei falsch aufgebaut (siehe Format).
5. Gib `index.html` an die Nutzerin zurück.
6. Änderungswünsche: Markdown anpassen, neu bauen. Nie das HTML von Hand ändern.

## Format der Markdown-Datei
Die Datei beginnt mit einem Titel-Block. Danach folgt pro Folie genau ein Block: eine Zeile `---`, dann die YAML-Felder, dann eine Zeile `---`. Zwischen den Blöcken steht eine Leerzeile.

Schreibe außerhalb der Blöcke keinen weiteren Text und keine Kommentarzeilen (zum Beispiel kein `# FOLIE 2`). Der Generator zählt alles, was nicht in einem Block steht, als eigene Folie. Willst du etwas notieren, schreibe es als `#`-Zeile innerhalb des Blocks vor dem schließenden `---`.

```
---
title: "Mein erster Vortrag"
---

---
layout: title
headline: "Ein Beispiel für one.design"
highlight: "Beispiel"
subline: "So sieht eine Präsentation aus"
illustration: "beispiel.png"
---

---
layout: split
mode: dark
headline: "Wenig Text,\nviel Luft"
bullets:
  - "Jede Folie hat eine klare Aussage"
illustration: "luft.png"
image_position: left
---
```

## Hell und dunkel (Modus)
Jede Folie ist hell (Standard) oder dunkel. Schreibe `mode: dark` in den Folienblock. Soll die ganze Präsentation dunkel sein, schreibe `mode: dark` in den Titel-Block am Anfang. Eine einzelne Folie kann den Modus dann mit `mode: light` wieder wechseln.

Was der Generator im Dunkelmodus automatisch macht: Hintergrund Petrol-Verlauf, Text weiß, Flächen schwarz mit 28 Prozent Deckkraft, Hintergrundkreis im Akzent-Verlauf (hellgrün nach türkis), Illustrationen werden weiß gezeichnet, Badges behalten ihre schwarzen Linien auf einer Verlaufsscheibe. Auf hellen Akzent-Flächen ist der Text schwarz, im Dunkelmodus weiß auf dunklerem Grün-Türkis.

Dramaturgie: Dunkle Folien für Kapitel, Umfragen, starke Aussagen und den Schluss. Nicht mehr als zwei bis drei helle und dunkle Folien am Stück.

## Layouts (`layout:`) und ihre Felder
Bestehend:
- `title`: headline, subline, illustration, highlight, optional cta_link + cta_text. Für Titelfolien.
- `wide_photos`: headline, intro, image_position (left/right), photos (Liste mit path und rotate), highlight.
- `chart_text`: number (große Zahl, steht über der Überschrift), headline, chart_image, chart_position (left/right), highlight, optional subtext.
- `three_columns`: headline, columns (Liste mit title, icon, items), highlight.
- `full_photo`: headline, intro, photos (genau ein Foto), highlight. Foto randabfallend.
- `photo_grid`: headline, intro, photos (2 bis 4), highlight.
- `photo_top`: headline, intro, photos, highlight. Foto oben, Text darunter.
- `team_grid`: headline, illustration, people (Liste mit image, name, title), highlight.

Neu in 0.11:
- `split`: Bild und Text 50/50. headline, intro oder bullets (Liste), illustration oder photo, image_position (left/right), label (kleine Zeile in Farbe, zum Beispiel "Kapitel 2"), size. Mit `size: large` wird daraus die Kapitel- oder Schlussfolie mit großer Überschrift. `chapter` und `closing` sind nur noch Kurznamen dafür.
- `cards`: zwei bis drei Karten, senkrecht versetzt. headline, cards (Liste mit title, text, badge, accent). Mit `accent: true` färbst du genau die Karte im Verlauf, die hervorgehoben werden soll.
- `circles`: bis zu vier versetzte Kreise. headline, items (Liste mit title, text, badge), accent (Nummer des Kreises im Verlauf).
- `numbers`: große Zahlen, jede Zahl samt Einheit in einer anderen Markenfarbe. headline, items (Liste mit number, label).
- `statement`: zentrierte Aussage. headline, subline, illustration (klein).
- `steps`: Treppe (2/3 der Breite) neben dem Text (1/3). headline, intro, steps (bis zu fünf, mit title, text, accent), text_position (right/left).
- `process`: Vorher und nachher als zwei Reihen. headline, before und after (jeweils title und steps als Liste).
- `list`: nummerierte Zeilen in verschiedenen Grüntönen neben dem Text. headline, intro, items (bis zu sechs, mit title, text oder nur Text), text_position (left/right).
- `laptop`: Laptop-Mockup mit Screenshot. headline, intro oder bullets, screenshot, image_position.
- `portrait`: rundes Porträt, Name und Rolle stehen unter dem Bild. image, name, role, headline, intro, image_position (left/right).
- `poll`: Umfragefolie. headline (die Frage, zwei Zeilen mit `\n`) und optional label (kleine Zeile in Farbe, zum Beispiel "Frage 1"). Keine Optionen, kein Bild.
- `wall`: Foto- oder Social-Wall, bis zu acht gleich große Kacheln. Die Spalten ergeben sich aus der Anzahl: 1, 2 und 3 Bilder nebeneinander, 4 als 2x2, 5 und 6 in drei Spalten, 7 und 8 in vier Spalten. Eine unvollständige letzte Reihe wird zentriert. headline (optional), photos (Dateinamen), columns (optional, überschreibt die Automatik).
- Geändert: `title` mit qr_code legt den Code unten rechts auf die Illustration (illustration_position: left/right). `full_photo` setzt den Text auf eine Box (box_position: bottom-left, bottom-right, top-left, top-right; hell weiß, dunkel dunkel transparent). `team_grid` hat die Überschrift links (1/3) und die Personen groß und versetzt verteilt rechts (2/3), people_position (left/right). `chart_text` im Dunkelmodus nimmt `chart_image_dark` (eigene Datei) oder hellt das Diagramm automatisch auf.
- Veraltet: `photo_top` wird wie `split` mit Foto gebaut. Nutze direkt `split` mit `photo:`.

Auf jeder Folie möglich: `mode` (light/dark), `badge` (Text neben dem Kreis unten rechts, ohne Angabe: Titel der Präsentation), `qr_code` (URL), `circle: off` (blendet den Hintergrundkreis aus, zum Beispiel wenn die Illustration einen eigenen Farbfleck hat).

Spiegeln: Bei allen Layouts mit zwei Seiten (Bild und Text, Treppe und Text, Liste und Text, Porträt und Text, Diagramm und Text) wählst du die Seite mit `image_position`, `text_position`, `chart_position`, `people_position` oder `illustration_position`. Das sind Optionen, keine eigenen Templates.

## Abwechslung bei den Layouts
Nutze nicht mehrmals hintereinander dasselbe Layout. Wechsle auch Bildseite (links/rechts) und Modus ab. Bei Fotofolgen wechsle zwischen `full_photo`, `photo_grid`, `photo_top`, `wall` und `wide_photos`. Echte Fotos eher groß, Illustrationen eher mit `split`, `chapter` oder `wide_photos`.

Bewährte Reihenfolge für einen Vortrag: Titel, Kapitelfolie mit Frage, Inhaltsfolien (`split`, `cards`, `numbers`), Umfrage (`poll`), Praxis (`steps`, `process`, `laptop`), Team (`portrait`), Schluss (`closing`).

## Bilder
Bilder werden nur mit dem Dateinamen angegeben (zum Beispiel `illu-kaffee.png`) und liegen im Ordner `assets/`. Fehlt eine Datei, setzt der Generator automatisch einen Platzhalter ein ("Illustration folgt", "Mockup folgt"). Die Präsentation lässt sich also immer bauen. Sag der Nutzerin, wenn noch Platzhalter drin sind.

Standard für Illustrationen und Badges: 1024 Pixel, transparenter oder weißer Hintergrund. Namen: `badge-<thema>.png` für kleine Symbole, `illu-<thema>.png` für freie Illustrationen. Ältere, kleinere Dateien (zum Beispiel 438 Pixel) wirken weich und sollten ersetzt werden.

## Regeln für Präsentationen
- Pro Folie genau ein Schlüsselwort als `highlight`, wörtlich wie in der Überschrift. Es bekommt den Kreidestrich.
- Überschriften kurz, möglichst zwei Zeilen. Setze den Zeilenumbruch selbst mit `\n` (in Anführungszeichen), so dass kein einzelnes Wort allein in der letzten Zeile steht.
- Wenig Text: kurze Stichpunkte statt Sätze, keine unklaren Abkürzungen (zum Beispiel "TMB"), keine Versprechen.
- Höchstens ein Verlaufs-Akzent (`accent`) pro Folie.
- Keine Rahmen und Linien um Flächen, keine runden Ecken. Ausnahmen: Laptop-Mockup und Porträt.
- Umfragefolien nutzen das Layout `poll`: die Frage in zwei Zeilen, dazu optional eine kleine farbige Zeile (`label`, zum Beispiel "Frage 1"). Keine Antwortoptionen, kein Bild.
- Dramaturgie für Vorträge: Hook mit Wiedererkennung, These, Bruch, Auflösung, Praxis, ein Merksatz zum Schluss. Live-Umfragen einplanen.
- Setze `badge` bei jeder Präsentation auf ein kurzes Stichwort zum Thema (zum Beispiel "Kaffeepause"), nie auf einen fremden Anlass wie "All Hands 2026". Dieselbe Angabe auf jeder Folie.
- Das Badge unten rechts und die Foliennummer unten links setzt der Generator automatisch. Auf der ersten Folie fehlen beide.
