# Testlauf. Aufruf: t2.py Sekunden Welle(0-7) Autopilot(0/1) Bildpraefix
import sys,time,struct,functools; print=functools.partial(print,flush=True); sys.path.insert(0,'tools'); import uae
T,W,A,N=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
CAM=[100,480,860,1240,1620,2000,2380,2720]
S=uae.boot(45); rd=lambda n,k=2,o=0:int.from_bytes(uae.mem(S[n]+o,k),'big',signed=True)
def poke(n,v,z='W'): return uae.ipc(f'DBG W {S[n]:x} {v:x}.{z}')
uae.tap('KEY_F'); time.sleep(.3); poke('AutoPlay',A)
if W: c=CAM[W]; poke('WaveP',S['Waves1']+6*W,'L'); poke('CamX',c); poke('hx',c-60)
time.sleep(.3)
for v in ('PerfMax','PerfDrops'): poke(v,0)
print('Start',rd('CamX'),rd('PerfDrops')); t=time.time(); seen=set(); k=0; H={}
while time.time()-t<T:
    m,c,e,hs=rd('Mode'),rd('CamX'),rd('Enemy1'),rd('hst'); es=rd('Enemy1',2,6); key=(e,es,hs)
    if m==0: print('Titel nach %.0f s'%(time.time()-t)); break
    if key not in seen and k<16 and rd('Enemy1',2,2)-c<150: seen.add(key); uae.shot(f'{N}{k}'); print(N,k,'Cam',c,'E',e,'Zustand',es,'Heldin',hs,'hp',rd('hhp'),rd('Enemy1',2,14),'L',rd('Lives'),'max',rd('PerfMax'),'drops',rd('PerfDrops')); k+=1
    time.sleep(.12)
P=uae.mem(S['ProfTab'],40); n=max(rd('PerfCnt',4),1)
print('Ende: Mode',rd('Mode'),'Cam',rd('CamX'),'hp',rd('hhp'),'L',rd('Lives'),'E',rd('Enemy1'),rd('Enemy1',2,14),'Score',rd('Score'),'| Mittel %.0f'%(rd('PerfSum',4)/n),'Max',rd('PerfMax'),'Verpasst',rd('PerfDrops'),'Bilder',n)
