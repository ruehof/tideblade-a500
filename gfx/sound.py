"""Synthetisiert alle Samples (8 Bit) und das eigene Lied 'Flut ueber dem Damm' (d-Moll, 6/8)."""
import numpy as np
PAL=3546895; rng=np.random.default_rng(12)
def q(x,peak=.95): x=x/np.abs(x).max()*peak; return np.clip(np.round(x*127),-127,127).astype(np.int8)
def lp(x,a):
    y=np.zeros_like(x); s=0.
    for i,v in enumerate(x): s+=a*(v-s); y[i]=s
    return y
R=16726.  # Rate bei Periode 212
def t(n,r=R): return np.arange(n)/r
def env(n,tau,r=R): return np.exp(-t(n,r)/tau)
def ramp(n): e=np.ones(n); e[-min(200,n//4):]=np.linspace(1,0,min(200,n//4)); return e
S={}
BASE=16726./32          # Ton bei 32 Samples/Periode ( = C5 522.7Hz )
def loopwave(cyc,plen,fn): x=np.arange(cyc*plen)/plen; return fn(x)
saw=lambda x:sum(np.sin(2*np.pi*k*x)/k*np.exp(-k/5.) for k in range(1,14))
b=loopwave(4,64,lambda x:saw(x)+.5*np.sin(2*np.pi*x)); S['bass']=(q(b),len(b))
# Melodie: weiche Zunge mit eingerechnetem Tiefpass und Hall. 4096 Werte Anklang, dann 8192 Werte Schleife.
# Alle Teiltoene sind in 8192 Werten periodisch, die Schleife ist daher nahtlos; Seitenbaender um jeden Teilton ergeben den diffusen Nachhall.
LL=8192; n=4096+LL; x=np.arange(n)/LL; cy=LL//16; hr=np.random.default_rng(7); AM=((1,1.),(2,.30),(3,.16),(4,.05),(5,.02))
dry=sum(a*np.sin(2*np.pi*k*cy*x+k) for k,a in AM)
wet=sum(a/k**.5*sum(np.exp(-abs(m)/2.5)*np.sin(2*np.pi*(k*cy+m)*x+hr.uniform(0,6.28)) for m in range(-6,7) if m) for k,a in AM); wet*=dry.std()/wet.std()
i=np.arange(n); an=np.clip(i/420,0,1); an=an*an*(3-2*an); ed=.62+.38*np.exp(-i/1500.); ed[4096:]=ed[4096]; hw=.42*np.clip(i/3000,0,1)
S['reed']=(q((dry*ed+wet*hw)*an,.95),LL)
n=5200; f=BASE; S['pluck']=(q(sum(np.sin(2*np.pi*f*k*t(n))*env(n,.20/k**.9)/k**.8 for k in range(1,9))*ramp(n)),0)
n=2600; ph=np.cumsum(46+150*np.exp(-t(n)/.024))/R; S['kick']=(q(np.tanh(2.0*np.sin(2*np.pi*ph))*env(n,.08)*ramp(n)),0)
n=2800; S['snare']=(q((rng.normal(0,.5,n)*env(n,.045)+np.sin(2*np.pi*170*t(n))*env(n,.04)*.9)*ramp(n)),0)
n=900; z=rng.normal(0,1,n); S['hat']=(q((z-lp(z,.5))*env(n,.013)*ramp(n)),0)
n=2600; z=lp(rng.normal(0,1,n),.3); S['swish']=(q(z*np.sin(np.pi*(np.arange(n)/n)**.7)**2),0)
n=5200; S['clang']=(q((sum(np.sin(2*np.pi*f*t(n))*env(n,d)*a for f,d,a in ((1130,.10,1),(1874,.08,.8),(2690,.06,.7),(4120,.03,.6),(655,.12,.4)))+rng.normal(0,1.5,n)*env(n,.004))*ramp(n)),0)
n=3600; z=rng.normal(0,1,n); S['hit']=(q(np.tanh(2.*(lp(z,.5)*2*env(n,.03)+1.5*np.sin(2*np.pi*np.cumsum(60+170*env(n,.02))/R)*env(n,.06)))*ramp(n)),0)
n=6400; z=lp(rng.normal(0,1,n),.4); S['slam']=(q(np.tanh(3*(z*env(n,.06)*1.5+1.8*np.sin(2*np.pi*np.cumsum(38+120*env(n,.04))/R)*env(n,.13)))*ramp(n)),0)
n=4400; S['heal']=(q(sum(np.where(t(n)>d,np.sin(2*np.pi*f*t(n))*np.exp(-np.maximum(t(n)-d,0)/.07),0) for f,d in ((880,0),(1175,.05),(1480,.1)))*ramp(n)),0)
def voice(sylls,f0,rate,growl=0,form=((430,60,1),(790,80,.6),(2400,140,.12))):
    out=[]
    for d,g,bend in sylls:
        n=int(d*rate); tt=np.arange(n)/rate; f=f0*(1+bend*(1-tt/tt[-1]))*(1+.02*np.sin(2*np.pi*5*tt)); ph=np.cumsum(f)/rate
        src=(1-2*(ph%1))+growl*rng.normal(0,.6,n)*(.5+.5*np.sin(2*np.pi*31*tt)); hN=int(.05*rate); br=rng.normal(0,.7,n)*np.exp(-tt/.035); src=src*np.clip((tt-.03)/.03,0,1)+br; y=np.zeros(n)
        for fc,bw,a in form:
            r=np.exp(-np.pi*bw/rate); c1=2*r*np.cos(2*np.pi*fc/rate); c2=-r*r; o=np.zeros(n); y1=y2=0.
            for i in range(n): v=src[i]+c1*y1+c2*y2; y2=y1; y1=v; o[i]=v
            y+=a*o/np.abs(o).max()
        out+= [y*g*np.minimum(1,(tt[-1]-tt)/.05), np.zeros(int(.05*rate))]
    return np.concatenate(out)
S['hurt']=(q(np.tanh(1.5*voice(((.22,1,.35),),235,8363,.25,((760,90,1),(1350,120,.6),(2800,200,.2))))),0)
S['grunt']=(q(np.tanh(2.*voice(((.30,1,.5),),92,8363,.8,((520,90,1),(980,120,.6),(2300,200,.15))))),0)
NAMES=list(S)
# ---------------------------------------------------------------- Lied: 1 Takt = 12 Zeilen, Achtel = 2 Zeilen
N0={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def nt(s): return N0[s[0]]+(1 if '#' in s else -1 if 'b' in s else 0)+12*int(s[-1])
def period(note,inst): return int(round(PAL/(2**((note-{'bass':48,'reed':72}.get(inst,60))/12.)*BASE*(16 if inst=='reed' else 32)))) if inst!='reed' else int(round(PAL/(2**((note-72)/12.)*BASE*2*16)))
def bar(evs): r=[None]*12; [r.__setitem__(i,v) for i,v in evs.items()]; return r
CH={'Dm':('D2','D4 A4 F4 A4 D5 A4'),'C':('C2','C4 G4 E4 G4 C5 G4'),'Am':('A2','A4 E4 C4 E4 A4 C5'),'F':('F2','F4 C5 A4 C5 F5 C5'),'Bb':('Bb2','Bb4 F4 D4 F4 Bb4 D5'),'Gm':('G2','G4 D4 Bb4 D4 G4 Bb4'),'A':('A2','A4 E4 C#5 E4 A4 E5'),'Eb':('Eb2','Eb4 Bb4 G4 Bb4 Eb5 Bb4'),'D':('D2','D4 A4 F#4 A4 D5 A4'),'E':('E2','E4 B4 G#4 B4 E5 B4')}
def bas(c,big=1): n=nt(CH[c][0]); return bar({0:('bass',n,54),4:('bass',n,34),6:('bass',n+7,46),10:('bass',n+12,38)} if big else {0:('bass',n,50)})
def arp(c,v=26): return bar({i*2:('pluck',nt(x),v+(8 if i in(0,3) else 0)) for i,x in enumerate(CH[c][1].split())})
def mel(s,v=35): o={}; [o.__setitem__(int(p.split(':')[0]),('reed',nt(p.split(':')[1]),v) if p.split(':')[1]!='-' else ('reed',-1,0)) for p in s.split()]; return bar(o)
DR={'-':{},'n':{0:('kick',60,34),6:('hat',60,20),10:('hat',60,14)},'m':{0:('kick',60,40),4:('hat',60,16),6:('snare',60,22),10:('hat',60,20)},'g':{0:('kick',60,64),3:('hat',60,22),4:('kick',60,44),6:('snare',60,56),8:('kick',60,50),9:('hat',60,24),10:('snare',60,30)},'a':{0:('kick',60,58),4:('hat',60,24),6:('snare',60,38),8:('hat',60,18),10:('hat',60,28)},'b':{0:('kick',60,62),2:('hat',60,20),4:('kick',60,40),6:('snare',60,54),8:('hat',60,24),10:('kick',60,46)},'f':{0:('kick',60,62),4:('snare',60,34),6:('snare',60,44),8:('snare',60,50),10:('snare',60,58)}}
MA=['0:D5 4:E5 6:F5 10:A5','0:G5 4:F5 6:E5 10:-','0:C5 4:E5 6:G5 10:F5','0:E5 4:D5 6:A4','0:D5 4:E5 6:F5 10:C6','0:A5 4:G5 6:F5 10:D5','0:Bb4 4:D5 6:C5 10:E5','0:D5 8:-']; CA='Dm C C Am Dm F Bb Dm'.split()
MB=['0:F5 4:F5 6:G5 10:A5','0:Bb5 4:A5 6:G5 10:-','0:E5 4:G5 6:C6 10:Bb5','0:A5 6:F5 10:-','0:D6 4:C6 6:A5 10:F5','0:G5 4:A5 6:Bb5 10:G5','0:A5 4:E5 6:C#5 10:E5','0:D5 8:-']; CB='Dm Gm C F Bb Gm A Dm'.split()
# Level 2 'Laternen ueber Salzhafen': ruhiger Nachtgang in g-Moll
NA=['0:D5 6:G5','0:Bb5 4:A5 6:G5','0:G5 6:Eb5 10:F5','0:D5 8:-','0:D5 6:F5 10:G5','0:A5 4:Bb5 6:C6 10:A5','0:Bb5 6:A5 10:F#5','0:G5 8:-']; CNA='Gm Gm Eb Bb Bb F D Gm'.split()
NB=['0:G5 4:Bb5 6:D6','0:C6 4:Bb5 6:A5 10:F5','0:G5 4:F5 6:Eb5 10:G5','0:A5 6:F#5 10:-','0:G5 4:A5 6:Bb5 10:D6','0:C6 6:G5 10:A5','0:Bb5 4:A5 6:F#5 10:A5','0:G5 8:-']; CNB='Gm F Eb D Gm C D Gm'.split()
# Level 3 'Glut': treibend in a-Moll
GA=['0:A5 2:A5 6:C6 10:B5','0:A5 4:E5 6:A5 10:-','0:F5 2:F5 6:A5 10:G5','0:E5 4:G#5 6:B5 10:-','0:A5 2:B5 6:C6 10:D6','0:C6 4:A5 6:F5 10:A5','0:B5 4:G#5 6:E5 10:G#5','0:A5 8:-']; CGA='Am Am F E Am F E Am'.split()
GB=['0:D6 4:C6 6:A5 10:F5','0:A5 4:F5 6:D5 10:-','0:C6 4:B5 6:A5 10:E5','0:A5 6:E5 10:-','0:F5 4:A5 6:C6 10:A5','0:G5 4:C6 6:E5 10:G5','0:G#5 4:B5 6:D6 10:B5','0:E5 6:G#5 10:B5']; CGB='Dm Dm Am Am F C E E'.split()
SPEED=(5,6,4)
def song(no=0):
    rows=[]
    def add(ch,ml,dr,big=1,v=35):
        for i,c in enumerate(ch):
            d=bar(DR[dr[i%len(dr)]]); b=bas(c,big); m=mel(ml[i],v) if ml else bar({}); a=arp(c)
            rows.extend([d[k],b[k],m[k],a[k]] for k in range(12))
    if no==0:
        add(CA[:4],None,'-',0); lp_=len(rows)
        add(CA,MA,'aaab'); add(CA,MA,'abaf'); add(CB,MB,'bbab',v=39); add(CB,MB,'bbbf',v=39); add('Dm Dm C C Bb Bb A A'.split(),None,'babf')
    elif no==1:
        add(CNA[:4],None,'-',0); lp_=len(rows)
        add(CNA,NA,'n',0); add(CNA,NA,'nnnm'); add(CNB,NB,'nmnm'); add(CNA,NA,'nmnm'); add('Gm Eb F D'.split(),None,'n',0)
    else:
        add('Am Am E E'.split(),None,'babf'); lp_=len(rows)
        add(CGA,GA,'gbgb',v=38); add(CGA,GA,'gbgf',v=38); add(CGB,GB,'gggf',v=40); add(CGA,GA,'gbgb',v=38); add('Am F Am E'.split(),None,'gggf')
    return rows,lp_
