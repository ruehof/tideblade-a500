"""Wandelt Figuren, Buehne, Klang in Amiga-Daten: build/chip.bin (Chip-RAM), build/fast.bin (Gegnerbilder), equ.i, tables.i"""
import numpy as np, pickle, sys, os, struct, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import figures as F, figures2 as F2, stage as ST, stage2 as S2, sound as SN, font as FT, pack as PK
from sdf import Scene, render
E=[]; T=[]                                     # equates / Tabellen
def equ(n,v): E.append(f'{n}\tequ\t{v}')
def dcw(v): return '\n'.join('\t\tdc.w\t'+','.join(str(int(x)&0xffff) for x in v[i:i+16]) for i in range(0,len(v),16))
def bits(a):                                    # 0/1 (H,16n) -> Bytes
    return np.packbits(a.astype(np.uint8),axis=1)
def planes(a,n): return np.stack([bits(a>>p&1) for p in range(n)],1)      # (H,n,Bytes)
def crop(o):
    y=np.where(o.any(1))[0]; x=np.where(o.any(0))[0]; return x[0],x[-1]+1,y[0],y[-1]+1
def pad16(a): return np.pad(a,((0,0),(0,-a.shape[1]%16)))
# ------------------------------------------------ Speicherplan Chip-RAM
SCRROW=48; FIGTOP=20; FIGBOT=186; FIGH=FIGBOT-FIGTOP; HUDH=20
A=0x1000; COPLEN=0x2a00; equ('COP1',A); A+=COPLEN; equ('COP2',A); A+=COPLEN
equ('PFA',A); A+=FIGH*SCRROW*3; equ('HUD',A); A+=HUDH*SCRROW*3; equ('PFB',A); A+=FIGH*SCRROW*3   # HUD in der Mitte: per Modulo von beiden Puffern erreichbar
chip=bytearray(); jor=[bytearray(),bytearray()]; lev=[bytearray() for _ in range(3)]     # gemeinsam / Heldin mit und ohne Mantel / je Level
def put(b,to=None):
    to=chip if to is None else to
    if len(to)&1: to.append(0)
    o=len(to); to.extend(b); return o
# ------------------------------------------------ Gegner (blicken nach links)
PRE={'raider':'R','crab':'C','anchor':'A','watch':'W','harp':'P','guard':'G','lord':'L'}; LEVEN=[('crab','anchor'),('watch','harp'),('guard','lord')]; fast={}; slot=0; need={}
def anims(who):
    R=pickle.load(open(f'build/fig_{who}.pkl','rb')); o={}; [o.setdefault(r[1],[]).append(r) for r in R]; return o
nfr=0
for who in PRE:                                 # Strandraeuber bleibt geladen, dahinter liegen die beiden Arten des Levels
    k=0; T.append(f'F_{who}:'); fast[who]=bytearray(); seen={}; need[who]=0
    base=0 if who=='raider' else len(fast['raider'])+next(len(fast[a]) if who==b else 0 for a,b in LEVEN if who in (a,b))
    for an,L in anims(who).items():
        equ(f'{PRE[who]}F_{an.upper()}',k); equ(f'{PRE[who]}N_{an.upper()}',len(L)); k+=len(L)
        for r in L:
            o=r[3][:,::-1].copy(); bx=F.BOX[who]; H,W=o.shape; yy,xx=np.mgrid[0:H,0:W]; wx=xx+.5-bx[1]; wy=bx[3]-yy-.5; rw={'raider':34,'watch':32,'guard':32}.get(who,38)
            o[(o==0)&((wx/rw)**2+((wy-1.2)/2.6)**2<1)&((xx+yy)%2==0)]=1      # Schatten
            _,_,y0,y1=crop(o); wd=lambda q:(int(np.ptp(np.where(q.any(0))[0]))+16)//16+1
            c=min(range(y0+8,y1-8),key=lambda c:(c-y0)*wd(o[y0:c])+(y1-c)*wd(o[c:y1]))      # zwei Baender, je eng gefasst: rund 20 % weniger Blitterflaeche
            if (y1-y0)*wd(o[y0:y1])<=(c-y0)*wd(o[y0:c])+(y1-c)*wd(o[c:y1])+16: c=y1
            d=b''; dim=[]
            for p0,p1 in ((y0,c),(c,y1)):
                if p0==p1: dim+=[0,0,0,0]; continue
                x0,x1,q0,q1=crop(o[p0:p1]); a=pad16(o[p0+q0:p0+q1,x0:x1]); d+=planes(a,3).tobytes(); dim+=[a.shape[1]//16,q1-q0,(-bx[1]+int(x0))&0xffff,bx[3]-int(p0+q0)]
            if d not in seen: seen[d]=put(d,fast[who])
            need[who]=max(need[who],-(-len(d)//40)*40,len(d)*4//3); T.append(f'\t\tdc.l\t{base+seen[d]}\n\t\tdc.w\t{len(d)},'+','.join(map(str,dim)))
    nfr+=k; slot=max(slot,need[who]); print(who,k,'Bilder',len(fast[who]),'Bytes')
equ('NEFRAMES',nfr)
slot+=slot&1; print('Platzbedarf je Gegner',need); equ('SLOTSIZE',slot); equ('EFSIZE',22); equ('NSLOTS',4); equ('SLOTS',A); A+=slot*4
equ('CHIPIMG',A)
nulls=put(bytes(16)); equ('NULLSPR',A+nulls); equ('NULLSMP',A+nulls+8)
# ------------------------------------------------ Heldin: 4 gekoppelte Spritepaare + Rest fuer den Blitter
HP=np.array([F.rgb(c) for c in F.HPAL],float); C4=np.array([F.rgb(c) for c in F.PF['raider'][1:5]],float);
for v,who in enumerate(('jorun','jorun2')):
    hs={}; T.append(f'HFrames{v+1}:'); k=0; tot=rem=0
    for an,L in anims(who).items():
        (v==0) and (equ(f'HF_{an.upper()}',k),equ(f'HN_{an.upper()}',len(L))); k+=len(L)
        for r in L:
            o,st=r[3],r[4]; bx=F.BOX[who]; body=(o>0)&~st; W=o.shape[1]; cb=np.concatenate([[0],(body*np.where(np.isin(o,(7,8,9,10,11,12)),8,1)).sum(0).cumsum()])   # Kopf und Haende immer in die Sprites
            ca=np.concatenate([[0],(o>0).sum(0).cumsum()])
            X=max(range(0,W-63),key=lambda x:(cb[x+64]-cb[x])*20+(ca[x+64]-ca[x])); s=o[:,X:X+64]; q=o.copy(); q[:,X:X+64]=0; _,_,y0,y1=crop(s); s=s[y0:y1]; h=y1-y0
            P=planes(s,4); d=b''
            for c in range(4):
                for hf in (0,2):
                    w=P[:,hf:hf+2,c*2:c*2+2]; d+=bytes(4)+w.tobytes()+bytes(4)
            kk=(d,); 
            if kk not in hs: hs[kk]=put(d,jor[v]); tot+=len(d)
            T.append(f'\t\tdc.l\tJORBASE+{hs[kk]}\n\t\tdc.w\t{h},{(X+bx[0])&0xffff},{bx[3]-int(y0)}')
            m=np.zeros_like(q)
            for y,x in zip(*np.where(q>0)):
                if q[y,x]==1: m[y,x]=1; continue
                D=((C4-HP[q[y,x]])**2).sum(1); m[y,x]=1+int(D.argmin()) if q[y,x]!=14 else (3 if (x+y)&1 else 2)
            R_=m[:,X+64:]; ys=np.where(R_.any(1))[0]; cw=0                        # rechts der Sprites (Klinge, Schweif) in zwei eng gefasste Streifen teilen
            if len(ys):
                wd=lambda q:(int(np.ptp(np.where(q.any(0))[0]))+16)//16+1 if q.any() else 0
                cost=lambda c:(c-ys[0])*wd(R_[ys[0]:c])+(ys[-1]+1-c)*wd(R_[c:ys[-1]+1]); cw=min(range(ys[0],ys[-1]+1),key=cost); cw=cw if cost(cw)+12<cost(ys[0]) else int(ys[0])
            for part in (np.s_[:,:X],np.s_[:cw,X+64:],np.s_[cw:,X+64:]):          # links und rechts der Sprites getrennt
                z=np.zeros_like(m); z[part]=m[part]
                if (z>0).sum()<(9 if part[0]==slice(None) else 5): T.append('\t\tdc.w\t0,0,0,0,0,0,0,0'); continue
                x0,x1,a0,a1=crop(z); a=pad16(z[a0:a1,x0:x1]); dd=planes(a,3).tobytes(); mm=bits(a>0).tobytes(); kk=(dd,mm)
                if kk not in hs: hs[kk]=put(dd+mm,jor[v]); rem+=len(dd+mm)
                T.append(f'\t\tdc.w\t{a.shape[1]//16},{a1-a0},{(int(x0)+bx[0])&0xffff},{bx[3]-int(a0)}\n\t\tdc.l\tJORBASE+{hs[kk]},JORBASE+{hs[kk]+len(dd)}')
    print(who,k,'Bilder, Sprites',tot,'Rest',rem)
# ------------------------------------------------ Vordergrundstreifen (Tempo 1,5), Periode 640
SH=ST.H-FIGBOT; X=np.arange(640+352)%640; an=X/640*2*np.pi; Y=np.arange(SH)[:,None]
hh=6+7*np.sin(an*3+1)+5*np.sin(an*7+2)+3*np.sin(an*17)+1.5*np.sin(an*41+1); g=np.random.default_rng(3).random((SH,640))[:,X]; d=Y-(SH-hh)[None]; s=np.zeros((SH,len(X)),np.uint8)
r=d>=0; sl=np.gradient(hh)[None]*1.2; v=2.6-d*.16+sl*1.1+(g-.5)*1.3; s=np.where(r,np.clip(v,1,4).astype(int),0); s=np.where(r&(d<1.2),5,s)
for i in range(26):                              # Tang
    x=(i*97+13*(i%5))%640; L=9+(i*7)%9
    for j in range(L):
        for dx in (0,1): xx=int(x+dx+2.2*math.sin(j*.5+i)); y=SH-1-j; [s.__setitem__((y,c),7 if dx and j%3 else 6) for c in (xx%640,xx%640+640) if c<s.shape[1]]
equ('STRIPROW',s.shape[1]//8); equ('SH',SH); equ('LINES',ST.H); equ('FEET',ST.FEET); equ('CAMMAX',ST.CAM); equ('NPALS',ST.NP); equ('FIGTOP',FIGTOP); equ('FIGBOT',FIGBOT); equ('FIGH',FIGH); equ('HUDH',HUDH); equ('COPLEN',COPLEN); equ('POSTSPD',round(ST.spd(150)*65536)); strip1=s
# ------------------------------------------------ Bobs: Pfosten, Schriftzuege, Laterne (Heilung), Funken
T.append('Bobs:'); nb=0
def bob(name,a,xo=0,yo=0):
    global nb; a=pad16(a); d=planes(a,3).tobytes(); m=bits(a>0).tobytes(); o=put(d+m); equ('B_'+name,nb); nb+=1
    T.append(f'\t\tdc.l\tCHIPIMG+{o},CHIPIMG+{o+len(d)}\n\t\tdc.w\t{a.shape[1]//16},{a.shape[0]},{xo&0xffff},{yo&0xffff}')
def rend(sc,x0,x1,y0,y1,st=[1,2,3]):
    m,sh,sp,z=render(sc,x0,x1,y0,y1); R={F.WOOD:[1,2,4],F.STEEL:st,F.EYE:[4,3,3],F.GOLD:[2,4,3],F.BOOT:[1,2]}; o=np.zeros(m.shape,np.uint8)
    for y,x in zip(*np.where(m>=0)): o[y,x]=3 if m[y,x]==F.EYE else F.shade_idx(m[y,x],sh[y,x]*1.05,sp[y,x],R,F.BAYER[y%4,x%4])
    p=np.pad(m>=0,1); ol=(p[:-2,1:-1]|p[2:,1:-1]|p[1:-1,:-2]|p[1:-1,2:])&(m<0); o[ol]=1; return o
def post(v):
    s=Scene(); s.cap((0,-6,0),((0,82,0),(3,58,0))[v],5.6,4.6,F.WOOD,0)
    for y in (18,21,24): s.cap((-5.2,y,2),(5.6,y-1.5,2),1.8,1.8,F.GOLD,0)
    if v==0:
        s.cap((0,74,0),(13,78,0),1.8,1.4,F.WOOD,0); s.cap((13,78,0),(13,70,0),.7,.7,F.STEEL,0); s.box((13,61,0),(4,5.5,4),np.eye(3),F.EYE,.6)
        for x in (8.4,17.6): s.cap((x,54,3),(x,68,3),.9,.9,F.BOOT,0)
        s.cap((8,54,3),(18,54,3),1.3,1.3,F.BOOT,0); s.cap((8,68,3),(18,68,3),1.3,1.3,F.BOOT,0); s.cap((13,68,0),(13,71,0),3,1,F.BOOT,0)
    else: s.cap((3,58,0),(-1,63,0),3.2,.6,F.WOOD,0); s.cap((4,58,0),(6,66,0),2.2,.5,F.WOOD,0)
    o=rend(s,-9,23,0,90); x0,x1,y0,y1=crop(o); return o[y0:y1],90-y0
for v in (0,1): a,h=post(v); bob(f'POST{v}',a,-9,h)
s=Scene(); s.box((0,8,0),(4.5,6,4),np.eye(3),F.EYE,.6); [s.cap((x,0,3),(x,16,3),1,1,F.BOOT,0) for x in (-5.5,5.5)]; s.cap((-6,1,3),(6,1,3),1.6,1.6,F.BOOT,0); s.cap((-6,16,3),(6,16,3),1.6,1.6,F.BOOT,0); s.chain([(-4,17,0),(-3,22,0),(3,22,0),(4,17,0)],[.8]*4,F.STEEL,0); bob('LAMP',rend(s,-8,8,0,25),-8,25)
yy,xx=np.mgrid[-8:8,-8:8]+.5
for i in range(3): th=np.arctan2(yy,xx); rr=np.hypot(xx,yy); q=rr<(3+2.4*i)*(.55+.45*np.cos(th*4+i*.8)**2); bob(f'SPARK{i}',np.where(q,np.where(rr<2+i*1.5,3,4),0).astype(np.uint8),-8,8)
def lettering(txt,sz,w,h,cols,sp=0):
    f=ImageFont.load_default(size=sz*4); im=Image.new('L',(w*4,h*4)); D=ImageDraw.Draw(im); tw=sum(D.textlength(c,font=f)+sp*4 for c in txt)-sp*4; bb=D.textbbox((0,0),'H',font=f); x=(w*4-tw)/2; y=(h*4-(bb[3]-bb[1]))/2-bb[1]
    for c in txt: D.text((x,y),c,font=f,fill=255,stroke_width=sz//7); x+=D.textlength(c,font=f)+sp*4
    a=np.array(im).reshape(h,4,w,4).mean((1,3))>120; o=np.zeros((h,w),np.uint8); ys=np.where(a.any(1))[0]; o_=np.zeros_like(a)
    for dy,dx in ((-1,0),(1,0),(0,-1),(0,1),(1,1),(2,1),(2,2)): o_|=np.roll(np.roll(a,dy,0),dx,1)
    o[o_]=1
    for y in ys: t=(y-ys[0])/(ys[-1]-ys[0]+1)*(len(cols)-1); i=int(t); B=F.BAYER[y%4][np.arange(w)%4]; o[y][a[y]]=np.where(t-i>B,cols[min(i+1,len(cols)-1)],cols[i])[a[y]]
    return o
sh=np.zeros((6,64),np.uint8); yy,xx=np.mgrid[0:6,0:64]; sh[(((xx-31.5)/30)**2+((yy-2.5)/3)**2<1)&((xx+yy)%2==0)]=1; bob('SHADOW',sh,-32,4)
bob('LOGO',lettering('GEZEITENKLINGE',32,304,42,[3,7,6,5],0))
bob('MOVER',lettering('Die Flut hat gesiegt',19,240,26,[3,4]))
def braz(i):                                    # Feuerschale mit drei Flammenbildern
    s=Scene(); [s.cap((x,0,z),(-x*.35,24,0),1.5,1.3,F.STEEL,0) for x,z in ((-9,0),(9,0),(0,6))]; s.ell((0,27,0),(11,5,9),F.STEEL,0); s.cap((-10,29,0),(10,29,0),1.6,1.6,F.GOLD,0)
    o=rend(s,-16,16,0,64,[1,1,2,2]); yy,xx=np.mgrid[0:64,0:32]; h=64-yy-30; t=h/(28.+[0,3,-2][i]); w=9.5*np.clip(1-t,0,1)**.8*np.clip((h+3)/5.,.6,1); c=15.5+np.sin(h*.32+i*2.1)*3.2*np.clip(t,0,1); d=np.abs(xx-c)
    fl=(h>=0)&(d<w); o[fl&(o==0)]=4; q=(h>=0)&(d<w*.42)&(t<.5); o[q]=3; lk=(h>12)&(np.abs(xx-c-6*np.cos(i*2+1))<1.6)&(t<.95)&(h%7<4); o[lk&(o==0)]=4; return o
for i in range(3): bob(f'BRAZ{i}',braz(i),-16,64)
# Je Level am Anfang seines Chip-Blocks: Schriftzuege und Streifen, immer gleich gross, daher feste Adressen
NAMES=(('Level 1  ·  Der Damm','Der Damm ist gehalten!'),('Level 2  ·  Salzhafen','Salzhafen ist frei!'),('Level 3  ·  Glutburg','Die Glut ist erloschen!')); TG=b''
for v in range(3):
    o=0
    for nm,a in (('MLEVEL',lettering(NAMES[v][0],19,240,26,[3,4])),('MWIN',lettering(NAMES[v][1],15,176,26,[3,4]))):
        d=planes(a,3).tobytes(); m=bits(a>0).tobytes(); o=put(d+m,lev[v]); TG+=d if nm=='MLEVEL' else b''
        if v==0: equ('B_'+nm,nb); nb+=1; T.append(f'\t\tdc.l\tLEVBASE+{o},LEVBASE+{o+len(d)}\n\t\tdc.w\t{a.shape[1]//16},{a.shape[0]},0,0')
    st=strip1 if v==0 else S2.strip(v+1); assert st.shape==strip1.shape; q=put(planes(st.astype(np.uint8),3).tobytes(),lev[v])
    if v==0: equ('STRIP',f'LEVBASE+{q}')
    Z=np.load('build/stage.npz' if v==0 else f'build/stage{v+1}.npz'); rows=[Z[f'r{y}'] for y in range(ST.H)]; off=[]; o=0
    for r in rows: off.append(o); o+=len(r)//8
    q=put(b''.join(b''.join(np.packbits((r>>p)&1).tobytes() for r in rows) for p in range(3)),lev[v]); equ(f'BGPL{v+1}',o)
    if v==0: equ('BGDATA',f'LEVBASE+{q}')
    T.append(f'RowBase{v+1}:\n'+dcw(off)); kind=[0]*ST.H; sg=[]; fr=lambda x:(x>>16,x&0xffff)
    for a,n,wr,sp,k in S2.SEG[v+1]:                # Abschnitte fuer UpdateScroll: Zeilen-1, Merker (1 periodisch, 2 mit Streifen, 4 Band), Tempo, Zuwachs, Vorzeichen
        if k==0: kind[a]=1; sg+=[n-1,wr|4,*fr(sp),0,0]; assert a+n<=FIGBOT; continue
        for y in range(a,a+n): kind[y]=1
        for p0,p1,f in ((a,min(a+n,FIGBOT),0),(max(a,FIGBOT),a+n,2)):
            if p1>p0: sg+=[p1-p0-1,wr|f,*fr(sp+k*(p0-a)),abs(k),int(k<0)]
    T.append(f'Segs{v+1}:\n'+dcw(sg+[-1])); T.append(f'RowKind{v+1}:\n\t\tdc.b\t'+','.join(map(str,kind))+'\n\t\teven'); T.append(f'StripPal{v+1}:\n'+dcw([int(c,16) for c in S2.STRIPPAL[v+1]]))
    a,b_=LEVEN[v]; f=fast[a]+fast[b_]; equ(f'PALOFS{v+1}',len(fast['raider'])+len(f)); fast[v]=f+Z['pals'][:,:,1:].astype('>u2').tobytes()
open('build/titles.bin','wb').write(TG)
fg=np.random.default_rng(9); T.append('FlameTab:'); mixc=lambda a,b,t:sum(int(round(x+(y-x)*t))<<s for x,y,s in zip(a,b,(8,4,0)))
ph=[.5+.5*math.sin(i/32*2*math.pi*3+.7*math.sin(i/32*2*math.pi*5)) for i in range(32)]; T.append(dcw([c for i in range(52) for c in (mixc((14,4,0),(15,10,2),ph[i%32]),mixc((15,12,4),(15,15,11),ph[(i+7)%32]))]))
# ------------------------------------------------ Klang
T.append('smp_tab:')
for i,n in enumerate(SN.NAMES):
    d,lp=SN.S[n]; b=d.tobytes(); b+=bytes(len(b)&1); o=put(b); equ('SM_'+n.upper(),i+1); T.append(f'\t\tdc.l\tCHIPIMG+{o}\n\t\tdc.w\t{len(b)//2},{lp//2}')
b=b''
for v in range(3):
    R,lp=SN.song(v); equ(f'SONG{v+1}',len(b)); equ(f'SONGL{v+1}',len(b)+lp*16)
    for r in R:
        for e in r: b+=bytes(4) if e is None else (struct.pack('>BBH',255,0,0) if e[1]<0 else struct.pack('>BBH',SN.NAMES.index(e[0])+1,e[2],SN.period(e[1],e[0]) if e[0] in('bass','reed','pluck') else 212))
    equ(f'SONGE{v+1}',len(b))
open('build/song.bin','wb').write(b)
# ------------------------------------------------ Paletten, Schrift
h=lambda s:int(s,16); T.append('SprPal:\n'+dcw([h(c) for c in F.HPAL[1:]])); T.append('PfPals:')
for p in (*(F.PF[w] for w in PRE),['','112','557','eef','b85','047','08a','7dd']): T.append(dcw([h(c) for c in p[1:]]))
T.append('HudPal:\n'+dcw([h(c) for c in ('001','556','fff','fc3','e33','711','2bb')]))
ft=FT.font8(); open('build/font8.bin','wb').write(b''.join(np.packbits(g[:, :8],axis=1).tobytes()[:10] for g in ft)); m=[0]*256
for i,c in enumerate(FT.CH): m[ord(c)]=i
T.append('FontMap:\n\t\tdc.b\t'+','.join(map(str,m)))
if len(chip)&1: chip.append(0)
jl=max(map(len,jor)); equ('JORBASE',A+len(chip)); equ('LEVBASE',A+len(chip)+jl); end=A+len(chip)+jl+max(map(len,lev)); fm=len(fast['raider'])+max(len(fast[v]) for v in range(3)); equ('FASTMAX',fm)
# ------------------------------------------------ Diskettenbloecke: gepackt, jeder beginnt auf einer Spur
segs=[('COMMON',chip,'CHIPIMG',0),('RAIDER',fast['raider'],0,1),('JOR1',jor[0],'JORBASE',0),('JOR2',jor[1],'JORBASE',0)]+[x for v in range(3) for x in ((f'LCHIP{v+1}',lev[v],'LEVBASE',0),(f'LFAST{v+1}',fast[v],len(fast['raider']),1))]
import subprocess
for n,d,_,_ in segs: open(f'build/seg_{n}.bin','wb').write(d)
subprocess.run([sys.executable,PK.__file__]+[f'build/seg_{x[0]}.bin' for x in segs],check=True)      # packt parallel in den Cache
PP=[PK.packed(x[1]) for x in segs]
T.append('SegDir:'); out=b''; mp=0
for i,((n,d,to,fl),p) in enumerate(zip(segs,PP)):
    equ('SEG_'+n,i); T.append(f'\t\tdc.w\t{len(out)//5632},{fl}\n\t\tdc.l\t{len(p)},{len(d)},{to}'); out+=p+bytes(-len(p)%5632); mp=max(mp,len(p)); print(f'  {n:8} {len(d):7} -> {len(p):6}')
equ('MAXPACK',mp+512); open('build/segs.bin','wb').write(out)
open('build/equ.i','w').write('\n'.join(E)+'\n'); open('build/tables.i','w').write('\n'.join(T)+'\n\t\teven\n')
print(f'Slot {slot}, gemeinsam {len(chip)}, Heldin {[*map(len,jor)]}, Level {[*map(len,lev)]}, Chip-Ende ${end:x}, frei {0x80000-end}; Zusatz-RAM {fm}+{mp}; Diskette {len(out)//1024} KB')
