# Ton im Spiel: Melodiekanal (Zeiger, Laenge, Lautstaerke) mitlesen; dazu Rasterzeit mit zwei Gegnern
import sys,time,re,functools; print=functools.partial(print,flush=True); sys.path[:0]=['tools','gfx']; import uae, sound as SN
S=uae.boot(45); rd=lambda n,k=2,o=0:int.from_bytes(uae.mem(S[n]+o,k),'big',signed=True); poke=lambda n,v,z='W':uae.ipc(f'DBG W {S[n]:x} {v:x}.{z}')
i=SN.NAMES.index('reed'); e=uae.mem(S['smp_tab']+8*i,8); a=int.from_bytes(e[:4],'big'); L=int.from_bytes(e[4:6],'big')*2; R=int.from_bytes(e[6:],'big')*2
print('Sample im Chip-RAM richtig',uae.mem(a,L)==SN.S['reed'][0].tobytes(),hex(a),L,R)
uae.tap('KEY_F'); time.sleep(.3); poke('WaveP',S['Waves1']+30,'L'); poke('CamX',2000); poke('hx',1940); time.sleep(.2); poke('PerfMax',0); poke('PerfDrops',0); f0=rd('Frame'); t=time.time(); rel=set(); loop=set()
while time.time()-t<27:
    c=uae.mem(S['Chans']+12,6); loop.add((int.from_bytes(c[:4],'big')-a,int.from_bytes(c[4:],'big')*2)); rel.add(rd('RelVol')); time.sleep(.03)
print('Schleife (Versatz, Laenge)',loop); print('Ausklangwerte',sorted(rel)); print('max',rd('PerfMax'),'verpasst',rd('PerfDrops'),'von',rd('Frame')-f0,'Bildern')
