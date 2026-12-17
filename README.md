# VØID COUNTER PICKER 1.0.0

Eigenständige Windows-Desktop-Anwendung für Overwatch-Teamplanung und Counter-Analyse im VØID-Branding.

## Start unter Windows
1. Python 3.12 installieren.
2. `START_WINDOWS.bat` starten.

## Windows-EXE und Installer
1. `BUILD_EXE.bat` unter Windows ausführen (PyInstaller baut die Anwendung).
2. `VOID_COUNTER_PICKER.iss` mit dem Inno Setup Compiler (ISCC.exe) kompilieren.
3. Installer-Ausgabe: `installer_output/VOID_Counter_Picker_Setup_1.0.0.exe`.
4. GitHub Actions baut EXE und Installer automatisch und veröffentlicht beide als Workflow-Artefakt (30 Tage Aufbewahrung).

## Funktionen 1.0.0
- 5v5- und 6v6-Modus mit Teamgrößenbegrenzung.
- Rollenfilter Tank, Damage und Support.
- Auswahl des eigenen Helden und vollständige Gegneraufstellung.
- Team Builder für das eigene Team inklusive Duplikat- und Größenkontrolle.
- Team Counter Ranking über verfügbare mode-spezifische veröffentlichte Top-Counter.
- Qualitative Matchup-Hinweise bleiben getrennt von veröffentlichten Counter-Indizes.
- Rollenbalance-Bericht mit Hinweisen auf fehlende Rollen und unvollständige Teams.
- Evidenzbasierter Vergleich des eigenen Teams mit einem Counter-Kandidaten-Team.
- Matchup-Abdeckung, statistische Treffer und qualitative Treffer werden separat angezeigt.
- 55 Heldenporträts und originale VØID-Branding-Assets.

## Datenintegrität und Grenzen
- Die Matrix enthält 2.970 gerichtete Nicht-Spiegel-Paare pro Modus (5v5 und 6v6), insgesamt 5.940 Datenbankzeilen.
- Matrixzeilen sind ein vollständiges Pair-Index-Verzeichnis, keine 5.940 gemessenen statistischen Matchup-Werte.
- Es sind 55 veröffentlichte Top-Counter-Einträge je Modus und 157 kuratierte qualitative Regeln enthalten.
- Counter-Indizes sind keine Winrates oder Gewinnwahrscheinlichkeiten.
- Rollenbalance und Teamzusammenstellungs-Hinweise sind transparente taktische Heuristiken, keine gemessenen Synergiewerte.
- Fehlende Paarwerte werden nicht erfunden und nicht als neutral interpretiert.
- Öffentlich sichtbare Top-Counter-Daten ersetzen keine vollständigen Rohdaten oder unabhängige Vollvalidierung aller Paarungen.
- Patch, Karte, Rang, Spielstil und individuelle Ausführung können Matchups verändern.

## Datenquellen
- 5v5: https://www.counterwatch.gg/stats/overwatch/counters
- 6v6: https://www.counterwatch.gg/stats/overwatch/counters/6v6
- Methodik: https://www.counterwatch.gg/methodology
- Heldenreferenz: https://overwatch.blizzard.com/de-de/heroes/

## Tests
- `CHECK_ASSETS.py`: Roster, Porträts, Regeln, Top-Counter-Abdeckung und Matrixstruktur.
- `tests_team_intelligence.py`: Rollenbalance, Matchup-Abdeckung, Empfehlungen und Teamvergleich.
- `tests_gui_smoke.py`: PySide6-GUI-Start, Modi, Rollen, Gegnerauswahl, Team Builder und Ergebnisdarstellung.
- GitHub Actions führt alle Prüfungen auf Windows Server 2022 mit Python 3.12 aus.

## Release-Status
Dies ist der Release-Kandidat 1.0.0. Ein erfolgreicher lokaler Daten-/Syntax-Test ersetzt nicht den abschließenden Windows-CI-Lauf, einen echten Windows-EXE-Start oder die Installer-Prüfung. Diese müssen vor der Freigabe auf Windows bestätigt werden.


## Bedienkonzept (1.0.1 UI-Korrektur)
Der Spieler wählt ausschließlich den eigenen aktuell gespielten Helden und die gegnerische Aufstellung.
Es gibt keine Auswahl oder Zusammenstellung eines eigenen Teams. Counter-Empfehlungen beziehen sich
auf den ausgewählten Spieler-Helden, die gewählte Rolle und die gegnerischen Helden.
