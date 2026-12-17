# Thimorrow Sounddeck

Sounddeck has twelve keys. Press the orange knob and the same keys that open Slack or take a screenshot play a full octave over USB MIDI. Hold the knob and tap a shortcut to give it a tune of up to six notes.

![CAD render of the Sounddeck with white keys, black case and orange knob](assets/Sounddeck.png)

The images show the CAD model with simulated lighting and display graphics. The hardware hasn't been built yet.

## Using the controls

| Left | Centre left | Centre right | Right |
|---|---|---|---|
| Microphone | Slack | T3 Code | Play / pause |
| Scene · F13 | Marker · F14 | Previous track | Next track |
| Screenshot selection | Focus · F15 | Loop · F16 | Stop |

The knob adjusts volume in shortcut mode and octave in MIDI mode. The keys play C through B in semitone steps. A saved chime contains up to six notes. The controller sends MIDI over USB. Sound comes from a host instrument or the [Mac companion](Mac/Sounddeck.swift). F13–F16 need bindings in the target application. The microphone action requires a supported input device.

## Mechanical design

Four M3 screws run outside the 80 × 80 mm PCB. The printed base supports the board from underneath, and the lid limits its vertical movement. The deck measures 97 × 87 mm along its top and rises 7° towards the rear.

![Exploded CAD view of caps, knob, lid, inserts, electronics, base and screws](assets/Assembly.png)

[Complete STEP assembly](CAD/Sounddeck.step) · [Side view](assets/Side.png) · [Assembly guide in German](docs/Montage.md) · [Fit checks](docs/Montagepruefung.txt)

## Electronics

The first three matrix rows scan the twelve switches. The fourth reads both encoder phases and its push switch. This leaves D4 and D5 for the OLED and D10 for the LED data line.

[![KiCad schematic](assets/Schematic.png)](Sounddeck.pdf)

| Top | Bottom |
|---|---|
| ![Front of PCB](PCB-top.png) | ![Back of PCB](PCB-bottom.png) |

[KiCad project](PCB/Hackpad.kicad_pro) · [PCB](PCB/Hackpad.kicad_pcb) · [DRC report](Layoutpruefung/DRC.txt) · [Wiring and first power-up in German](docs/Elektronik.md)

## Bill of materials

| Quantity | Part |
|---:|---|
| 1 | Seeed Studio XIAO RP2040 |
| 1 | Custom two-layer PCB, 80 × 80 × 1.6 mm |
| 12 | MX-style switches |
| 12 | White DSA 1u keycaps |
| 16 | 1N4148 through-hole diodes, including D16 for LED1 |
| 12 | SK6812 MINI-E reverse-mount RGB LEDs |
| 1 | 0.91 inch SSD1306 OLED, 128 × 32, I²C, GND / VCC / SCL / SDA |
| 1 | EC11E rotary encoder with push switch |
| 4 | M3 × 16 mm screws |
| 4 | M3 heat-set inserts, verify against the kit |
| 1 each | Printed top, bottom and knob |

[Electronic parts by reference](Stueckliste.csv) · [Model credits and licenses](docs/Quellen.md)

## Files and first test

- [Board plots and drill files](production/gerbers.zip) and individual parts for [top](production/Top.step), [bottom](production/Bottom.step) and [knob](production/Knob.step).
- [Firmware source](Firmware/) and [CircuitPython 11 runtime](production/XIAO-11.0.0.uf2). The UF2 installs CircuitPython only. Copy the contents of [CIRCUITPY](production/CIRCUITPY/) onto the board after flashing. Hold the bottom-right key when reconnecting to enter input test mode.
- On macOS, run `./Mac/build.sh` with the Swift compiler installed. Open the resulting app. See [Bedienung.md](Bedienung.md) for all settings.
- Run `python3 -B -m unittest discover -s Tests -v` from the repository root for the simulated inputs and startup tests.

### Before fabrication

The LED chain is off by default. D16 lowers the first LED's supply, but this does not guarantee reliable 3.3 V signalling. Check the first two LEDs before populating the rest. Verify the OLED header height, USB plug clearance, switch stem fit and actual insert dimensions. The [test coupon](docs/Passprobe.stl) is for insert sizing only. CAD checks and the software tests do not establish physical fit or electrical reliability.
