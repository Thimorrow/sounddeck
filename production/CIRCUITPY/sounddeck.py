"""Pure state machine. All timing in integer milliseconds."""
import settings as cfg

NOTES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
DEFAULTS = ((67,60),(60,64,67),(60,72),(64,67),(69,67,64),(72,67),
            (67,64),(64,69),(72,72),(60,67),(60,64,67,64),(67,64,60))
ORDER = (0,1,2,3,7,6,5,4,8,9,10,11)
# Mechanical quadrature contacts, invalid 2-bit transitions deliberately ignored.
GRAY = (0,1,-1,0, -1,0,0,1, 1,0,0,-1, 0,-1,1,0)


def pack(tunes):
    data = bytearray(b"SD01")
    for tune in tunes:
        data.extend(bytes(tune) + bytes(6-len(tune)))
    data.append(sum(data) & 255)
    return data


def restore(storage):
    if storage is not None and len(storage) >= 77:
        data = storage[:77]
        if (data[:4] == b"SD01" and sum(data[:-1]) & 255 == data[-1]
                and all(n == 0 or 36 <= n <= 95 for n in data[4:76])):
            return [tuple(n for n in data[i:i+6] if n) for i in range(4,76,6)]
    return list(DEFAULTS)


class Deck:
    def __init__(self, io, storage=None, diagnostic=False):
        self.io, self.storage = io, storage
        self.tunes = restore(storage)
        self.mode = "TEST" if diagnostic else "DECK"
        self.octave = 4
        self.held = {}
        self.down = set()
        self.target = None
        self.buffer = []
        self.chord = False
        self.song = ()
        self.sounding = None
        self.deadline = 0
        self.message = "Taste testen" if diagnostic else "Bereit"
        self.dirty = True

    def say(self, text):
        self.message = text
        self.dirty = True

    def silence(self):
        for note in self.held.values():
            self.io.midi(0x80,note,0)
        self.held.clear()
        if self.sounding is not None:
            self.io.midi(0x81,self.sounding,0)
        self.sounding, self.song = None, ()

    def preview(self, notes, now):
        if self.sounding is not None:
            self.io.midi(0x81,self.sounding,0)
        self.sounding, self.song, self.deadline = None, notes, now
        self.tick(now)

    def tick(self, now):
        if now < self.deadline:
            return
        if self.sounding is not None:
            self.io.midi(0x81,self.sounding,0)
            self.sounding = None
        if self.song:
            self.sounding, self.song = self.song[0], self.song[1:]
            self.io.midi(0x91,self.sounding,82)
            self.deadline = now + 155

    def turn(self, delta):
        if self.mode == "TEST":
            self.say("Rechts" if delta > 0 else "Links")
        elif self.mode == "DECK":
            self.io.action(("Volume","C",0xE9 if delta > 0 else 0xEA))
            self.say("Lauter" if delta > 0 else "Leiser")
        else:
            self.octave = max(2,min(6,self.octave+delta))
            self.say("Oktave %d" % self.octave)

    def finish(self, now):
        self.mode = "DECK"
        if not self.buffer:
            self.say("Abgebrochen")
            return
        tune = tuple(self.buffer)
        self.tunes[self.target] = tune
        self.say("Nur bis Neustart")
        if self.storage is not None and len(self.storage) >= 77:
            data = pack(self.tunes)
            try:
                if self.storage[:77] != data:
                    self.storage[:77] = data
                if self.storage[:77] == data:
                    self.say("Gespeichert")
            except (OSError, RuntimeError, ValueError):
                pass
        self.preview(tune,now)

    def key(self, k, pressed, now):
        if k not in range(12) and k != 14:
            return
        if (k in self.down) == pressed:
            return
        if pressed:
            self.down.add(k)
        else:
            self.down.discard(k)
        self.dirty = True
        if self.mode == "TEST":
            self.say(("Knopf" if k==14 else "SW%d"%(k+1)) + (" an" if pressed else " aus"))
            return
        if k == 14:
            if pressed:
                self.chord = False
            elif not self.chord:
                self.silence()
                if self.mode == "REC":
                    self.finish(now)
                else:
                    self.mode = "MIDI" if self.mode == "DECK" else "DECK"
                    self.say("Oktave %d"%self.octave if self.mode == "MIDI" else "Bereit")
            return
        if not pressed:
            if k in self.held:
                self.io.midi(0x80,self.held.pop(k),0)
            return
        if 14 in self.down:
            self.chord = True
            if self.mode == "DECK":
                self.silence()
                self.mode, self.target, self.buffer = "REC", k, []
                self.say(cfg.ACTIONS[k][0])
            return
        if self.mode == "DECK":
            self.io.action(cfg.ACTIONS[k])
            self.say(cfg.ACTIONS[k][0])
            if cfg.JINGLES:
                self.preview(self.tunes[k],now)
        else:
            n = 12*(self.octave+1)+k
            if self.mode == "REC":
                if len(self.buffer) >= 6:
                    self.say("Voll: druecken")
                    return
                self.buffer.append(n)
            self.held[k] = n
            self.io.midi(0x90,n,100)
            self.say(NOTES[k]+str(self.octave))

    def screen(self):
        if self.mode == "REC":
            return "REC %02d   %d/6"%(self.target+1,len(self.buffer)),self.message
        return ("MIDI   OKT %d"%self.octave if self.mode=="MIDI" else self.mode),self.message


class Scanner:
    def __init__(self, deck):
        self.deck = deck
        self.raw = [False]*16
        self.changed = [0]*16
        self.phase = self.steps = 0

    def edge(self,k,pressed,now):
        if k in (12,13):
            bit = 1 << (k-12)
            new = self.phase | bit if pressed else self.phase & ~bit
            if self.phase ^ new == 3:
                self.steps = 0
            self.steps += GRAY[self.phase*4+new]
            self.phase = new
            if abs(self.steps) >= cfg.STEPS_PER_CLICK:
                self.deck.turn((1 if self.steps>0 else -1)*cfg.DIRECTION)
                self.steps = 0
        elif k != 15:
            self.raw[k],self.changed[k] = pressed,now

    def poll(self,now):
        # Resolve knob presses before keys, and releases after them.
        for k in ((14,0,1,2,3,4,5,6,7,8,9,10,11) if self.raw[14]
                  else (0,1,2,3,4,5,6,7,8,9,10,11,14)):
            if (self.raw[k] != (k in self.deck.down) and now-self.changed[k]>=7):
                self.deck.key(k,self.raw[k],now)
        self.deck.tick(now)
