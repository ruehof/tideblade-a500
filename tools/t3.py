# Blitter-Warteschlange im schlimmsten Fall auslesen: t3.py Welle Sekunden
import sys,time,struct,functools; print=functools.partial(print,flush=True); sys.path.insert(0,'tools'); import uae
W,T=int(sys.argv[1]),float(sys.argv[2]); CAM=[100,480,860,1240,1620,2000,2380,2720]
S=uae.boot(45); rd=lambda n,k=2,o=0:int.from_bytes(uae.mem(S[n]+o,k),'big',signed=True)
def poke(n,v,z='W'): return uae.ipc(f'DBG W {S[n]:x} {v:x}.{z}')
uae.tap('KEY_F'); time.sleep(.3); poke('WaveP',S['Waves1']+6*W,'L'); poke('CamX',CAM[W]); poke('hx',CAM[W]-60); time.sleep(T)
import collections
best=None
for _ in range(25):
    uae.ipc('CFG pause_emulation=true'); q=uae.mem(S['Queue'],34*64); n=(rd('QTail',4)-S['Queue'])//34; L=[]
    for i in range(max(0,min(n,64))):
        e=q[i*34:i*34+34]; c0=struct.unpack('>H',e[:2])[0]; sz=struct.unpack('>H',e[32:])[0]; w=(sz&63) or 64; h=(sz>>6) or 1024; ch=bin(c0>>8&15).count('1'); d=struct.unpack('>I',e[20:24])[0]; L.append(({1:'Loeschen',3:'?',2:'Kopie',}.get(ch,'Maske' if c0&255==0xca else 'MaskeRechnen'),w,h//3 if ch<3 else h,w*h*max(ch,2)))
    t=sum(x[3] for x in L)
    if best is None or t>best[0]: best=(t,L,[rd('Enemy1',2,2)-CAM[W]+168,rd('Enemy2',2,2)-CAM[W]+168,rd('PerfLast')])
    uae.ipc('CFG pause_emulation=false'); time.sleep(.13)
print('Blittertakte',best[0],'= %.0f Zeilen'%(best[0]/227),best[2])
for x in best[1]: print(x)
P=uae.mem(S['ProfTab'],40); n=max(rd('PerfCnt',4),1); print([round(struct.unpack('>I',P[i*8:i*8+4])[0]/n) for i in range(5)],'Drops',rd('PerfDrops'),'von',n)
