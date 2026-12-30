"""Buehnen von Level 2 'Salzhafen' (Gassen, Nacht bis Morgengrauen) und Level 3 'Glutburg' (Halle mit Decke, Fackeln).
Jede Buehne besteht aus Abschnitten: Band (ein Tempo) oder Perspektive (Tempo waechst je Zeile). 'wrap' = alle 1024 Kamerapixel periodisch."""
import numpy as np, sys, os
os.environ.setdefault('OMP_NUM_THREADS','1')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import L,SS,W0,H,CAM,NP,quant,fbm,vn,rng
from PIL import Image
PERIOD=1024; S1=43008; K1=593; FH=142                       # Wand 0,65625; Boden waechst um K1/65536 je Zeile (Fuesse: 1,0)
# (erste Zeile, Anzahl, wrap, Tempo*65536, Zuwachs*65536)
SEG={1:[(0,14,0,round(.24*65536),0),(14,14,0,round(.16*65536),0),(28,14,0,round(.10*65536),0),(42,36,0,round(.07*65536),0),(78,130,0,round(.09*65536),round(.91/102*65536))],
     2:[(0,42,0,round(.10*65536),0),(42,FH-42,0,S1,0),(FH,H-FH,1,S1,K1)],
     3:[(0,36,1,S1+36*1290,-1290),(36,FH-36,1,S1,0),(FH,H-FH,1,S1,K1)]}
def spd(lv,y):
    for a,n,w,s,k in SEG[lv]:
        if a<=y<a+n: return (s+k*(y-a))/65536,w
def width(lv,y): s,w=spd(lv,y); return (int((PERIOD-1 if w else CAM)*s)+W0+16+15)//16*16
def pn(x,y,per,seed,o=3):
    """Rauschen, in x periodisch mit per Gitterpunkten"""
    r=0; t=0
    for i in range(o):
        T=np.random.default_rng(seed+i).random((64,per<<i)); u=x*2**i; v=y*2**i; a=np.floor(u).astype(int); b=np.floor(v).astype(int); f=u-a; g=v-b; f=f*f*(3-2*f); g=g*g*(3-2*g); G=lambda p,q:T[q%64,p%(per<<i)]
        r=r+((G(a,b)*(1-f)+G(a+1,b)*f)*(1-g)+(G(a,b+1)*(1-f)+G(a+1,b+1)*f)*g)*.5**i; t+=.5**i
    return r/t
# ================================================================= Level 2: Fassaden als ein Bild (Tempo 0,656)
def sky2(y): return L((14,18,52),(70,84,140),min(1,(y/120)**1.1))
def town():
    w=width(2,42); X=np.arange(w,dtype=float); y0=42; hh=FH-y0; Y=np.arange(y0,FH,dtype=float)[:,None]; XX=np.repeat(X[None],hh,0); YY=np.repeat(Y,w,1)
    im=np.zeros((hh,w,3)); im[:]=np.array([sky2(y) for y in range(y0,FH)])[:,None]; lit=np.zeros((hh,w)); im0=im.copy(); r=np.random.default_rng(21)
    # Hafen in den Luecken: Wasser und Masten
    sea=YY>118; im[sea]=(34,50,92); im[sea&(fbm(XX/9,YY*1.3,5)>.58)]=(120,140,190)
    for i,x in enumerate(np.arange(30,w,61)):
        t=54+(i*37)%26; m=(np.abs(XX-x)<1.2)&(YY>t); im[m]=(26,24,44)
        for q,l in ((8,15),(24,20)): im[(np.abs(YY-(t+q))<.8)&(np.abs(XX-x)<l)]=(26,24,44)
        s=np.abs(XX-x)-(YY-t)*.55; im[(np.abs(s)<.45)&(YY>t)&(YY<118)]=(30,30,54)
        im[(YY>112)&(YY<122)&(np.abs(XX-x)<24-(YY-112)*.6)]=(44,30,40)
    x=-20; k=0; PL=[(188,170,140),(168,128,104),(140,150,160),(196,186,166),(170,140,96)]; RF=[(122,52,46),(74,66,92),(104,74,50)]
    def rect(a,b,c,d,col): im[(XX>=a)&(XX<b)&(YY>=c)&(YY<d)]=col
    def win(cx,cy,ww,wh,on,arch=0):
        rect(cx-ww-2,cx+ww+2,cy-wh-2,cy+wh+2,(66,44,34)); m=(np.abs(XX-cx)<ww)&(np.abs(YY-cy)<wh); im[m]=(255,206,96) if on else (38,48,84)
        if on: im[m&(YY<cy-wh*.2)]=(255,232,150); lit[:]=np.maximum(lit,np.exp(-np.hypot((XX-cx)/1.3,YY-cy-3)/11))
        im[m&((np.abs(XX-cx)<.8)|(np.abs(YY-cy)<.6))]=(66,44,34); rect(cx-ww-3,cx+ww+3,cy+wh+2,cy+wh+4,(120,86,60))
        for sg in (-1,1): a=cx+sg*(ww+4.5); rect(a-2.5,a+2.5,cy-wh-1,cy+wh+1,(62,96,92) if k%2 else (110,50,44)); im[(np.abs(XX-a)<2)&(np.abs(YY-cy)<wh)&(YY.astype(int)%3==0)]=(40,46,58)
    while x<w:
        if k in (6,13):                                     # Hafenluecke
            x+=74 if k==6 else 60; k+=1; continue
        bw=int(r.integers(92,142)); ev=int(r.integers(80,96)); p=np.array(PL[k%5],float); rf=np.array(RF[k%3],float); a,b=x,x+bw; cx=(a+b)/2; gable=k%2==0; big=k==9
        if big: bw=96; b=x+bw; cx=(a+b)/2; ev=78; p=np.array((150,146,158.)); gable=False
        n=fbm(XX/7,YY/7,60+k,3); wall=(XX>=a)&(XX<b)&(YY>=ev); im[wall]=(p*(.72+.45*n[...,None]))[wall]
        # Dach
        if gable:
            top=max(44,ev-int(bw*.42)); sl=(ev+4-top)/(bw/2+7); rr=(YY>=top+np.abs(XX-cx)*sl)&(YY<ev+3); inner=(YY>=top+7+np.abs(XX-cx)*sl)&(YY<ev+3)
            im[rr]=rf*.62; tl=rr&~inner; im[tl]=(rf*(1.05))[None]; im[inner]=(p*(.62+.4*n[...,None]))[inner]
            for q in (.33,.72): yy=top+(ev-top)*q+7; im[inner&(np.abs(YY-yy)<1.5)]=(78,50,38)
            im[inner&(np.abs(XX-cx)<1.4)]=(78,50,38); win(cx,ev-13,5,5,r.random()<.6)
        else:
            top=ev-26 if not big else ev-14; sk=(YY-top)*.35; rr=(YY>=top)&(YY<ev+3)&(XX>=a-5+(ev-YY)*.4)&(XX<b+5-(ev-YY)*.4); row=((YY-top)/4).astype(int); tile=((XX+row%2*4)%8<1.1)|((YY-top)%4<1)
            im[rr]=(rf*(.75+.5*n[...,None]))[rr]; im[rr&tile]=rf*.5; im[(YY>=top)&(YY<top+2)&(XX>=a+4)&(XX<b-4)]=rf*1.4
            q=a+bw*(.25+.5*r.random()); rect(q-5,q+5,top-10,top+6,(110,72,66)); rect(q-6.5,q+6.5,top-12,top-9,(70,50,56))
        rect(a-4,b+4,ev+2,ev+5,(44,30,34))
        if big:                                             # Glockenturm der Hafenkirche
            rect(cx-17,cx+17,54,ev+4,(136,130,146)); im[(YY>=43)&(YY<54)&(np.abs(XX-cx)<(YY-42)*1.75)]=(96,60,66); m=(np.abs(XX-cx)<17)&(YY>=54)&(YY<ev+4); im[m&(((YY%8)<1)|(((XX+(YY//8%2)*8)%16)<1))]=(92,88,108); im[m&(XX>cx+9)]*=.7
            m=(np.abs(XX-cx)<7)&(YY>57)&(YY<73); im[m]=(30,30,56); im[(np.hypot(XX-cx,(YY-65)*.8)<4.6)&(YY<69)]=(214,164,72); rect(cx-20,cx+20,74,77,(92,88,108))
            for q in (-30,30): win(cx+q,103,5,9,True)
            m=(np.abs(XX-cx)<11)&(YY>108-np.sqrt(np.maximum(0,121-(XX-cx)**2))*.9); im[m]=(74,46,34); im[m&((XX-cx).astype(int)%5==0)]=(46,28,26)
        else:
            tb=(82,54,42); mid=ev+(FH-ev)*.45                # Fachwerk
            for q in np.linspace(a+2,b-2,max(3,bw//32)+1): im[wall&(np.abs(XX-q)<1.7)&(YY<126)]=tb
            for q in (ev+6,mid): im[wall&(np.abs(YY-q)<1.6)]=tb
            for q,s in ((a+2,1),(b-2,-1)): im[wall&(np.abs((XX-q)*s-(YY-ev-6)*.8)<1.6)&(YY<mid)]=tb
            ws=np.linspace(a,b,4)[1:-1]; [win(q,ev+(mid-ev)*.55+2,6,6.5,r.random()<.55) for q in ws]
            d=ws[k%2]; e=ws[1-k%2]; rect(d-10,d+10,mid+3,FH,(58,38,34)); rect(d-8,d+8,mid+6,FH,(124,72,44) if k%3 else (56,92,96)); im[(np.abs(XX-d)<8)&(YY>mid+6)&((XX-d).astype(int)%4==0)]*=.65; im[np.hypot(XX-d-5,YY-128)<1.4]=(240,196,90)
            win(e,mid+11,8,7,True)
            if k%3==1: rect(d+13,d+31,mid+1,mid+3,(44,30,34)); rect(d+17,d+31,mid+5,mid+17,(150,96,52)); im[np.hypot(XX-d-24,YY-mid-11)<4]=(240,200,110)
        base=(YY>=128)&(XX>=a)&(XX<b)&(np.abs(im-np.array((58,38,34))).sum(2)>1)&(big|(np.abs(XX-(ws[k%2] if not big else -99))>10)); im[base]=(np.array((112,108,120.))*(.6+.6*n[...,None]))[base]; im[base&(((YY-128)%5<1)|(((XX+(YY-128)//5%2*7)%14)<1.2))]=(52,50,66)
        im[wall&(XX>b-5)]*=.68; im[wall&(YY<ev+9)&(YY>=ev+5)]*=.7; x=b+(0 if r.random()<.7 else 10); k+=1
    im00=im.copy(); em=0*im[...,0]+((im[...,0]>236)&(im[...,2]<175)); amb=im*np.array([.62,.68,.95]); amb+=(lit[...,None]*np.array([190,112,34.]))*(.35+im/300); im=np.where(em[...,None]>0,im,amb); sk=(np.abs(im0-im00).max(2)==0); im[sk]=im0[sk]
    im[-2:]*=.6; return np.clip(im,0,255)
def ground2(y):
    s,_=spd(2,y); w=width(2,y); X=np.arange(w,dtype=float); wx=(X-168)/s; zz=1/s; i=int(np.floor(zz*17)); fz=zz*17-i; cw=PERIOD/40; u=wx/cw+(i%2)*.5; b=np.floor(u); f=u-b; tone=np.random.default_rng(300+i).random(40)[(b%40).astype(int)]
    lw=(1/s-1/spd(2,min(y+1,H-1))[0])*17 if y<H-1 else .15; g=pn(wx/8,np.full(w,zz*40),128,310); c=L((70,72,96),(150,150,170),tone*.55+g*.55-.1); e=np.minimum(f,1-f)*cw*s; round_=(np.minimum(e/3.2,1)); c*=(.55+.45*round_)[:,None]
    c=L(c,(24,24,44),((e<1.1)|(fz<max(.16,lw*.8)))*.9); c=L(c,(190,196,220),((fz>1-max(.2,lw))&(e>2.5))*.35)
    wet=SS(.52,.62,pn(wx/64,np.full(w,zz*7),16,320)); gl=sum(np.exp(-(((wx-q+512)%1024-512)/26)**2) for q in (90,250,400,610,770,940)); c=L(c,(255,190,92),np.clip(gl*wet*.75+gl*.12,0,.85)); c=L(c,(78,92,150),wet*.35*(1-np.clip(gl,0,1)))
    c=c*.66
    if y<146: c=L(c,(34,32,48),.7)                          # Rinnstein
    return np.clip(c,0,255)
def row2(y):
    if y<42:
        w=width(2,y); X=np.arange(w,dtype=float); c=np.repeat(sky2(y)[None],w,0); d=np.hypot(X-232,(y-21)); c=c+(np.exp(-np.maximum(d-11,0)/16)*62)[:,None]*np.array([.7,.8,1.]); m=d<11; cr=np.hypot(X-227,y-18)
        c[m]=(232,234,214); c[m&(fbm(X/4,np.full(w,y/4.),3)>.56)]=(196,200,196)
        st=np.random.default_rng(700+y).random(w)>.991; c[st&(d>16)]=(226,232,255); n=fbm(X/42,np.full(w,y/7.),17); return np.clip(L(c,(96,104,156),SS(.55,.72,n)*.7),0,255)
    return TOWN[y-42] if y<FH else ground2(y)
def grade2(c,t):
    """0 tiefe Nacht .. 1 Morgengrauen; Lichter (Fenster, Laternen) bleiben hell"""
    c=np.asarray(c,float); warm=np.clip((c[...,0]-c[...,2]-60)/70,0,1)[...,None]*np.clip((c[...,0]-150)/60,0,1)[...,None]; l=(c@np.array([.3,.55,.15]))[...,None]
    dawn=c*np.array([1.02,.86,.80])+l*np.array([.42,.20,.14])+np.array([16,6,2]); return np.clip((c*.95*(1-t)+dawn*t)*(1-warm)+c*(1-.12*t)*warm,0,255)
# ================================================================= Level 3: Halle, Periode 672 Bildpunkte an der Wand
FL=(255,138,28); FY=(255,232,136); FR=(66,86)               # Flammenzeilen: Farbe 6 und 7 gehoeren dort nur der Flamme
def hall():
    w=width(3,36); hh=FH-36; XX,YY=np.meshgrid(np.arange(w,dtype=float),np.arange(36,FH,dtype=float)); P=XX%672; B=P%168; bay=(P//168).astype(int); r=((YY-36)//11).astype(int); u=P+(r%2)*14; b=(u//28).astype(int)%24
    T=np.random.default_rng(41).random((12,24)); n=pn(P/7,YY/7,96,43); im=L((92,84,92),(168,150,140),np.clip(T[r,b]*.55+n*.6-.1,0,1)); im[((YY-36)%11<1.2)|((u%28)<1.2)]=(44,38,46); im[((YY-36)%11>9.8)|((u%28)>26.8)]*=.8
    # Fenster (ungerade Joche) und Banner (gerade Joche) zu beiden Seiten der Fackel
    for cx in (42,126):
        d=np.abs(B-cx); o=bay%2==0
        q=o&(d<15)&(YY>48)&(YY<104-np.abs(d-7.5)*1.1); fold=.8+.25*np.sin(B*.8+1); im[q]=(np.array((168,30,34.))*fold[...,None])[q]; im[q&(d>12.4)]=(222,160,54); im[(o&(d<18)&(np.abs(YY-48)<1.6))]=(210,150,60)
        fl=np.hypot((B-cx)/6.5,(YY-76)/10)<1-.5*np.clip((70-YY)/12,0,1); im[q&fl]=(240,176,60); im[q&(np.hypot((B-cx)/3,(YY-79)/5)<1)]=(168,30,34)
        q=~o&(d<13)&(YY>54+13-np.sqrt(np.maximum(0,169-d*d)))&(YY<104); im[~o&(d<16.5)&(YY>50+16-np.sqrt(np.maximum(0,272-d*d)))&(YY<107)]=(116,104,108); im[q]=L((26,34,84),(70,84,150),(YY-54)/60)[q]; im[q&((d<1)|(np.abs((d-7))<.7)|(np.abs((YY-66)%14)<.9))]=(22,18,30)
    # Pfeiler
    d=np.minimum(P%168,168-P%168); q=d<15; cy=np.sqrt(np.maximum(0,1-(d/15)**2)); sd=np.where(P%168<84,1,-1)*d/15; im[q]=(np.array((166,150,142.))*(.30+.75*cy)[...,None]*(.85+.3*n[...,None]))[q]; im[q&((YY-40)%23<1.2)]*=.55
    for a,e,ww in ((40,46,20),(46,49,17),(128,134,18),(134,FH,21)): im[(d<ww)&(YY>=a)&(YY<e)]=(np.array((184,166,152.))*(.55+.5*np.clip(1-d/ww,0,1))[...,None])[(d<ww)&(YY>=a)&(YY<e)]; im[(d<ww)&(np.abs(YY-e+.5)<.6)]=(48,40,48)
    im[YY<40]=(120,104,100); im[YY<37]=(40,32,38); im[(YY>=135)&(d>=21)]=(76,68,78); im[(YY>=135)&(YY<136)]=(140,124,120)
    # Licht: Fackel in jeder Jochmitte
    D=np.hypot((B-84),(YY-72)*1.05); I=.20+1.15*np.exp(-D/34)+.18*np.exp(-D/90); im=im*(I[...,None]*np.array([1.18,.80,.52])+np.array([.10,.11,.20])); win=(im.max(2)*0)
    # Halter und Flamme
    d=np.abs(B-84); im[(d<2)&(YY>=86)&(YY<104)]=(70,44,30); im[(d<6-(YY-86)*.55)&(YY>=86)&(YY<93)]=(120,84,50); im[(d<7)&(YY>=85)&(YY<87)]=(200,140,70); im[(d<4)&(YY>=100)&(YY<103)]=(60,50,54)
    F=np.zeros((hh,w),int); t=(86-YY)/20.; wv=1.7*np.sin(YY*.55+bay*1.7)*np.clip(t,0,1); dd=np.abs(B-84-wv); wd=7.2*np.clip(1-t,0,1)**.75*np.clip((86.5-YY)/3,.55,1); F[(YY>=66)&(YY<86)&(dd<wd)]=1; F[(YY>=71)&(YY<86)&(dd<wd*.5)]=2
    return np.clip(im,0,255),F
def glow(wx): return sum(np.exp(-(((wx-(84+168*i-168)/.65625+512)%1024-512)/54)**2) for i in range(4))   # Weltort der Fackeln
def ceil3(y):
    s,_=spd(3,y); w=width(3,y); X=np.arange(w,dtype=float); wx=(X-168)/s; zz=1/s; g=pn(wx/6,np.full(w,zz*60),1,51)*0+pn(wx/8,np.full(w,zz*40),128,53); c=L((58,36,30),(128,84,56),g)
    bm=np.abs((wx+128/2-128)%128-64); c=L(c,(34,20,20),(bm*s<1.6+13*s)*.85); c=L(c,(170,112,66),((bm>13)&(bm*s<13*s+1.6))*.9); fz=(zz*9)%1; c=L(c,(26,16,20),(fz<.17)*.8); c=L(c,(150,100,62),((fz>.17)&(fz<.27))*.6)
    li=.22+.95*glow(wx)*np.exp(-(36-y)/15.)+.12*np.exp(-(36-y)/30.); return np.clip(c*(li[:,None]*np.array([1.25,.8,.5])+np.array([.10,.10,.17])),0,255)
def floor3(y):
    s,_=spd(3,y); w=width(3,y); X=np.arange(w,dtype=float); wx=(X-168)/s; zz=1/s; rows=[1.53,1.42,1.30,1.18,1.07,.97,.88,.79,.7]; k=next((i for i in range(8) if rows[i]>=zz>rows[i+1]),0); fz=(rows[k]-zz)/(rows[k]-rows[k+1]); lw=(zz-1/spd(3,min(y+1,H-1))[0])/(rows[k]-rows[k+1]) if y<H-1 else .1
    u=wx/64+(k%2)*.5; b=np.floor(u); f=u-b; e=np.minimum(f,1-f)*64*s; tone=np.random.default_rng(500+k).random(16)[(b%16).astype(int)]; g=pn(wx/8,np.full(w,zz*44),128,511); c=L((78,70,82),(160,142,136),np.clip(tone*.6+g*.5-.05,0,1)); c=L(c,(30,24,34),((e<.9)|(fz>1-lw*1.05))*.9); c=L(c,(206,180,160),((fz<lw)&(e>1))*.4)
    car=163<=y<=199                                          # roter Laeufer mit Goldborte
    if car:
        c=L((116,18,28),(168,34,36),g); pat=np.abs(((wx/32)%1)-.5)*2+np.abs((zz-.995)/.15); c=L(c,(206,140,50),(np.abs(pat-1)<.09)*.8)
        if y in (165,166,196,197): c[:]=(214,154,56)
        if y in (163,199): c[:]=(52,14,24)
    gl=glow(wx); li=.36+.80*gl*np.exp(-(y-FH)/42.)+.10*np.exp(-(y-FH)/30.); c=c*(li[:,None]*np.array([1.2,.82,.55])+np.array([.10,.10,.17])); sp=np.exp(-(((wx-(84-168)/.65625+128)%256-128)/9)**2)*np.exp(-(y-FH)/22.)*(0 if car else 1); c=L(c,(255,176,74),np.clip(sp*(.5+.5*(g>.45)),0,.8)); c*=.62 if y<FH+2 else 1
    return np.clip(c,0,255)
def grade3(c,t):
    """Feuerschein: 0 geduckt .. 1 auflodernd; kuehle Flaechen (Fenster) bleiben ruhig"""
    c=np.asarray(c,float); warm=np.clip((c[...,0]-c[...,2]+10)/60,0,1)[...,None]; return np.clip(c*(1+warm*(np.array([.80,.72,.66])*(1-t)+np.array([1.14,1.10,1.02])*t-1)),0,255)
# ----------------------------------------------------------------- Vordergrundstreifen, Periode 640
def strip(lv):
    SH=22; s=np.zeros((SH,640),np.uint8); yy,xx=np.mgrid[0:SH,0:640]; g=np.random.default_rng(3+lv).random((SH,640)); r=np.random.default_rng(80+lv)
    def put(m,v): s[m]=np.clip(v,1,7)[m] if isinstance(v,np.ndarray) else v
    if lv==2:                                                 # Faesser, Kisten, Tauwerk
        for x,kd in ((40,0),(66,0),(150,1),(262,2),(330,0),(352,1),(470,1),(500,0),(590,2)):
            d=xx-x
            if kd==0: ht=17; w=9.5+1.5*np.sin((SH-yy)/ht*np.pi); m=(np.abs(d)<w)&(yy>SH-ht); put(m,(3.6-np.abs(d+2.5)*.33+(g-.5)*.7).astype(int)); put(m&(np.isin(yy,(SH-13,SH-5))),5); put(m&((np.abs(d)>w-1)|(yy==SH-ht+1)),1); put(m&(np.abs(d)%4<.5)&(np.abs(d)<w-1)&~np.isin(yy,(SH-13,SH-5)),1)
            if kd==1: m=(np.abs(d)<14)&(yy>SH-19+(x%5)); put(m,(2.6+(g-.5)*.9+(d<0)*.6).astype(int)); q=(np.abs(d)>11)|(yy<SH-15+(x%5))|(np.abs(d-(yy-SH+8)*1.4)<1.7); put(m&q,(3.4+(g-.5)).astype(int)); put(m&((np.abs(d)>13)|(np.abs(np.abs(d)-10.5)<.6)|(yy==SH-18+(x%5))),1)
            if kd==2:
                for j in range(4): m=(np.abs(yy-(SH-3-j*3.4))<1.9)&(np.abs(d)<17-j*2); put(m,6); put(m&((d+yy)%4<2),7); put(m&(np.abs(yy-(SH-1.6-j*3.4))<.6),1)
    else:                                                     # Truemmer, Kette, glimmende Glut
        hh=3+3*np.sin(np.arange(640)/640*2*np.pi*5+1)
        for i in range(34):
            x=(i*131)%640; w=6+(i*7)%9; h=5+(i*11)%(11 if i%3 else 6); d=(xx-x+320)%640-320; m=(np.abs(d+(SH-yy)*.12)<w-(SH-yy)*.25)&(yy>SH-h); put(m,(3.3-(yy-(SH-h))*.22-(d>w*.4)*1.1+(g-.5)).astype(int)); e=m&~np.roll(m,1,0); put(e,4); put(m&~np.roll(m,-1,1),1)
        for x in (110,300,520):
            d=xx-x; q=np.hypot(d/19.,(yy-SH)/8.)<1; put(q,1); put(q&(g>.35),5); put(q&(g>.62),6); put(q&(g>.86),7)
    return np.concatenate([s,s[:,:352]],1)
STRIPPAL={1:['102','214','326','538','a68','132','364'],2:['112','421','742','a63','667','752','ca6'],3:['102','213','435','767','811','e51','fc4']}
# ----------------------------------------------------------------- Farbreduktion je Zeile
def one(a):
    lv,y,c,F=a
    if F is None: return quant((y,c,None))
    m=F>0; bg=c[~m]; w=len(c); r=np.random.default_rng(1); S=bg[r.integers(0,len(bg),2600)]; l=np.array([.3,.55,.15]); qs=np.quantile(S@l,(np.arange(5)+.5)/5); K=np.stack([S[np.abs(S@l-q).argsort()[:40]].mean(0) for q in qs])
    for _ in range(24):
        i=((S[:,None]-K[None])**2).sum(2).argmin(1)
        for k in range(5):
            if (i==k).any(): K[k]=S[i==k].mean(0)
    K=np.round(K/17)*17; K=np.concatenate([np.zeros((1,3)),K[(K@l).argsort()],[FL,FY]]); B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])[y%4][np.arange(w)%4]/16.-.47; Q=K[:6]
    d=((c[:,None]-Q[None])**2).sum(2); o=np.argsort(d,1); i,j=o[:,0],o[:,1]; ab=Q[j]-Q[i]; t=((c-Q[i])*ab).sum(1)/np.maximum((ab**2).sum(1),1); far=(ab**2).sum(1)>95**2; ix=np.where((t>B+.5)&~far,j,i).astype(np.uint8); ix[F==1]=6; ix[F==2]=7; return ix,K
def build(lv,pool):
    global TOWN
    if lv==2: TOWN=town(); J=[(2,y,row2(y),None) for y in range(H)]; gr=grade2
    else: im,F=hall(); J=[(3,y,ceil3(y) if y<36 else im[y-36] if y<FH else floor3(y),F[y-36] if FR[0]<=y<FR[1] else None) for y in range(H)]; gr=grade3
    for y,j in enumerate(J): assert len(j[2])==width(lv,y),(lv,y,len(j[2]),width(lv,y))
    R=pool.map(one,J,chunksize=4); pals=np.zeros((NP,H,8),np.uint16)
    for n in range(NP):
        for y,(i,K) in enumerate(R):
            g=np.clip(np.round(gr(K,n/(NP-1))/17),0,15).astype(int)
            if lv==3: q=(g[:,1]>=g[:,0])&(g[:,2]<=g[:,1]); g[q,1]=np.maximum(g[q,0]-1,0); g[q,2]=np.minimum(g[q,2],g[q,1])      # kein Gruenstich in dunklen Toenen
            pals[n,y]=g[:,0]<<8|g[:,1]<<4|g[:,2]
    pals[:,:,0]=0; np.savez(f'build/stage{lv}.npz',pals=pals,**{f'r{y}':R[y][0] for y in range(H)}); print('Buehne',lv,sum(len(r[0])//8*3 for r in R),'Bytes')
    st=strip(lv); sp=[0]+[int(c,16) for c in STRIPPAL[lv]]
    def view(cam,n):
        v=np.zeros((H,320,3),np.uint8)
        for y in range(H):
            s,wr=spd(lv,y); o=int((cam%PERIOD if wr else cam)*s); p=pals[n,y][R[y][0][o:o+320]].astype(int)
            if y>=186: q=st[y-186][int(cam*1.5)%640:][:320]; p=np.where(q>0,np.array(sp)[q],p)
            v[y]=np.stack([p>>8,p>>4&15,p&15],1)*17
        return v
    a=np.concatenate([np.concatenate([view(0,0),view(700,2)],1),np.concatenate([view(1400,4),view(2720,7)],1)],0); Image.fromarray(a).resize((1280,832),0).save(f'build/stage{lv}.png')
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(10) as p: [build(lv,p) for lv in ([int(x) for x in sys.argv[1:]] or [2,3])]
