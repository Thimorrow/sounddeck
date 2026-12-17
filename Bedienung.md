# Thimorrow Sounddeck · Inbetriebnahme

Die Firmware ist für die Platine B und den Seeed XIAO RP2040 ausgelegt. Die Tests laufen mit simulierter Matrix. USB-Erkennung, Tasten, Display, Drehgeber und LEDs müssen noch am aufgebauten Gerät geprüft werden.

## Erststart

1. Nur für den XIAO RP2040. Vorhandene Dateien auf CIRCUITPY sichern. Bei bereits installiertem CircuitPython 11 direkt zu Schritt 3.
2. BOOT am XIAO beim Anstecken über ein USB-Datenkabel halten. Sobald RPI-RP2 erscheint, die mitgelieferte Datei XIAO-11.0.0.uf2 auf dieses Laufwerk kopieren. Der Controller startet neu.
3. Den Inhalt von Firmware aus dem Projekt oder den Inhalt des Ordners CIRCUITPY aus dem Paket direkt auf CIRCUITPY kopieren. boot.py und code.py müssen auf der obersten Ebene liegen. Beim einzelnen Kopieren code.py zuletzt übertragen. Keine zusätzliche Bibliothek erforderlich.
4. Laufwerk auswerfen. Beim erneuten Anschließen SW12 unten rechts gedrückt halten. Das OLED zeigt TEST. Tasten einzeln drücken, Regler drücken und drehen. Es werden keine Shortcuts und Noten gesendet. Ohne OLED sind die Testmeldungen in der seriellen Konsole sichtbar. Ohne gedrückte Tasten neu anschließen, um normal zu starten.
5. Im Projektordner zunächst ./Mac/build.sh ausführen und dann die lokal signierte Mac/Sounddeck.app starten. Das Notensymbol mit SD zeigt die Verbindung an. Es gibt keinen Autostart. Im Menü lassen sich der lokale Klang abschalten und alle Töne stoppen. Die App öffnet ausschließlich Slack und T3 Code über die zugewiesenen Befehle. Die Mikrofontaste schaltet die Stummschaltung des Standard-Eingangs um, wenn der Treiber sie unterstützt. Das kann das Mikrofon auch wieder aktivieren. Der Status steht im Mac-Menü. Die App nimmt keinen Ton auf.

## Shortcuts

| Links | Mitte links | Mitte rechts | Rechts |
| --- | --- | --- | --- |
| 1 Mikrofon | 2 Slack | 3 T3 Code | 4 Play/Pause |
| 5 Szene · F13 | 6 Marker · F14 | 7 Voriger Titel | 8 Nächster Titel |
| 9 Bildschirmbereich · ⌘⇧4 | 10 Fokus · F15 | 11 Loop · F16 | 12 Stopp |

Drehen ändert die Systemlautstärke auf unterstützten Ausgabegeräten. Kurz drücken wechselt den Modus. Tasten 1 bis 3 brauchen die Mac-App. F13 bis F16 sind freie Tastenkürzel, die erst nach Zuordnung in der Ziel-App eine Aktion ausführen. Ob ein Player Stopp unterstützt, hängt vom Player ab. Das OLED zeigt den gesendeten Befehl, keine Bestätigung der Ziel-App.

## Musik und eigene Signale

Die zwölf Tasten spielen zeilenweise C, Cis, D, Dis / E, F, Fis, G / Gis, A, B, H. Auf dem OLED entspricht B dem deutschen H. Mehrere Tasten ergeben Akkorde. Der Regler schaltet zwischen Oktave 2 und 6. Moduswechsel beendet gehaltene Noten.

Im Shortcut-Modus den Regler gedrückt halten, eine Zieltaste antippen und den Regler loslassen. Im REC-Modus bis zu sechs Noten spielen. Ein weiterer Druck speichert die Tonfolge und spielt sie ab. Ohne Noten bricht er ab. Die Wiedergabe verwendet gleich lange Schritte. Wenn der Controller keinen beschreibbaren NVM-Speicher bereitstellt, zeigt das Gerät „Nur bis Neustart“. Für eine eigene Musik-App die Töne in der Mac-App abschalten. MIDI-Kanal 1 spielt Melodien, Kanal 2 die Signale. Kanal 16, Controller 110, Werte 0 bis 2 sind für die Mac-Befehle reserviert.

## Einstellungen und Hardwaretest

In settings.py sind die Belegung, JINGLES, RGB, DIRECTION und STEPS_PER_CLICK einstellbar. Bei umgekehrter Richtung DIRECTION auf -1 setzen. Falls jede zweite Rastung zählt, STEPS_PER_CLICK von 4 auf 2 ändern. Das OLED muss ein SSD1306 mit 128 × 32 Pixeln an 0x3C oder 0x3D sein. Vor dem Löten die echte Pinfolge und Pull-ups prüfen.

RGB ist standardmäßig aus. Zuerst den [LED-Test im Projekt](docs/Elektronik.md) durchführen. Für den Test RGB auf True setzen. Die Firmware sendet bewusst geringe Farbwerte und berücksichtigt die umgekehrte Reihenfolge in der mittleren Zeile. Das ersetzt keine Strommessung. Bei Problemen RGB wieder ausschalten und stromlos machen.

## Quellen und Entwicklung

- [CircuitPython für den Seeed XIAO RP2040](https://circuitpython.org/board/seeeduino_xiao_rp2040/), Version 11.0.0. Die UF2 enthält die Laufzeit. Das Sounddeck-Programm liegt separat in den Python-Dateien.
- [Adafruit font5x8.bin](https://github.com/adafruit/Adafruit_CircuitPython_framebuf/blob/main/examples/font5x8.bin), Lizenz in Firmware/LICENSE-framebuf.txt.
- Tests aus dem Projektordner mit python3 -B -m unittest discover -s Tests -v. Mac-App mit Mac/build.sh auf diesem Mac neu bauen. Lokaler Build für Apple Silicon, keine Apple-Notarisierung.
- Firmware und Mac-App wurden mit KI erstellt. Hardwaretests und eigene Anpassungen vor einer Einreichung dokumentieren.
