# Sounddeck · Montageentwurf

[Montageansicht](../assets/Assembly.png) · [Baugruppe](../CAD/Sounddeck.step) · [Prüfprotokoll](Montagepruefung.txt)

Die geneigte Oberseite ist 97 × 87 mm groß. Der Boden steht waagerecht, das Bedienfeld steigt nach hinten um 7°. Die 80 × 80 mm große Platine liegt auf Stützen und wird seitlich geführt. Vier Anschläge des Deckels begrenzen den Hub nach oben. Bei 1,6 mm Platinenstärke bleiben nominal 0,15 mm Höhenspiel. Die vier M3×16-Schrauben liegen außerhalb der Platine. Der vorherige Entwurf ohne Boden war 86 mm breit. Für die Befestigung kamen je Seite 5,5 mm hinzu. Der Boden reicht 2 mm tiefer als beim vorherigen Entwurf.

## Vor dem Druck

- Die drei Druckteile liegen als Top.step, Bottom.step und Knob.step im [Produktionsordner](../production/). Der Deckel ist im Montagewinkel exportiert. Im Slicer die Oberseite zum Druckbett ausrichten und die Ausschnitte kontrollieren. Der Boden steht mit der Außenseite auf dem Bett.
- Das Gehäuse nimmt vier der sechs Schrauben und vier Gewindeeinsätze des Kits auf. Für die Schraubenköpfe sind Ø 5,5 × 3 mm angenommen, der Freiraum hat Ø 6,7 mm. Im CAD sind Gewinde durch glatte Hüllkörper ersetzt. Die Einsatzbohrung von 4,5 mm ist vorläufig. Länge des Sitzes 5,35 mm. Außendurchmesser und Länge der echten Einsätze sowie die Schraubenköpfe nachmessen. 
- Passprobe.stl enthält fünf beschriftete Bohrungen von 3,5 bis 4,7 mm. Zuerst eine zum tatsächlichen Einsatz und zur Herstellerempfehlung passende Bohrung mit demselben Druckmaterial und Profil testen. Falls nötig den Sitz im CAD vor dem Druck anpassen. Das Muster prüft nur die Gewindeeinsätze.
- Die dunkle Displayabdeckung ist nur in der Vorschau simuliert. Kein zusätzliches Kaufteil. Die Funktion der LED-Kette und der Druckknopf sind physisch ungetestet. Beim Kreuzstempel überschneiden sich die Modelle von Kappe und Schalter um rund 1,19 mm³ je Taste. Das kann Klemmung sein, die tatsächliche Passung einer Kappe am Schalter muss vor dem Zusammenbau geprüft werden.

## Montage

1. Vier Einsätze von innen in die Deckelaufnahmen setzen. Die Unterseite der Einsätze muss bündig liegen. Elektronik dabei getrennt halten.
2. Die bestückte Platine ohne Tastenkappen und Drehknopf in den Boden setzen. Überstehende Drähte und Lötstellen auf Freigang prüfen. USB-C zeigt nach hinten. Der XIAO muss flach aufliegen. Der angenommene Abstand von der Platinenoberseite zur Unterseite der OLED-Platine beträgt 6,3 mm. Am echten Modul vor dem Löten abgleichen.
3. Deckel parallel zur Platine aufsetzen. Prüfen, ob der OLED-Ausschnitt, die Schalter und die Reglerachse frei liegen. Bei Widerstand nicht mit den Schrauben zusammenziehen. Vier Schrauben von unten über Kreuz anlegen.
4. Tastenkappen und Regler aufsetzen. Alle Tasten einzeln betätigen. Drehknopf drehen und drücken, USB-Kabel einstecken und auf Kippeln prüfen.

## Umfang der Prüfung

KiCad liefert den Platinenkörper (1,51 mm Kern, 1,6 mm nominal mit Kupfer) und alle 16 Dioden. Die übrigen Teile verwenden die [Referenzmodelle](Quellen.md). Die neue Bohrung für die Kunststoffstifte ist 1,9 mm groß. TestMontage.py prüft die Gehäuseteile, 4,2 mm Tastenhub mit je 0,25 mm seitlicher Reserve, Schrauben, Einsätze, den Platz für einen 13 × 7 mm USB-Steckerkörper und die Bauteile. Baugruppe.py prüft den Regler mit 2 mm Hub. Das ersetzt keine Druckprobe. Lötzinn, Verzug, Gewindekräfte und individuelle Kabelgehäuse sind nicht abgebildet.

