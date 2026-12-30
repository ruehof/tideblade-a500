# Levelwahl: t8.py Level(1-3) Welle(0-7) Sekunden Bildpraefix [Autopilot 0/1]: laedt ueber das Titelbild, misst einen Kampfabschnitt
import sys,time,functools; print=functools.partial(print,flush=True); sys.path.insert(0,'tools'); import uae
LV,W,T,N=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; A=int(sys.argv[5]) if len(sys.argv)>5 else 1
S=uae.boot(45); rd=lambda n,k=2,o=0:int.from_bytes(uae.mem(S[n]+o,k),'big',signed=True); poke=lambda n,v,z='W',o=0:uae.ipc(f'DBG W {S[n]+o:x} {v:x}.{z}')
time.sleep(.3)
for _ in range(LV-1): uae.tap('KEY_D')
uae.shot(N+'t'); uae.tap('KEY_F'); t=time.time()
if LV>1:
    time.sleep(2.5); uae.shot(N+'l'); uae.warp(True)
    while time.time()-t<40 and not(rd('LoadReq')==0 and rd('Mode')==1 and rd('CurLevel')==LV-1): time.sleep(.2)
    uae.warp(False); print('geladen nach %.1f s (mit Turbo)'%(time.time()-t))
time.sleep(.3); poke('AutoPlay',A); CAM=[100,480,860,1240,1620,2000,2380,2720]; w0=rd('LWaves',4)
if W: poke('WaveP',w0+6*W,'L'); poke('CamX',CAM[W]-20); poke('hx',CAM[W]-80)
time.sleep(.2); uae.shot(N+'a'); poke('PerfMax',0); poke('PerfDrops',0); f0=rd('Frame'); t=time.time(); seen=set(); k=0
while time.time()-t<T:
    if rd('Mode')==0: print('Titel; Joy',hex(rd('Joy')),hex(rd('JoyOld')),'Tasten',[hex(i) for i,b in enumerate(uae.mem(S['Keys'],128)) if b],'letztes',last); break
    last=(rd('hst'),rd('hhp'),rd('Lives'),rd('ModeT'),rd('AutoPlay'),rd('Score'))
    e,es,hs=rd('Enemy1'),rd('Enemy1',2,6),rd('hst'); key=(e,es,hs)
    if key not in seen and k<8 and e and rd('Enemy1',2,2)<9999 and rd('Enemy1',2,2)-rd('CamX')<140: seen.add(key); uae.shot(f'{N}{k}'); print(N,k,'Cam',rd('CamX'),'E',e,rd('Enemy2'),'Zustand',es,'Heldin',hs,'hp',rd('hhp'),rd('Enemy1',2,14),'max',rd('PerfMax'),'verpasst',rd('PerfDrops')); k+=1
    if hs==7: time.sleep(1); uae.shot(N+'w'); print('SIEG'); break
    time.sleep(.1)
print('Ende Cam',rd('CamX'),'hp',rd('hhp'),'Leben',rd('Lives'),'Punkte',rd('Score'),'| max',rd('PerfMax'),'verpasst',rd('PerfDrops'),'von',rd('Frame')-f0)

if 'Snap' in S and S['e_SIZE']:
    import struct; n=S['e_SIZE']; m=uae.mem(S['Snap'],2*n+10+130); w=lambda o:struct.unpack_from('>h',m,o)[0]; q=2*n
    for i in (0,n): print('Teuerstes Bild: Art',w(i),'x',w(i+2),'Zustand',w(i+6),'Bild',w(i+S['e_want']),'Blinken',w(i+S['e_blink']))
    print('  Kamera',w(q),'Heldin x',w(q+2),'Zustand',w(q+4),'Bild',w(q+6),'geladen',w(q+8),'Rechtecke (Spalten, Zeilen)',[tuple(w(q+12+8*k+2*j) for j in range(4)) for k in range(min(w(q+10),15))])
