# Thimorrow Sounddeck · Schaltplan B · ausschließlich Kit-Teile

[Schaltplan als PDF](../Sounddeck.pdf) · [KiCad-Projekt](../PCB/Hackpad.kicad_pro) · [Stückliste](../Stueckliste.csv)

## Platinenlayout B

[KiCad-Platine](../PCB/Hackpad.kicad_pcb) · [Vorderseite](../PCB-top.png) · [Rückseite](../PCB-bottom.png) · [Prüfbericht](../Layoutpruefung/DRC.txt)

80 × 80 mm, 1,6 mm dick, zwei Kupferlagen und beidseitige Masseflächen. Leiterbahnen für Signale sind 0,20 mm breit, die Versorgung von LEDs und Masse 0,42 mm. 41 Durchkontaktierungen mit 0,30 mm Bohrung. Die Positionen stammen aus dem 7°-Entwurf. Das Routing entstand mit Freerouting 2.6.0 und wurde in KiCad 10.0.9 nach dem Füllen der Masseflächen geprüft. Die KiCad-Renderings zeigen nur die verfügbaren Bauteilmodelle.

SW1 bis SW12 verlaufen zeilenweise von links oben nach rechts unten. LED1 bis LED4 laufen von links nach rechts, LED5 bis LED8 in Gegenrichtung und LED9 bis LED12 wieder nach rechts. Von unten ist die Anordnung gespiegelt. Auf die wechselnde Orientierung der LEDs und die Kathodenmarkierung der 16 Dioden achten. Beide Bauteiltypen sitzen hinten. XIAO, OLED, EC11E und MX-Schalter sitzen vorne. XIAO flach montieren, da sich das OLED darüber befindet.

Die lokalen LED-Lötflächen wurden nach außen versetzt und gekürzt, damit die Fräskante 0,5 mm Abstand zum Kupfer hält. Die Druckkontakte am Drehgeber haben Langlöcher, um den Unterschied zwischen Standard-Footprint und Hack-Club-Modell auszugleichen. Die Daten in Layoutpruefung/Gerber sind Prüfexporte. Keine Fertigungsfreigabe. Der [Montageentwurf](Montage.md) hält die Platine zwischen Boden und Deckel. Die Schrauben liegen außerhalb der Leiterplatte. Die KiCad-Geometrie und alle 16 Dioden sind in der Baugruppe enthalten. Für die Führungsstifte der MX-Schalter wurden die 24 nicht durchkontaktierten Bohrungen auf 1,9 mm erweitert. Vor Bestellung insbesondere LED-Padauflage, Fräserdurchmesser, OLED-Stifthöhe und -Reihenfolge sowie den tatsächlichen Sitz der Teile prüfen.

Die [Firmware](../Firmware/) verwendet alle 12 Tasten, die vierte Matrixzeile für den Drehgeber und D10 für die optionale Beleuchtung. [Einrichtung, Belegung und Testablauf](../Bedienung.md).

## Pinbelegung des Seeed XIAO RP2040

| XIAO | Signal | Aufgabe |
| --- | --- | --- |
| D0, D1, D2 | ROW0 bis ROW2 | Tastenreihen von oben nach unten |
| D3 | ROW3 | Gemeinsamer Kontakt C und Druckkontakt S2 des EC11E |
| D4, D5 | SDA, SCL | OLED an 3,3 V mit I²C-Pull-ups auf dem Modul |
| D6 bis D9 | COL0 bis COL3 | Eingänge mit Pull-up, von links nach rechts |
| D10 | RGB_IN | Daten direkt an DIN der ersten LED |

Die Firmware aktiviert nur eine Zeile gleichzeitig mit Low. Die übrigen Zeilen bleiben hochohmig. Eine gedrückte Taste zieht ihre Spalte über eine Diode auf Low. D1 bis D12 zeigen mit dem Ring zur jeweiligen Zeile. D13 bis D15 zeigen mit dem Ring zu A, B und S1 des Drehgebers. Die elektrisch vierte Reihe liefert die beiden Drehgebersignale und den Druckkontakt. Ihr vierter Platz bleibt frei. A und B bei jedem Durchlauf zusammen lesen und per Quadratur auswerten. Nur Tasten und Druckkontakt als Taster entprellen. Schnelle Drehungen bei laufenden OLED-Updates und LED-Ausgaben testen.

## Komponenten und Grenzen

Die Stückliste umfasst die Elektronik auf der Platine. J1 bezeichnet den vierpoligen Anschluss für das OLED mit der Reihenfolge GND, VCC, SCL, SDA. Vor dem Layout die Beschriftung des konkreten Moduls und dessen Pull-ups prüfen. Die 12 weißen DSA-Kappen, der gedruckte Knopf, das Gehäuse und das Befestigungsmaterial sind mechanische Teile.

## Kit und Reserve

Die [Kit-Liste](https://hackpad.hackclub.com/parts) ist die Obergrenze. J1 steht für das mitgelieferte OLED samt seinen Anschlüssen. Die mechanischen Teile bleiben bei 12 weißen Kappen und höchstens sechs M3-Schrauben und sechs Gewindeeinsätzen. Der Knopf wird zusammen mit dem Gehäuse gedruckt. Keine separate Scheibe kaufen. Es bleiben vier Schalter, vier Kappen, vier Dioden, vier LEDs und ein Drehgeber in Reserve. Der Inhalt der Stückliste wird durch Pruefen.py gegen die Kit-Mengen geprüft.

## LED-Test vor Serienbestückung

D16 versorgt nur LED1 aus VBUS. Der Ring zeigt zur Versorgung von LED1. Die übrigen elf LEDs liegen direkt an VBUS. D16 senkt lastabhängig die Versorgung der ersten LED, damit sie den 3,3-V-Datenstrom eher erkennt. Sie ist kein garantierter Pegelwandler. Laut [Datenblatt, Abschnitt 10](https://cdn-shop.adafruit.com/product-files/4960/4960_SK6812MINI-E_REV02_EN.pdf) liegt die High-Schwelle bei 0,7 × VDD. Bei 5 V sind das 3,5 V. Außerdem kann die Spannung hinter D16 unter den charakterisierten Bereich von 4,5 bis 5,5 V fallen. Das Symbol PWR_FLAG kennzeichnet nur das versorgte Netz und ist kein Bauteil.

Für den ersten Funktionstest D16 und RGB weglassen und D10 auf Low halten. Danach stromlos D16, LED1 und LED2 einsetzen. Kurze Datenleitung, breite Versorgung und durchgehende Masse vorsehen. Bei geringer Helligkeit die Weitergabe an LED2, mehrere Kaltstarts und wechselnde Muster testen. Anschließend erst die restlichen LEDs ergänzen und mit laufendem OLED auf Flackern und Resets prüfen. Ohne separate Abblockkondensatoren bleibt die Stabilität offen. Bei Problemen die Beleuchtung weglassen. Die Tastaturfunktionen hängen nicht von der LED-Kette ab. Das Hack-Club-Footprint führt die LED-Pads bereits auf B.Cu.

Nur USB-Versorgung vorgesehen. Vor dem Betrieb das verfügbare Strombudget von Anschluss und Modul prüfen, die LED-Helligkeit begrenzen und die Stromaufnahme messen. Die 5-V-Leitung des XIAO nicht zusätzlich extern einspeisen. Erst nach Platzierung, Routing, DRC und Abgleich mit dem Gehäuse Fertigungsdaten erzeugen.

Der Schaltplan wurde mit KI-Unterstützung erstellt. Die elektrische Regelprüfung und der Abgleich der exportierten Netzliste mit den Pads sind Softwaretests. Ein Hardwaretest steht aus.
