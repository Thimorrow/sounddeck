"""SSD1306 128x32. Flush a single dirty 32-byte block per iteration."""
class Display:
    def __init__(self, bus, address):
        self.bus, self.address = bus, address
        with open("font5x8.bin","rb") as f:
            self.font = f.read()
        self.frame = bytearray(512)
        self.sent = bytearray([255]*512)
        self.page = 0
        self.send(bytes((0,0xAE,0xD5,0x80,0xA8,31,0xD3,0,0x40,0x8D,0x14,
                         0x20,0,0xA1,0xC8,0xDA,2,0x81,0x84,0xD9,0xF1,
                         0xDB,0x40,0xA4,0xA6,0xAF)))

    def send(self,data):
        if not self.bus.try_lock():
            raise OSError("I2C busy")
        try:
            self.bus.writeto(self.address,data)
        finally:
            self.bus.unlock()

    def update(self, title, caption):
        self.frame[:] = bytes(512)
        for row,line in enumerate((title,caption)):
            scale = 2 if len(line)<=10 else 1
            x = max(0,(128-6*len(line)*scale)//2)
            for letter in line[:21]:
                start = 2+ord(letter)*5
                for bits in self.font[start:start+5]:
                    if scale == 1:
                        self.frame[256*row+x] = bits
                    else:
                        val = 0
                        for b in range(8):
                            if bits & (1<<b):
                                val |= 3<<(2*b)
                        for col in (x,x+1):
                            self.frame[256*row+col] = val & 255
                            self.frame[256*row+128+col] = val >> 8
                    x += scale
                x += scale

    def flush(self):
        if self.sent == self.frame:
            return
        i = self.page*32
        self.page = (self.page+1)%16
        data = self.frame[i:i+32]
        if data != self.sent[i:i+32]:
            x,y = i%128,i//128
            self.send(bytes((0,0x21,x,x+31,0x22,y,y)))
            self.send(b"\x40"+bytes(data))
            self.sent[i:i+32] = data
