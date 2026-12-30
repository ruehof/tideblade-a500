# Levelende: Endgegner geschwaecht, Sieg, Rueckkehr zum Titel; dazu Ueberkopfhieb und Sturz als Bild
import sys,time,functools; print=functools.partial(print,flush=True); sys.path.insert(0,'tools'); import uae
S=uae.boot(45); rd=lambda n,k=2,o=0:int.from_bytes(uae.mem(S[n]+o,k),'big',signed=True)
poke=lambda n,v,o=0,z='W':uae.ipc(f'DBG W {S[n]+o:x} {v:x}.{z}')
uae.tap('KEY_F'); time.sleep(.3); poke('WaveP',S['Waves1']+42,0,'L'); poke('CamX',2720); poke('hx',2660); time.sleep(.3); poke('PerfDrops',0); poke('PerfMax',0)
def grab(name,frames,t=6):
    e=time.time()+t
    while time.time()<e:
        uae.ipc('CFG pause_emulation=true')
        ok=rd('hfr') in frames
        uae.ipc('CFG pause_emulation=false')
        if ok: uae.shot(name); return True
        time.sleep(.01)
    return False
import re; E=dict(re.findall(r'(\w+)\tequ\t(\d+)',open('build/equ.i').read()))
uae.evt('KEY_D',1); time.sleep(.05); uae.evt('KEY_F',1); print('Hieb',grab('y0',range(int(E['HF_CHOP'])+2,int(E['HF_CHOP'])+4),1)); uae.evt('KEY_F',0); uae.evt('KEY_D',0)
poke('hhp',1); print('Sturz',grab('y1',range(int(E['HF_FALL'])+2,int(E['HF_FALL'])+4),9))
time.sleep(2.5); poke('Enemy1',3,14); poke('AutoPlay',1); t=time.time()
while time.time()-t<12 and rd('hst')!=7: time.sleep(.1)
time.sleep(1); uae.shot('y2'); print('Sieg',rd('hst')==7,'Leben',rd('Lives'),'Punkte',rd('Score'),'max',rd('PerfMax'),'verpasst',rd('PerfDrops'))
t=time.time()
while time.time()-t<10 and rd('Mode'): time.sleep(.2)
print('zurueck im Titel',rd('Mode')==0); time.sleep(.5); uae.shot('y3')
