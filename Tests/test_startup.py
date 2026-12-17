"""Simulate the complete controller loop at a timer wrap, without injecting Mac keys."""
import os,sys,types,runpy,unittest
from unittest.mock import patch
from pathlib import Path
F=Path(__file__).resolve().parents[1]/'Firmware'
os.chdir(F)
sys.path.insert(0,str(F))
class Done(Exception):pass

def simulate(test):
    def ns(**kw):return types.SimpleNamespace(**kw)
    hid=[]; midi=[]; displays=[]; pins=[]; boot=[]
    class Bus:
        def __init__(self,*args,**kwargs):pins.append(args)
        def try_lock(self):return True
        def unlock(self):pass
        def scan(self):return [60]
        def writeto(self,addr,data):displays.append(data)
    class Clock:
        n=0
        def tick(self):
            self.n+=1
            if self.n>300:raise Done()
            return (self.n-45)&0x1fffffff
    clock=Clock()
    events={10:(3,True),29:(3,False),54:(14,True),74:(14,False),108:(0,True),148:(0,False)}
    if test:events[0]=(11,True)
    class Matrix:
        overflowed=False
        def __init__(self,**kw):
            pins.extend([kw['row_pins'],kw['column_pins']])
            assert kw['columns_to_anodes']
            self.events=self
        def get_into(self,event):
            if clock.n not in events:return False
            event.key_number,event.pressed=events.pop(clock.n)
            return True
    board=ns(**{'D'+str(i):i for i in range(11)})
    mods=dict(board=board,busio=ns(I2C=Bus),digitalio=ns(DigitalInOut=lambda p:ns(switch_to_output=lambda value:pins.append((p,value)))),
              usb_hid=ns(devices=[ns(usage_page=i,usage=j,send_report=hid.append) for i,j in [(1,6),(12,1)]]),
              usb_midi=ns(ports=[None,ns(write=midi.append)],enable=lambda:None,set_names=lambda **kw:boot.append(kw)),
              microcontroller=ns(nvm=bytearray(4096)),neopixel_write=ns(),
              keypad=ns(KeyMatrix=Matrix,Event=ns),
              supervisor=ns(runtime=ns(usb_connected=True),ticks_ms=clock.tick,set_usb_identification=lambda **kw:boot.append(kw)))
    with patch.dict(sys.modules,mods),patch('time.sleep',lambda s:None):
        runpy.run_path(str(F/'boot.py'),run_name='__main__')
        try:runpy.run_path(str(F/'code.py'),run_name='__main__')
        except Done:pass
    assert boot[0]['product']=='Sounddeck'
    assert pins==[(0,1,2,3),(6,7,8,9),(10,False),(5,4)]
    assert displays and not events
    return hid,midi

class Start(unittest.TestCase):
    def test_start_play_mode_note_and_release(self):
        h,m=simulate(False)
        self.assertEqual(h,[bytes([205,0]),bytes(2)])
        self.assertEqual(m[-2:],[bytes([144,60,100]),bytes([128,60,0])])
    def test_held_key_blocks_output(self):
        self.assertEqual(simulate(True),([],[]))
