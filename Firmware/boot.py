"""CircuitPython 11 / XIAO RP2040. Keep USB storage and serial available."""
import supervisor
import usb_midi

supervisor.set_usb_identification(manufacturer="Thimorrow", product="Sounddeck")
usb_midi.enable()
usb_midi.set_names(streaming_interface_name="Sounddeck MIDI",
                   in_jack_name="Sounddeck", out_jack_name="Sounddeck")
