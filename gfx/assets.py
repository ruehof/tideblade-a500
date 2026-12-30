"""Wandelt Figuren, Buehne, Klang in Amiga-Daten: build/chip.bin (Chip-RAM), build/fast.bin (Gegnerbilder), equ.i, tables.i"""
import numpy as np, pickle, sys, os, struct, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import figures as F, stage as ST, sound as SN, font as FT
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
chip=bytearray(); base=[0]
def put(b,al=2):
    while len(chip)%al: chip.append(0)
    o=len(chip); chip.extend(b); return o
# ------------------------------------------------ Gegner (blicken nach links)
fast=bytearray(); slot=0
def fput(b): o=len(fast); fast.extend(b); return o
seen={}
def anims(who):
    R=pickle.load(open(f'build/fig_{who}.pkl','rb')); o={}; [o.setdefault(r[1],[]).append(r) for r in R]; return o
for who in ('raider','crab','anchor'):
    k=0; T.append(f'F_{who}:')
    for an,L in anims(who).items():
        equ(f'{who[0].upper()}F_{an.upper()}',k); equ(f'{who[0].upper()}N_{an.upper()}',len(L)); k+=len(L)
        for r in L:
            o=r[3][:,::-1].copy(); bx=F.BOX[who]; H,W=o.shape; yy,xx=np.mgrid[0:H,0:W]; wx=xx+.5-bx[1]; wy=bx[3]-yy-.5; rw=(34 if who=='raider' else 38)
            o[(o==0)&((wx/rw)**2+((wy-1.2)/2.6)**2<1)&((xx+yy)%2==0)]=1      # Schatten
            _,_,y0,y1=crop(o); wd=lambda q:(int(np.ptp(np.where(q.any(0))[0]))+16)//16+1
            c=min(range(y0+8,y1-8),key=lambda c:(c-y0)*wd(o[y0:c])+(y1-c)*wd(o[c:y1]))      # zwei Baender, je eng gefasst: rund 20 % weniger Blitterflaeche
            if (y1-y0)*wd(o[y0:y1])<=(c-y0)*wd(o[y0:c])+(y1-c)*wd(o[c:y1])+16: c=y1
            d=b''; dim=[]
            for p0,p1 in ((y0,c),(c,y1)):
                if p0==p1: dim+=[0,0,0,0]; continue
                x0,x1,q0,q1=crop(o[p0:p1]); a=pad16(o[p0+q0:p0+q1,x0:x1]); d+=planes(a,3).tobytes(); dim+=[a.shape[1]//16,q1-q0,(-bx[1]+int(x0))&0xffff,bx[3]-int(p0+q0)]
            if d not in seen: seen[d]=fput(d)
            slot=max(slot,-(-len(d)//40)*40,len(d)*4//3); T.append(f'\t\tdc.l\t{seen[d]}\n\t\tdc.w\t{len(d)},'+','.join(map(str,dim)))
    print(who,k,'Bilder')
slot+=slot&1; equ('SLOTSIZE',slot); equ('EFSIZE',22); equ('NSLOTS',4); equ('SLOTS',A); A+=slot*4
equ('CHIPIMG',A)
nulls=put(bytes(16)); equ('NULLSPR',A+nulls); equ('NULLSMP',A+nulls+8)
# ------------------------------------------------ Heldin: 4 gekoppelte Spritepaare + Rest fuer den Blitter
HP=np.array([F.rgb(c) for c in F.HPAL],float); C4=np.array([F.rgb(c) for c in F.PF['raider'][1:5]],float); hs={}; T.append('HFrames:'); k=0; tot=rem=0; RL=[]
for an,L in anims('jorun').items():
    equ(f'HF_{an.upper()}',k); equ(f'HN_{an.upper()}',len(L)); k+=len(L)
    for r in L:
        o,st=r[3],r[4]; bx=F.BOX['jorun']; body=(o>0)&~st; W=o.shape[1]; cb=np.concatenate([[0],(body*np.where(np.isin(o,(7,8,9,10,11,12)),8,1)).sum(0).cumsum()])   # Kopf und Haende immer in die Sprites
        ca=np.concatenate([[0],(o>0).sum(0).cumsum()])
        X=max(range(0,W-63),key=lambda x:(cb[x+64]-cb[x])*20+(ca[x+64]-ca[x])); s=o[:,X:X+64]; q=o.copy(); q[:,X:X+64]=0; _,_,y0,y1=crop(s); s=s[y0:y1]; h=y1-y0
        P=planes(s,4); d=b''
        for c in range(4):
            for hf in (0,2):
                w=P[:,hf:hf+2,c*2:c*2+2]; d+=bytes(4)+w.tobytes()+bytes(4)
        kk=(d,); 
        if kk not in hs: hs[kk]=put(d); tot+=len(d)
        T.append(f'\t\tdc.l\tCHIPIMG+{hs[kk]}\n\t\tdc.w\t{h},{(X+bx[0])&0xffff},{bx[3]-int(y0)}')
        m=np.zeros_like(q)
        for y,x in zip(*np.where(q>0)):
            if q[y,x]==1: m[y,x]=1; continue
            D=((C4-HP[q[y,x]])**2).sum(1); m[y,x]=1+int(D.argmin()) if q[y,x]!=14 else (3 if (x+y)&1 else 2)
        for part in (np.s_[:,:X],np.s_[:,X+64:]):          # links und rechts der Sprites getrennt
            z=np.zeros_like(m); z[part]=m[part]
            if (z>0).sum()<9: T.append('\t\tdc.w\t0,0,0,0,0,0,0,0'); continue
            x0,x1,a0,a1=crop(z); a=pad16(z[a0:a1,x0:x1]); dd=planes(a,3).tobytes(); mm=bits(a>0).tobytes(); kk=(dd,mm)
            if kk not in hs: hs[kk]=put(dd+mm); rem+=len(dd+mm)
            T.append(f'\t\tdc.w\t{a.shape[1]//16},{a1-a0},{(int(x0)+bx[0])&0xffff},{bx[3]-int(a0)}\n\t\tdc.l\tCHIPIMG+{hs[kk]},CHIPIMG+{hs[kk]+len(dd)}')
print('jorun',k,'Bilder, Sprites',tot,'Rest',rem)
# ------------------------------------------------ Hintergrund: je Zeile eigene Breite, 3 getrennte Planes
Z=np.load('build/stage.npz'); rows=[Z[f'r{y}'] for y in range(ST.H)]; off=[]; o=0
for r in rows: off.append(o); o+=len(r)//8
equ('BGPLANE',o); pl=[b''.join(np.packbits((r>>p)&1).tobytes() for r in rows) for p in range(3)]; equ('BGDATA',A+put(b''.join(pl)))
T.append('RowBase:\n'+dcw(off)); equ('LINES',ST.H); equ('HOR',ST.HOR); equ('FEET',ST.FEET); equ('CAMMAX',ST.CAM); equ('NPALS',ST.NP); equ('FIGTOP',FIGTOP); equ('FIGBOT',FIGBOT); equ('FIGH',FIGH); equ('HUDH',HUDH); equ('COPLEN',COPLEN)
sf=[round(ST.spd(y)*65536) for y in range(ST.H)]; T.append('BandSpd:\n'+dcw([ST.spd(y)*65536 for y in (0,14,28,42)])); equ('SPD0',sf[ST.HOR]); equ('SPDK',round(.91/(ST.FEET-ST.HOR)*65536)); equ('POSTSPD',sf[150])
open('build/pals.bin','wb').write(Z['pals'][:,:,1:].astype('>u2').tobytes())
# ------------------------------------------------ Vordergrundstreifen (Tempo 1,5), Periode 640
SH=ST.H-FIGBOT; X=np.arange(640+352)%640; an=X/640*2*np.pi; Y=np.arange(SH)[:,None]
hh=6+7*np.sin(an*3+1)+5*np.sin(an*7+2)+3*np.sin(an*17)+1.5*np.sin(an*41+1); g=np.random.default_rng(3).random((SH,640))[:,X]; d=Y-(SH-hh)[None]; s=np.zeros((SH,len(X)),np.uint8)
r=d>=0; sl=np.gradient(hh)[None]*1.2; v=2.6-d*.16+sl*1.1+(g-.5)*1.3; s=np.where(r,np.clip(v,1,4).astype(int),0); s=np.where(r&(d<1.2),5,s)
for i in range(26):                              # Tang
    x=(i*97+13*(i%5))%640; L=9+(i*7)%9
    for j in range(L):
        for dx in (0,1): xx=int(x+dx+2.2*math.sin(j*.5+i)); y=SH-1-j; [s.__setitem__((y,c),7 if dx and j%3 else 6) for c in (xx%640,xx%640+640) if c<s.shape[1]]
equ('STRIPROW',s.shape[1]//8); equ('STRIP',A+put(planes(s.astype(np.uint8),3).tobytes())); equ('SH',SH)
# ------------------------------------------------ Bobs: Pfosten, Schriftzuege, Laterne (Heilung), Funken
T.append('Bobs:'); nb=0
def bob(name,a,xo=0,yo=0):
    global nb; a=pad16(a); d=planes(a,3).tobytes(); m=bits(a>0).tobytes(); o=put(d+m); equ('B_'+name,nb); nb+=1
    T.append(f'\t\tdc.l\tCHIPIMG+{o},CHIPIMG+{o+len(d)}\n\t\tdc.w\t{a.shape[1]//16},{a.shape[0]},{xo&0xffff},{yo&0xffff}')
def rend(sc,x0,x1,y0,y1):
    m,sh,sp,z=render(sc,x0,x1,y0,y1); R={F.WOOD:[1,2,4],F.STEEL:[1,2,3],F.EYE:[4,3,3],F.GOLD:[2,4,3],F.BOOT:[1,2]}; o=np.zeros(m.shape,np.uint8)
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
bob('MLEVEL',lettering('Level 1  ·  Der Damm',19,240,26,[3,4])); bob('MWIN',lettering('Der Damm ist gehalten!',19,256,26,[3,4])); bob('MOVER',lettering('Die Flut hat gesiegt',19,240,26,[3,4]))
# ------------------------------------------------ Klang
T.append('smp_tab:')
for i,n in enumerate(SN.NAMES):
    d,lp=SN.S[n]; b=d.tobytes(); b+=bytes(len(b)&1); o=put(b); equ('SM_'+n.upper(),i+1); T.append(f'\t\tdc.l\tCHIPIMG+{o}\n\t\tdc.w\t{len(b)//2},{lp//2}')
R,lp=SN.song(); b=b''
for r in R:
    for e in r: b+=bytes(4) if e is None else (struct.pack('>BBH',255,0,0) if e[1]<0 else struct.pack('>BBH',SN.NAMES.index(e[0])+1,e[2],SN.period(e[1],e[0]) if e[0] in('bass','reed','pluck') else 212))
open('build/song.bin','wb').write(b); equ('SONGLEN',len(b)); equ('SONGLOOP',lp*16)
# ------------------------------------------------ Paletten, Schrift
h=lambda s:int(s,16); T.append('SprPal:\n'+dcw([h(c) for c in F.HPAL[1:]])); T.append('PfPals:')
for p in (F.PF['raider'],F.PF['crab'],F.PF['anchor'],['','112','557','eef','b85','047','08a','7dd']): T.append(dcw([h(c) for c in p[1:]]))
T.append('StripPal:\n'+dcw([h(c) for c in ('102','214','326','538','a68','132','364')])); T.append('HudPal:\n'+dcw([h(c) for c in ('001','556','fff','fc3','e33','711','2bb')]))
ft=FT.font8(); open('build/font8.bin','wb').write(b''.join(np.packbits(g[:, :8],axis=1).tobytes()[:10] for g in ft)); m=[0]*256
for i,c in enumerate(FT.CH): m[ord(c)]=i
T.append('FontMap:\n\t\tdc.b\t'+','.join(map(str,m)))
while len(chip)%4: chip.append(0)
equ('CHIPLEN',len(chip)); equ('FASTFILE',len(fast)); open('build/chip.bin','wb').write(chip); open('build/fast.bin','wb').write(fast)
open('build/equ.i','w').write('\n'.join(E)+'\n'); open('build/tables.i','w').write('\n'.join(T)+'\n\t\teven\n')
print(f'Slot {slot}, Chip-Bild {len(chip)}, Chip-Ende ${A+len(chip):x} von $80000, frei {0x80000-A-len(chip)}, Gegner {len(fast)}'); 
