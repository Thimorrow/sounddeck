# Switch numbering is row-major, as seen from above.
# K = USB keyboard (modifier, key), C = consumer control, M = Mac helper command.
# macOS: Command 8, Option 4, Shift 2, Control 1.
ACTIONS = (
    ("Mikro", "M", 0), ("Slack", "M", 1), ("T3 Code", "M", 2),
    ("Play/Pause", "C", 0xCD), ("Szene F13", "K", 0, 0x68),
    ("Marker F14", "K", 0, 0x69), ("Zurueck", "C", 0xB6),
    ("Weiter", "C", 0xB5), ("Screenshot", "K", 10, 0x21),
    ("Fokus F15", "K", 0, 0x6A), ("Loop F16", "K", 0, 0x6B),
    ("Stopp", "C", 0xB7),
)
RGB = False  # D10 stays low until the LED circuit is tested.
JINGLES = True
STEPS_PER_CLICK = 4  # EC11E variants may need 2.
DIRECTION = 1        # use -1 for reversed rotation
