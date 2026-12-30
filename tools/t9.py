# t9.py Level: laeuft ohne Gegner durch das ganze Level (Scrolling messen), besiegt den geschwaechten Endgegner, prueft den Uebergang ins naechste Level
import sys,time,functools; print=functools.partial(print,flush=True); sys.path.insert(0,'tools'); import uae
LV=int(sys.argv[1]); N=f'x{LV}'; S=uae.boot(45); rd=lambda n,k=2,o=0:int.from_bytes(uae.mem(S[n]+o,k),'big',signed=True); poke=lambda n,v,z='W',o=0:uae.ipc(f'DBG W {S[n]+o:x} {v:x}.{z}')
def warten(c,t):
    e=time.time()+t
    while time.time()<e:
        if c(): return True
        time.sleep(.03)
    return False
time.sleep(.3); [uae.tap('KEY_D') for _ in range(LV-1)]; uae.tap('KEY_F')
if LV>1: uae.warp(True); print('geladen',warten(lambda:rd('LoadReq')==0 and rd('Mode')==1 and rd('CurLevel')==LV-1,40)); uae.warp(False)
time.sleep(.3); w=rd('LWaves',4); poke('WaveP',w+42,'L'); poke('PerfMax',0); poke('PerfDrops',0); f=rd('Frame'); uae.evt('KEY_D',1); k=0; c=0
if len(sys.argv)<3: poke('CamX',940); poke('hx',882)       # mit zweitem Parameter: ganzes Level laufen, sonst nur ueber die Naht bei 1024
while c<(2650 if len(sys.argv)>2 else 1100) and rd('Frame')-f<1600:
    c=rd('CamX')
    if c>(960,1015,1030)[min(k,2)] and k<3: uae.shot(f'{N}{k}'); k+=1
    time.sleep(.03)
uae.evt('KEY_D',0); print('Lauf bis Kamera',c,'max',rd('PerfMax'),'verpasst',rd('PerfDrops'),'von',rd('Frame')-f)
poke('CamX',2712); poke('hx',2654); uae.evt('KEY_D',1); time.sleep(.4); uae.evt('KEY_D',0); print('Endgegner da',warten(lambda:rd('Enemy1')>0,12)); poke('Enemy1',3,'W',14); poke('Lives',2); LV==1 and poke('EDefs',92,'W',72);       # der Autopilot schlaegt erst ab 96 zu, der Ankermann bleibt bei 97 bis 99 stehen
poke('Score',1234); poke('AutoPlay',1); uae.warp(True); print('Sieg',warten(lambda:rd('hst')==7 or not poke('hhp',96),25)); uae.warp(False); poke('AutoPlay',0); print('Autopilot aus, Zaehler',rd('ModeT')); time.sleep(1); uae.shot(N+'w')
p=rd('Score'); print('Punkte',p,'max',rd('PerfMax'),'verpasst',rd('PerfDrops'))
if LV<3: print('laedt weiter',warten(lambda:rd('CurLevel')==LV,12)); uae.warp(True); print('naechstes Level',warten(lambda:rd('Mode')==1 and rd('CurLevel')==LV and rd('hst')==0 and rd('hhp')==96 and rd('MsgT')>0,40)); uae.warp(False); print('Level',rd('CurLevel')+1,'Punkte',rd('Score'),'Leben',rd('Lives'),'mitgenommen',rd('Score')==p and rd('Lives')==2)
else: print('Titel',warten(lambda:rd('Mode')==0,12))
time.sleep(.6); uae.shot(N+'n')
