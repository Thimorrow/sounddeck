"""Thimorrow Sounddeck B. CircuitPython 11, Seeed XIAO RP2040."""
import board
import busio
import digitalio
import keypad
import microcontroller
import neopixel_write
import supervisor
import time
import usb_hid
import usb_midi

import settings as cfg
from display import Display
from sounddeck import Deck, Scanner, ORDER


def device(page, usage):
    return next((d for d in usb_hid.devices if d.usage_page==page and d.usage==usage), None)


class Output:
    def __init__(self):
        self.keyboard = device(1,6)
        self.media = device(12,1)
        self.port = usb_midi.ports[1]
        self.pixel = digitalio.DigitalInOut(board.D10)
        self.pixel.switch_to_output(value=False)
        self.display = None
        self.bus = None
        try:
            self.bus = busio.I2C(board.D5,board.D4,frequency=400000)
            if self.bus.try_lock():
                try:
                    addresses = self.bus.scan()
                finally:
                    self.bus.unlock()
                for addr in (0x3c,0x3d):
                    if addr in addresses:
                        self.display = Display(self.bus, addr)
                        break
        except (ValueError,OSError,RuntimeError) as err:
            print("OLED:",err)

    def midi(self,status,n,v):
        self.port.write(bytes((status,n,v)))

    def action(self,a):
        if a[1]=="M":
            self.midi(0xBF,110,a[2])
            return
        if a[1]=="K":
            dev,report = self.keyboard,bytes((a[2],0,a[3],0,0,0,0,0))
        else:
            dev,report = self.media,bytes((a[2]&255,a[2]>>8))
        if dev is not None:
            try:
                dev.send_report(report)
            finally:
                dev.send_report(bytes(len(report)))

    def update(self,deck):
        if self.display:
            self.display.update(*deck.screen())
        if cfg.RGB:
            buf = bytearray(36)
            for k,idx in enumerate(ORDER):
                # GRB, intentionally dim. Do not rely on this as a power limiter.
                color = (5,16,0) if k in deck.down else (1,4,0)
                if deck.mode=="REC" and k==deck.target:
                    color = (0,12,0)
                buf[3*idx:3*idx+3]=bytes(color)
            neopixel_write.neopixel_write(self.pixel,buf)
        if deck.mode=="TEST":
            print(deck.screen())
        deck.dirty=False

    def refresh(self):
        if self.display:
            try:
                self.display.flush()
            except (OSError,RuntimeError) as err:
                print("OLED off:",err)
                self.display=None


def run():
    matrix=keypad.KeyMatrix(row_pins=(board.D0,board.D1,board.D2,board.D3),
        column_pins=(board.D6,board.D7,board.D8,board.D9),
        columns_to_anodes=True, interval=0.001, max_events=96, debounce_threshold=1)
    io=Output()
    queue=matrix.events
    event=keypad.Event()
    time.sleep(.12)
    start=set()
    while queue.get_into(event):
        if event.pressed:
            start.add(event.key_number)
        else:
            start.discard(event.key_number)
    # Any held key at startup enters input test, protecting against stuck contacts.
    test=bool(start-{12,13,15})
    deck=Deck(io,getattr(microcontroller,'nvm',None),test)
    scanner=Scanner(deck)
    for k in start:
        scanner.edge(k,True,0)
    was_connected=False
    last=supervisor.ticks_ms()
    now=0
    while True:
        t=supervisor.ticks_ms()
        now+=(t-last)&0x1fffffff
        last=t
        connected=supervisor.runtime.usb_connected
        try:
            if queue.overflowed or connected!=was_connected:
                was_connected=connected
                deck.silence()
                if connected and not test:
                    for status in (0xB0,0xB1):
                        io.midi(status,123,0)
                if queue.overflowed:
                    queue.clear()
                    matrix.reset()
                    deck=Deck(io,getattr(microcontroller,'nvm',None),True)
                    scanner=Scanner(deck)
            while queue.get_into(event):
                scanner.edge(event.key_number,event.pressed,now)
            if connected or test:
                scanner.poll(now)
            if deck.dirty:
                io.update(deck)
            io.refresh()
        except (OSError,RuntimeError) as err:
            print("USB:",err)
            # Never repeat a shortcut if a host disconnects mid-report.
            deck=Deck(io,None,True)
            scanner=Scanner(deck)
            test=True
            time.sleep(.05)
        time.sleep(.0005)


if __name__=="__main__":
    run()
