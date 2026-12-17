import os,sys,unittest,random,importlib.util,types
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
F=ROOT/'Firmware'
sys.path.insert(0,str(F))
os.chdir(F)
import settings as cfg
from sounddeck import Deck,Scanner,restore,pack,DEFAULTS,ORDER
from display import Display

class IO:
    def __init__(self):
        self.events=[]
        self.live=set()
    def action(self,a): self.events.append(a)
    def midi(self,s,n,v):
        self.events.append((s,n,v))
        key=s&15,n
        if s&240==144:
            assert key not in self.live
            self.live.add(key)
        else:
            self.live.remove(key)

class Bus:
    def __init__(self):self.data=[]
    def try_lock(self):return True
    def unlock(self):pass
    def writeto(self,addr,buf):
        assert addr==60 and len(buf)<=33
        self.data.append(bytes(buf))

class Test(unittest.TestCase):
    def setUp(self):
        self.mem=bytearray(4096)
        self.io=IO()
        self.d=Deck(self.io,self.mem)
        self.s=Scanner(self.d)
        self.t=0
    def hit(self,k):
        self.d.key(k,True,self.t)
        self.d.key(k,False,self.t+20)
        self.t+=40
    def test_all_shortcuts(self):
        for i in range(12):self.hit(i)
        self.assertEqual(tuple(a for a in self.io.events if type(a[0])==str),cfg.ACTIONS)
        self.d.tick(595)
        self.d.tick(750);self.d.tick(905)
        self.assertFalse(self.io.live)
    def test_chord_octave_and_mode(self):
        self.hit(14)
        for k in range(12):self.d.key(k,True,100)
        self.assertEqual(self.io.live,{(0,k) for k in range(60,72)})
        for _ in range(10):self.d.turn(1)
        self.assertEqual(self.d.octave,6)
        self.d.key(1,False,200)
        self.assertNotIn((0,61),self.io.live)
        self.hit(14)
        self.assertFalse(self.io.live)
        for k in range(12):self.d.key(k,False,300)
        self.assertFalse(self.io.live)
    def test_record_six(self):
        self.d.key(14,True,0);self.hit(1);self.d.key(14,False,50)
        self.assertEqual(self.io.events,[])
        for i in range(9):self.hit(i)
        self.hit(14)
        self.assertEqual(Deck(self.io,self.mem).tunes[1],tuple(range(60,66)))
        self.assertEqual(self.d.mode,"DECK")
        for t in range(600,1800,160):self.d.tick(t)
        self.assertFalse(self.io.live)
        self.assertEqual([n for s,n,v in self.io.events if s==145],list(range(60,66)))
    def test_cancel(self):
        self.d.key(14,True,0);self.hit(0);self.d.key(14,False,50)
        self.hit(14)
        self.assertEqual(self.d.tunes,list(DEFAULTS))
        self.assertFalse(any(self.mem))
    def test_flash_fallback(self):
        data=pack(DEFAULTS)
        data[5]^=1
        self.assertEqual(restore(data),list(DEFAULTS))
        self.assertEqual(restore(None),list(DEFAULTS))
        self.d.storage=None
        self.d.target=1;self.d.buffer=[60];self.d.finish(0)
        self.assertEqual(self.d.message,"Nur bis Neustart")
    def test_bounce(self):
        for t in range(5):self.s.edge(3,t%2==0,t);self.s.poll(t)
        self.s.poll(10);self.assertEqual(self.io.events,[])
        self.s.poll(12);self.s.poll(22)
        self.assertEqual(self.io.events.count(cfg.ACTIONS[3]),1)
    def test_encoder_both_directions(self):
        for k in (12,13,12,13,13,12,13,12):
            self.s.edge(k,not self.s.raw[k],0)
            self.s.raw[k]=not self.s.raw[k]
        self.assertEqual([e[2] for e in self.io.events],[233,234])
    def test_diagnostic(self):
        d=Deck(self.io,self.mem,True)
        for k in range(16):d.key(k,True,0);d.key(k,False,9)
        d.turn(1)
        self.assertEqual(self.io.events,[])
    def test_random(self):
        rng=random.Random(27)
        for t in range(6000):
            k=rng.choice([*range(12),14,14,14])
            self.d.key(k,k not in self.d.down,t*10)
            if t%13==0:self.d.turn(rng.choice([-1,1]))
            self.d.tick(t*10)
        self.d.silence()
        self.assertFalse(self.io.live)
    def test_oled(self):
        bus=Bus()
        panel=Display(bus,60)
        for title in ('DECK','REC 12   6/6','MIDI   OKT 4'):
            for a in cfg.ACTIONS:
                panel.update(title,a[0])
                for i in range(16):panel.flush()
                self.assertEqual(panel.sent,panel.frame)
                self.assertTrue(any(panel.sent))
    def test_usb_reports(self):
        mocks={n:types.SimpleNamespace() for n in ('board','busio','digitalio','keypad','microcontroller','neopixel_write','supervisor','usb_hid','usb_midi')}
        mod=importlib.util.spec_from_file_location('device_code',F/'code.py')
        dev=importlib.util.module_from_spec(mod)
        with patch.dict(sys.modules,mocks):
            mod.loader.exec_module(dev)
        io=dev.Output.__new__(dev.Output)
        log=[]
        io.keyboard=io.media=types.SimpleNamespace(send_report=log.append)
        io.port=types.SimpleNamespace(write=log.append)
        for a in cfg.ACTIONS:io.action(a)
        self.assertEqual(log[:3],[bytes([191,110,i]) for i in range(3)])
        self.assertIn(bytes([10,0,33,0,0,0,0,0]),log)
        for i in range(4,len(log),2):self.assertEqual(log[i],bytes(len(log[i-1])))
        self.assertEqual(ORDER,(0,1,2,3,7,6,5,4,8,9,10,11))
        with patch.object(cfg,'RGB',True):
            io.pixel=None;io.display=None
            dev.neopixel_write.neopixel_write=lambda pin,buf:log.append(buf)
            for k in range(12):
                self.d.down={k}
                io.update(self.d)
                self.assertEqual(log[-1].index(16),ORDER[k]*3+1)

if __name__=='__main__':unittest.main()
