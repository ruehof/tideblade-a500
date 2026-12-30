# Endabnahme: ganzes Level mit Autopilot, Tonregister, Schlussbild
import sys,time,re,functools; print=functools.partial(print,flush=True); sys.path.insert(0,'tools'); import uae
S=uae.boot(45); rd=lambda n,k=2,o=0:int.from_bytes(uae.mem(S[n]+o,k),'big',signed=True)
poke=lambda n,v,z='W':uae.ipc(f'DBG W {S[n]:x} {v:x}.{z}')
uae.tap('KEY_F'); time.sleep(.3); poke('AutoPlay',1)
if len(sys.argv)>1: poke('WaveP',S['Waves1']+42,'L'); poke('CamX',2720); poke('hx',2660)
time.sleep(.2); poke('PerfDrops',0); poke('PerfMax',0); t=time.time(); snd=set(); last=-1; shot=0
while time.time()-t<115:
    r=uae.ipc('DBG e'); d=dict(re.findall(r'(AUD\dPER|AUD\dVOL|DMACONR)\s+([0-9A-F]{4})',r)); snd|={(k,v) for k,v in d.items() if 'PER' in k}
    c,hs=rd('CamX'),rd('hst')
    if not shot and hs==3 and rd('hidx')==3: uae.shot('z0'); shot=1
    if c//300!=last: last=c//300; print('%4.0fs Cam %d hp %d Leben %d Punkte %d max %d verpasst %d'%(time.time()-t,c,rd('hhp'),rd('Lives'),rd('Score'),rd('PerfMax'),rd('PerfDrops')))
    if hs==7: time.sleep(1); uae.shot('z1'); print('LEVEL GESCHAFFT nach %.0f s'%(time.time()-t),'Leben',rd('Lives'),'Punkte',rd('Score'),'max',rd('PerfMax'),'verpasst',rd('PerfDrops'),'von',rd('Frame')); break
    if rd('Mode')==0: print('Spielende'); break
    time.sleep(.2)
print('verschiedene Tonhoehen je Kanal',[len({v for k,v in snd if k==f'AUD{i}PER'}) for i in range(4)],'DMACONR',d.get('DMACONR'))
