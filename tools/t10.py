# t10.py: Ladezeiten bei Originaltempo: Level 3 vom Titel aus, danach wieder Level 1
import sys,time,functools; print=functools.partial(print,flush=True); sys.path.insert(0,'tools'); import uae
S=uae.boot(45); rd=lambda n,k=2:int.from_bytes(uae.mem(S[n],k),'big',signed=True); poke=lambda n,v:uae.ipc(f'DBG W {S[n]:x} {v:x}.W')
uae.ipc('CFG floppy_speed=100')
def lade(lv):
    t=time.time(); b=False
    while time.time()-t<60:
        if rd('CurLevel')==lv-1 and rd('LoadReq')==0 and rd('Mode')==1 and rd('MsgT')>0: print('Level',lv,'geladen nach',round(time.time()-t,1),'s bei Originaltempo'); break
        if not b and time.time()-t>6: uae.shot(f'l{lv}a'); b=True
        time.sleep(.05)
    else: print('Level',lv,'NICHT geladen')
    poke('PerfDrops',0); poke('PerfMax',0); time.sleep(1.5); uae.shot(f'l{lv}b'); print('  danach: max',rd('PerfMax'),'verpasst',rd('PerfDrops'))
time.sleep(.3); uae.tap('KEY_D'); uae.tap('KEY_D'); uae.tap('KEY_F'); lade(3)
poke('MsgT',0); poke('LoadReq',1); lade(1)
