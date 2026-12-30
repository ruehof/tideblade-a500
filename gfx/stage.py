"""Buehne von Level 1 'Der Damm': jede Zeile hat eine eigene Breite, eigenes Tempo und 8 eigene Farben (Copper).
Zeile y wird mit Tempo spd(y) gescrollt; der Boden ist eine echte Perspektive (Tempo = Abstand vom Horizont)."""
import numpy as np, sys, os
from PIL import Image
W0=336; H=208; HOR=78; FEET=180; CAM=2720; NP=8            # Kamera 0..CAM, NP Lichtstimmungen (Abend -> Nacht)
rng=np.random.default_rng(5)
def spd(y):
    if y<HOR: return (.24,.16,.10)[y//14] if y<42 else .07     # hohe Wolken sind naeher, also schneller
    return .09+.91*(y-HOR)/(FEET-HOR)
def width(y): return (int(CAM*spd(y))+W0+16+15)//16*16
def vn(x,y,seed):
    r=np.random.default_rng(seed); T=r.random((64,256)); xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); fx=x-xi; fy=y-yi; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy)
    g=lambda a,b:T[b%64,a%256]
    return (g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy
def fbm(x,y,seed,o=4): return sum(vn(x*2**i,y*2**i,seed+i)*.5**i for i in range(o))/sum(.5**i for i in range(o))
L=lambda a,b,t:np.asarray(a,float)*(1-np.asarray(t)[...,None])+np.asarray(b,float)*np.asarray(t)[...,None]
SS=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
SUNX=236                                                    # Bildschirm-x der Sonne im Himmel (Kamera 0)
SKY=[(0,(38,26,84)),(22,(92,40,110)),(44,(196,78,96)),(62,(250,140,78)),(HOR,(255,206,120))]
def sky(y):
    for (a,p),(b,q) in zip(SKY,SKY[1:]):
        if a<=y<=b: return np.array(p)+(np.array(q)-np.array(p))*(y-a)/(b-a)
def row(y):
    w=width(y); s=spd(y); X=np.arange(w,dtype=float)
    if y<HOR:
        c=np.repeat(sky(y)[None],w,0); d=np.hypot(X-SUNX,(y-58)*1.0); c+= (np.exp(-np.maximum(d-12,0)/20)*70)[:,None]*np.array([1,.8,.35]); c=L(c,(255,248,206),np.clip(13-d,0,1))
        if y<42:                                            # Wolkenbaenke, unten von der Sonne beleuchtet
            b=y//14; yy=y-b*14; n=fbm(X/(84-18*b),np.full(w,yy/7.+b*9),11+b); prof=np.sin(np.pi*np.clip((yy+.5)/14,0,1))**.7; m=SS(.50,.62,n*prof+.02); lit=SS(3,13,np.full(w,float(yy)))
            cl=L(np.array([70,40,104])+b*14,np.array([255,150,110]),lit*.75*(1-SS(.62,.85,n)*.5)); c=L(c,cl,m*.88)
        else:                                               # Steilkueste mit Leuchtturm, ferne Tuerme eines versunkenen Klosters
            h=HOR-4-26*np.maximum(fbm(X/70,np.zeros(w),31)-.36,0)*2-5*fbm(X/11,np.zeros(w),37)-14*SS(330,420,X)*(1-SS(520,600,X)); m=y>h
            sl=fbm(X/9,np.full(w,y/5.),41); c=L(c,L((86,42,92),(196,96,98),sl*SS(0,9,y-h+0.)*0+sl*.8),m*1.)
            for lx,t0,wd in ((120,57,3.2),(133,63,2.4),(152,60,2.8),(290,62,2.4),(301,58,3.)):      # versunkenes Kloster: Tuerme mit Spitzdach
                ww=wd*np.clip((y-t0)/7.,0,1) if y<t0+7 else wd*(.86+.012*(y-t0)); c[np.abs(X-lx)<ww]=(74,36,84)
                if t0+9<=y<=t0+11: c[np.abs(X-lx)<.8]=(255,206,120)
            lx=420; ww=2.0+(y-50)*.085                                    # Leuchtturm
            if y>=52: q=np.abs(X-lx)<ww; c[q]=(232,222,206) if ((y-52)//5)%2==0 else (186,58,60); c[(X>lx+ww*.25)&q]*=.72
            if 47<=y<52: c[np.abs(X-lx)<3]=(60,34,70); c[np.abs(X-lx)<2]=(255,252,190)
            if 44<=y<47: c[np.abs(X-lx)<(y-43)*1.]=(120,40,54)
        return c
    # ---- Boden: Weltkoordinate X und Tiefe
    wx=(X-W0/2)/s; dep=1/s; v=dep*60; near=(y-HOR)/(H-HOR)
    edge=126+3.2*np.sin(wx/170)+2.*np.sin(wx/61+1)                                 # Kante Meer -> Schlick
    dam=150+1.6*np.sin(wx/230+2)                                                   # Kante Schlick -> Damm (Pflaster)
    # Meer
    n=fbm(wx/26+v*.7,np.full(w,v*2.1),51); t=(y-HOR)/50; sea=L((250,176,112),(40,72,112),np.full(w,min(1,t*1.5))); sea=L(sea,(24,44,88),SS(.52,.66,n)*.75*min(1,t*3))
    gl=np.exp(-((X-SUNX-(y-HOR)*.2)/(16+t*50))**2)*(1-t*.6); sea=L(sea,(255,226,150),np.clip(gl*SS(.42,.6,fbm(X/7,np.full(w,y*.9),57)),0,1)); sea=L(sea,(226,232,236),SS(.70,.76,fbm(wx/40,np.full(w,v*3.3),61))*min(1,t*2.2))
    c=sea
    # Schlick mit Pfuetzen, die den Himmel spiegeln
    n=fbm(wx/34,np.full(w,v*2.4),71); n2=fbm(wx/8,np.full(w,v*7.),75); mud=L((92,68,78),(150,104,92),n2); pud=SS(.52,.57,n); mud=L(mud,L((240,150,100),(255,206,140),n2),pud*.92); mud=L(mud,(52,38,56),(np.abs(n-.52)<.018)*1.)
    c=L(c,mud,(y>edge)*1.); c=L(c,(244,240,232),(np.abs(y-edge-1)<1.6)*(.55+.45*(n2>.4)))
    # Damm: Quader in Perspektive, Fugen laufen auf den Fluchtpunkt zu
    if y>140:
        z=(1/spd(dam.mean())-1/s) if s>0 else 0; zz=(1/s); rows=[1.44,1.29,1.165,1.055,.96,.88,.80,.7]; k=next((i for i in range(len(rows)-1) if rows[i]>=zz>rows[i+1]),0); lo=rows[k+1]; hi=rows[k]; fz=(hi-zz)/(hi-lo)
        bw=62.; off=(k*27)%62+7*np.sin(k*5.); u=(wx+off)/bw; bi=np.floor(u).astype(int); fu=u-bi; tone=np.random.default_rng(91+k).random(4096)[bi%4096]; g=fbm(wx/6,np.full(w,zz*46),83); g2=fbm(wx/30,np.full(w,zz*20),87)
        st=L((96,84,104),(188,160,150),np.clip(tone*.55+g*.6-.05,0,1)); st=L(st,(66,96,74),SS(.56,.70,g2)*.75); pxs=1/(bw*s)
        jl=fu<1.6*pxs; jr=fu>1-1.8*pxs; lin=(spd(y+1)-s)/s/ s/(hi-lo) if hi>lo else .1; top=fz<lin*1.05; bot=fz>1-lin*1.05
        st=L(st,(232,206,176),(jl|top)*.55); st=L(st,(34,26,44),(jr|bot)*.92)
        wet=SS(.60,.64,fbm(wx/44,np.full(w,zz*11),95)); st=L(st,(250,176,120),wet*.5*(fz>.15))
        c=L(c,st,(y>dam)*1.); c=L(c,(40,30,48),((y>dam-3)&(y<=dam))*.9)
    return c*(1-.10*near)
# ----------------------------------------------------------------- Farbreduktion: 8 Farben je Zeile
def grade(c,t):
    """Lichtstimmung t: 0 Abendrot .. 1 Mondnacht"""
    c=np.asarray(c,float); l=(c@np.array([.3,.55,.15]))[...,None]; night=l*np.array([.30,.42,.80])+c*np.array([.06,.10,.16])+np.array([2,4,18]); return np.clip(c*(1-t)+night*t,0,255)
def quant(a):
    y,c,prev=a; w=len(c); r=np.random.default_rng(1); S=c[r.integers(0,w,min(w*2,2600))]; qs=np.quantile(S@np.array([.3,.55,.15]),(np.arange(7)+.5)/7); l=S@np.array([.3,.55,.15])
    K=np.stack([S[np.abs(l-q).argsort()[:40]].mean(0) for q in qs]); 
    for _ in range(24):
        i=((S[:,None]-K[None])**2).sum(2).argmin(1)
        for k in range(7):
            if (i==k).any(): K[k]=S[i==k].mean(0)
            else: K[k]=S[((S-K[i])**2).sum(1).argmax()]
    K=np.round(K/17)*17; K=np.concatenate([np.zeros((1,3)),K[(K@np.array([.3,.55,.15])).argsort()]])                 # nach Helligkeit sortiert: ruhige Uebergaenge zwischen Zeilen
    B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])[y%4][np.arange(w)%4]/16.-.47
    d=((c[:,None]-K[None])**2).sum(2); o=np.argsort(d,1); i,j=o[:,0],o[:,1]; ab=K[j]-K[i]; t=((c-K[i])*ab).sum(1)/np.maximum((ab**2).sum(1),1); far=(ab**2).sum(1)>95**2; idx=np.where((t>B+.5)&~far,j,i).astype(np.uint8)
    return idx,K
def one(y): return quant((y,row(y),None))
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(12) as p: R=p.map(one,range(H),chunksize=4)
    pals=np.zeros((NP,H,8),np.uint16)
    for n in range(NP):
        for y,(i,K) in enumerate(R): g=np.clip(np.round(grade(K,n/(NP-1))/17),0,15).astype(int); pals[n,y]=g[:,0]<<8|g[:,1]<<4|g[:,2]
    pals[:,:,0]=0                                               # Farbe 0 = Rahmen, bleibt schwarz
    np.savez('build/stage.npz',pals=pals,**{f'r{y}':R[y][0] for y in range(H)}); print('Hintergrund',sum(-(-len(r[0])//8)*3 for r in R),'Bytes')
    def view(cam,n):
        im=np.zeros((H,320,3),np.uint8)
        for y in range(H): o=int(cam*spd(y)); p=pals[n,y][R[y][0][o:o+320]].astype(int); im[y]=np.stack([p>>8,p>>4&15,p&15],1)*17
        return im
    im=np.concatenate([np.concatenate([view(0,0),view(700,1)],1),np.concatenate([view(1500,3),view(2700,7)],1)],0); Image.fromarray(im).resize((1280,832),0).save('build/stage.png'); print('Farben im Bild',len(np.unique(pals[0])))
