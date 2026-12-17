# Geometrie und Herkunft

- Hack Club [KiCad Care Package](https://github.com/hackclub/hackpad/tree/6226561d156b6e80f7fbf388893d29b1c618d273/extras/kicad_care_package/3d_models) für den Seeed Studio XIAO RP2040 v26 und MX-Schalter SW_Cherry_MX_PCB. Der Kit-Link verweist auf Gateron Yellow. Das Cherry-Modell ist die MX-Referenz und keine Zusicherung der Schaltervariante.
- Hack Club [EC11E und Knurled Knob](https://github.com/hackclub/hackpad/tree/6226561d156b6e80f7fbf388893d29b1c618d273/extras/CAD%20models). Die endgültige orangefarbene Kappe wurde separat mit geraden Rillen konstruiert. Das Kit nennt nur den Drehgeber.
- [DSA 1u von anhthang](https://github.com/anhthang/dsa-keycap/tree/efc08d0a025057ede925347e8b07d85971778f2b) für alle 12 Kappen.
- [Stefan Hamminga, OLED 0.91 Zoll I²C](https://github.com/StefanHamminga/kicad-packages3D/blob/395108dcab363619c3c82ad00e060acd423aeeb7/Module.3dshapes/OLED_display_module_0.91in_128x32_I2C.step) als Module.step. Das separate Glasmodell OLED.step von [MichMich](https://github.com/MichMich/KiCad-SSD1306_OLED-0.91-128x32) wird nicht verwendet.
- KiCad 10.0.9, LED_SMD.3dshapes, LED_SK6812MINI-E_3.2x2.8mm_P1.5mm_ReverseMount.step für alle 12 LEDs.

Die STEP-Baugruppe nutzt die aufgeführten Referenzmodelle. Die DO-35-Dioden stammen aus KiCad. Die modifizierten MX- und EC11E-Footprints basieren auf KiCad 10.0.9. Die Änderungen an Führungsbohrungen und Druckkontakten sind in [Elektronik.md](Elektronik.md) beschrieben. Die LED-Pads und der XIAO-Aufdruck wurden für diese Platine angepasst.

[Hack Club MIT](licenses/HackClub.txt) · [DSA MIT](licenses/DSA.txt) · [KiCad-OLED](licenses/KiCad-OLED.txt) · [KiCad-Bibliotheken](https://www.kicad.org/libraries/license/) · [Adafruit-Font](../Firmware/LICENSE-framebuf.txt) · [CircuitPython](../production/LICENSE-CircuitPython.txt)
