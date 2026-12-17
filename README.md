# VØID COUNTER PICKER

Eigenständiger Windows-Prototyp für Overwatch 2 Counter-Auswahl.

## Start
1. Python 3.12 installieren.
2. `START_WINDOWS.bat` starten.
3. Das Skript installiert PySide6 und öffnet die App.

## EXE bauen
`BUILD_EXE.bat` ausführen. Das Ergebnis liegt danach unter `dist\VOID Counter Picker\`.

## Funktionen im aktuellen Stand
- Auswahl 5v5 / 6v6
- Rollenfilter Tank / Damage / Support
- Eigener Held aus der lokalen Porträtbibliothek auswählen
- Gegnerteam mit fünf oder sechs Helden zusammenstellen
- Counter-Empfehlungen aus einer lokalen, transparenten Regeldatei
- Vendetta und Hudson sind in der Damage-Auswahl enthalten
- 55 mitgelieferte Heldenporträts sowie originale VØID-Logos, Windows-Icon und Installer-Hintergrund aus den bereitgestellten ZIP-Dateien

## Wichtiger Datenhinweis
Die mitgelieferte `assets/counter_rules.json` enthält nur einen kleinen Startbestand kuratierter Matchup-Regeln. Es gibt noch keine vollständige oder statistisch validierte Counter-Datenbank, keine Live-Meta-Daten und keine offiziellen Winrates. Für Matchups ohne Regel zeigt die App bewusst keine erfundene Empfehlung an.

Die Rollenzuordnung neuer bzw. nicht eindeutig klassifizierter Helden ist in `assets/heroes.json` gepflegt. Nicht zugeordnete Helden erscheinen im Gegner-Auswahlbereich, aber nicht in einem Rollenfilter, bis ihre Rolle ergänzt wurde.

Heldenbilder und zugehörige Rechte verbleiben bei Blizzard Entertainment. Quelle laut mitgelieferter Manifestdatei: https://overwatch.blizzard.com/de-de/heroes/

## Branding
Die originalen VØID-Markenassets liegen unter `assets/`: `void_access_logo_transparent.png`, `void_logo.png`, `void_icon.ico` und `void_installer_background.png`.


## Counter-Datenbank 0.3
- 55/55 Helden sind als Gegner-Ziel in der Datenbank abgedeckt.
- 157 gerichtete Matchup-Hinweise mit kurzer Begründung.
- Jede Regel enthält Stärke, Konfidenz, Quelle/Herleitung und Moduskennzeichnung.
- `assets/counter_database_info.json` dokumentiert Version, Scoring, Grenzen und Quellen.
- `high`/`medium` sind recherchierte bzw. klare Kit-Interaktionen; `low` kennzeichnet vorsichtige Fähigkeitsschlussfolgerungen.

Wichtig: 157 Matchups sind keine vollständige 55×55-Matrix. Nicht gelistete Paarungen werden nicht als neutral oder gleichwertig behauptet. Es gibt keine belastbaren getrennten 5v5-/6v6-Winrates; die Hinweise gelten vorläufig für beide Modi. Patch, Karte, Rang, Team-Synergie und Spieler-Skill verändern Matchups.

## Mode-getrennte statistische Top-Counter (0.4)
- Separater Datensatz für 5v5 und 6v6.
- Je Modus ist der veröffentlichte stärkste Counter für alle 55 gegnerischen Helden hinterlegt.
- Indexwerte sind Counter-Indizes, keine Winrates.
- Die vollständigen 55×55 Zahlenmatrizen und Rohdaten sind öffentlich nicht enthalten; deshalb ist dies keine unabhängige Vollvalidierung der gesamten Matrix.
- Quelle 5v5: https://www.counterwatch.gg/stats/overwatch/counters
- Quelle 6v6: https://www.counterwatch.gg/stats/overwatch/counters/6v6
- Methodik: https://www.counterwatch.gg/methodology

## Tests
- `CHECK_ASSETS.py`: Daten-/Roster-/Mode-Abdeckung.
- `tests_gui_smoke.py`: PySide6-GUI-Smoke-Test.
- GitHub Actions Workflow: `.github/workflows/windows-gui-smoke.yml` (Windows Server 2022, Python 3.12).
- Der Windows-GUI-Test wurde hier noch nicht ausgeführt; der Workflow muss auf GitHub laufen und grün werden.
