"""Eigene Figuren von GEZEITENKLINGE: Posen, Modelle, Rendern, Farbreduktion.
Jorun (Leuchtfeuerwaechterin), Strandraeuber, Scherenwacht, Ankermann."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(_v,"1")   # ein Thread je Prozess
import numpy as np, sys, math, pickle, hashlib, inspect
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sdf import *
BAYER=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.+1/32
rad=math.radians
def ik(a,b,l1,l2,hint):
    """zweigliedrige Kette a->b, Knick Richtung hint; liefert Gelenk und erreichtes Ende"""
    a,b,hint=map(lambda v:np.array(v,float),(a,b,hint)); d=b-a; L=np.linalg.norm(d); m=(l1+l2)*.995
    if L>m: d*=m/L; b=a+d; L=m
    L=max(L,abs(l1-l2)+.5); u=d/(np.linalg.norm(d)+1e-9); c=(l1*l1+L*L-l2*l2)/(2*L); h=math.sqrt(max(l1*l1-c*c,0)); p=hint-u*(hint@u); p/=np.linalg.norm(p)+1e-9
    return a+u*c+p*h,b
def mix(p,q,t):
    r={}
    for k in p:
        a,b=p[k],q[k]; r[k]=tuple(x+(y-x)*t for x,y in zip(a,b)) if isinstance(a,tuple) else a+(b-a)*t
    return r
def frame(yaw): c,s=math.cos(rad(yaw)),math.sin(rad(yaw)); return np.array([c,0,s]),np.array([0,1.,0]),np.array([-s,0,c])
def skel(p,G):
    """G: Masse (thigh,shin,torso,neck,shw,hipw,ua,fa). Liefert Gelenkpunkte."""
    pel=np.array([p['pel'][0],p['pel'][1],0.]); l=rad(p['lean']); up=np.array([math.sin(l),math.cos(l),0]); J={'pel':pel,'up':up}
    f,_,r=frame(p['yaw']); f=f-up*(f@up); f/=np.linalg.norm(f); r=np.cross(f,up); hf,_,hr=frame(p['yaw']*.6)
    J['f'],J['r'],J['hf'],J['hr']=f,r,hf,hr; ch=pel+up*G['torso']; J['chest']=ch; J['neck']=ch+up*G['neck']
    J['head']=J['neck']+np.array([math.sin(rad(p['lean']*.5+p['head']*.6)),math.cos(rad(p['lean']*.5+p['head']*.6)),0])*G['hd']
    for s,n in ((1,'R'),(-1,'L')):
        J['sh'+n]=ch+r*G['shw']*s; J['hip'+n]=pel+hr*G['hipw']*s
        fx,fy,fa=p['foot'+n]; ank=np.array([fx,fy,G['hipw']*s*1.15]); J['fa'+n]=rad(fa)
        J['kn'+n],J['an'+n]=ik(J['hip'+n],ank,G['th'],G['sn'],(1,.15,.25*s))
    return J
def sword(p): a=rad(p['sa']); zt=rad(p['sz']); return np.array([p['grip'][0],p['grip'][1],p['grip'][2]]),np.array([math.cos(a)*math.cos(zt),math.sin(a)*math.cos(zt),math.sin(zt)])
def headax(p):
    a=rad(-p['head']-p['lean']*.35); y=rad(p['yaw']*.55); c,s=math.cos(a),math.sin(a); f=np.array([c*math.cos(y),s*math.cos(y),math.sin(y)]); u=np.array([-s,c,0.]); return np.array([f,u,np.cross(f,u)])
# ----------------------------------------------------------------- Material-Nummern
COAT,TROU,BOOT,SKIN,HAIR,SCARF,STEEL,GOLD,DARK,CLOTH,SHELL,WOOD,EYE=range(13)
def legs(s,J,G,mt,mb,w=1.):
    for n in 'LR':
        s.cap(J['hip'+n],J['kn'+n],6.6*w,4.9*w,mt,2); s.cap(J['kn'+n],J['an'+n],4.8*w,3.4*w,mt,2)
        m=(J['kn'+n]*.55+J['an'+n]*.45); s.cap(m,J['an'+n],4.7*w,4.1*w,mb,1.5)
        a=J['fa'+n]; d=np.array([math.cos(a),math.sin(a),0.]); an=J['an'+n]; s.cap(an-d*1.5+np.array([0,-1.6*w,0]),an+d*8.5*w+np.array([0,-2.2*w,.6]),3.3*w,2.5*w,mb,1.5)
def arms(s,J,G,hR,hL,ms,mf,mh,w=1.,hint=None):
    out={}
    for n,h,sg in (('R',hR,1),('L',hL,-1)):
        hi=np.array([-.55,-1,.7*sg]) if hint is None else np.array(hint[n]); e,b=ik(J['sh'+n],h,G['ua'],G['fa'],hi); out[n]=b
        s.cap(J['sh'+n],e,5.2*w,4.0*w,ms,2); s.cap(e,e*.35+b*.65,4.0*w,3.3*w,mf,1.5); s.cap(e*.4+b*.6,b,3.0*w,2.6*w,mh,1); s.ell(b,(3.3*w,3.3*w,3.3*w),mh,1.5)
    return out
# ================================================================= Heldin
GH=dict(th=27,sn=26,torso=25,neck=8,hd=10,shw=10.5,hipw=5.,ua=17,fa=18)
def jorun(p):
    s=Scene(); G=GH; J=skel(p,G); up,f,r=J['up'],J['f'],J['r']; pel,ch=J['pel'],J['chest']
    legs(s,J,G,TROU,BOOT)
    s.ell(pel+up*2,(8.2,7.5,8.2),COAT,3,[f,up,r]); s.ell(pel*.45+ch*.55-up*1,(7.2,11,8.4),COAT,4,[f,up,r]); s.ell(ch-up*2.5,(8.2,8.5,11.5),COAT,4,[f,up,r])
    for n in 'LR':                                                        # Mantelschoesse folgen den Schenkeln
        q=J['hip'+n]*.38+J['kn'+n]*.62; s.cap(J['hip'+n]+up*3,q+np.array([-1.5,0,0]),7.4,8.2,COAT,4)
    sw=p['sway']; s.chain([pel-J['hf']*3,pel+np.array([-9-sw*.5,-13,0]),pel+np.array([-13-sw,-25,0])],[6,6.5,4],COAT,4)
    s.cap(pel+up*5-r*7.8+f*2,pel+up*5+r*7.8+f*2,4.0,4.0,BOOT,0); s.ell(pel+up*5+f*7+r*2,(1.6,2.4,2.4),GOLD,0,[f,up,r])
    s.cap(ch+up*5,J['neck']+up*2,4,3.4,SKIN); hx=headax(p); hd=J['head']; ld=lambda a,b,c:hd+hx[0]*a+hx[1]*b+hx[2]*c
    s.ell(hd,(7.2,8.2,6.6),SKIN,1.5,hx); s.ell(ld(3.4,-4.6,0),(4.2,3.9,4.4),SKIN,3,hx); s.cap(ld(6.6,.6,.4),ld(8.1,-1.6,.4),1.0,1.25,SKIN,1.5)
    s.ell(ld(6.0,1.0,3.1),(1.2,1.5,1.3),EYE,0,hx); s.cap(ld(6.6,3.3,1.6),ld(4.6,3.5,5.0),.75,.75,HAIR,0); s.cap(ld(6.7,-5.0,1.),ld(5.8,-5.0,3.2),.5,.5,SCARF,0)
    s.ell(ld(-2.0,2.8,0),(7.9,7.7,7.6),HAIR,2,hx); s.ell(ld(3.0,6.6,.8),(5.4,3.0,6.0),HAIR,2,hx); s.cap(ld(-1.0,2,6.0),ld(.2,-5.5,6.2),2.6,1.5,HAIR,2)
    b=ld(-7,-1,0); s.chain([b,b+V(-5-sw*.45,-5,0),b+V(-9-sw*.9,-12+abs(sw)*.3,0),b+V(-10-sw*1.5,-20+abs(sw)*.6,0)],[3.6,3.9,3.4,1.6],HAIR,1.5)
    nk=J['neck']-up*1.5; s.ell(nk,(7.4,3.6,8.2),SCARF,2,[f,up,r]); s.chain([nk-f*5,nk-f*5+V(-9-sw*.8,-3+sw*.2,3),nk-f*5+V(-17-sw*1.4,-7+sw*.7,4)],[3.2,2.6,2.2],SCARF,1.5)
    g,d=sword(p); h=arms(s,J,G,g+d*1.5,g-d*7.0,COAT,BOOT,SKIN)
    # Gezeitenklinge: breite, leicht gekruemmte Klinge mit Ring am Heft
    n_=np.cross(d,np.array([0,0,1.])); n_/=np.linalg.norm(n_)+1e-9; w=np.cross(d,n_)
    s.cap(g-d*12,g+d*5,1.5,1.5,BOOT,0); s.ell(g-d*13.5,(2.6,2.6,2.6),GOLD,0); s.cap(g+d*5.5-n_*6,g+d*5.5+n_*6,1.8,1.8,GOLD,0)
    L=56; k=14; bc=lambda t:(g+d*(7+L*t)+n_*(4.4*t*t-.6),d*math.cos(t*.15)+n_*math.sin(t*.15))
    for i in range(k):                                                    # zwei Haelften mit Grat: je eine helle und eine dunkle Flaeche
        t=(i+.5)/k; c,d2=bc(t); n2=np.cross(w,d2); hw=(3.9+.5*t)*min(1,(1.04-t)*5)
        for sg in (1,-1): e=nrm(n2*sg*.86-w*.5); s.box(c+n2*sg*hw*.5,(L/k*.62,hw*.58,.35),[d2,e,np.cross(d2,e)],STEEL,.25)
    return s
B0=dict(pel=(0,51),lean=8.,yaw=38.,head=0.,footL=(-15.,4.,0.),footR=(14.,4.,0.),grip=(14.,66.,9.),sa=62.,sz=5.,sway=0.)
def P(b=B0,**k): r=dict(b); r.update({a:(tuple(map(float,v)) if isinstance(v,tuple) else float(v)) for a,v in k.items()}); return r
def seq(keys,n):
    """keys: [(zeit,pose)], n Bilder, weich interpoliert"""
    o=[]
    for i in range(n):
        t=keys[0][0]+(keys[-1][0]-keys[0][0])*i/max(n-1,1)
        for (a,p),(b,q) in zip(keys,keys[1:]):
            if a<=t<=b+1e-6: u=(t-a)/(b-a); o.append(mix(p,q,u*u*(3-2*u))); break
    return o
def walk(base,n,step=17.,lift=7.,bob=1.6,swing=2.):
    o=[]
    for i in range(n):
        t=i/n; q=dict(base)
        def foot(u):
            u%=1
            if u<.56: v=u/.56; return (step*(1-2*v),4.,0. if v<.75 else -28.*(v-.75)*4)
            v=(u-.56)/.44; e=v*v*(3-2*v); return (-step+2*step*e,4+lift*math.sin(math.pi*v),-28*(1-v)+14*math.sin(math.pi*v)*v*2)
        q['footR']=foot(t); q['footL']=foot(t+.5); c=math.cos(4*math.pi*t); q['pel']=(base['pel'][0],base['pel'][1]+bob*-c); a=math.sin(2*math.pi*t)
        q['yaw']=base['yaw']+7*math.cos(2*math.pi*t); q['grip']=(base['grip'][0]+swing*a,base['grip'][1]-bob*c*.8,base['grip'][2]); q['sa']=base['sa']+2.5*c; q['sway']=base.get('sway',0)+5+2.5*math.sin(4*math.pi*t+1); o.append(q)
    return o
def hero():
    A={}; b=B0
    A['idle']=[P(pel=(0,51-1.2*math.sin(math.pi*2*i/6)),grip=(14,66-1.8*math.sin(math.pi*2*i/6-.5),9),sa=62+2*math.sin(math.pi*2*i/6-.8),sway=1.5+1.5*math.sin(math.pi*2*i/6)) for i in range(6)]
    A['walk']=walk(P(pel=(0,52.5),lean=10,sway=3),10)
    cr=P(pel=(-2,33),lean=20,footL=(-17,4,-10),footR=(13,4,0),grip=(17,52,10),sa=48,head=-10)
    A['crouch']=[cr]
    A['jump']=[P(pel=(0,56),lean=4,footL=(-12,9,-40),footR=(8,10,-20),grip=(14,74,9),sa=70,sway=-7),P(pel=(0,55),lean=12,footL=(-14,17,-45),footR=(13,22,-5),grip=(15,70,9),sa=66,sway=0),P(pel=(0,55),lean=9,footL=(-13,8,-25),footR=(12,12,5),grip=(14,68,9),sa=62,sway=8)]
    w=P(pel=(-4,49),lean=-4,yaw=62,footL=(-18,4,0),footR=(13,4,0),grip=(-9,72,14),sa=158,sway=-3); m=P(pel=(6,48),lean=14,yaw=24,footL=(-17,4,-12),footR=(20,4,0),grip=(24,68,13),sa=28,sz=10,sway=9); e=P(pel=(8,47),lean=17,yaw=4,footL=(-17,4,-18),footR=(20,4,0),grip=(24,62,4),sa=-24,sz=-8,sway=12)
    A['slash']=seq([(0,b),(1.6,w),(2.3,w),(3.4,m),(4.2,e),(5,e),(7,b)],8)
    w=P(pel=(-3,52),lean=-9,yaw=48,footL=(-17,4,0),footR=(11,5,8),grip=(-3,96,8),sa=128,head=-6,sway=-4); m=P(pel=(7,49),lean=16,yaw=24,footL=(-17,4,-16),footR=(22,4,0),grip=(25,78,9),sa=42,sway=9); e=P(pel=(10,43),lean=30,yaw=16,footL=(-18,4,-24),footR=(23,4,0),grip=(31,44,9),sa=-22,sway=14)
    A['chop']=seq([(0,b),(2,w),(2.8,w),(3.8,m),(4.7,e),(5.8,e),(8,b)],9)
    w=P(cr,yaw=60,lean=8,grip=(-5,44,14),sa=172); m=P(cr,pel=(3,31),yaw=22,lean=26,grip=(24,36,12),sa=8,footR=(20,4,0),sway=8); e=P(cr,pel=(5,31),yaw=6,lean=28,grip=(24,30,4),sa=-12,footR=(20,4,0),sway=11)
    A['sweep']=seq([(0,cr),(1.5,w),(2,w),(3.2,m),(4,e),(4.8,e),(6,cr)],7)
    w=P(A['jump'][1],grip=(0,92,8),sa=120,lean=-4); e=P(A['jump'][1],grip=(27,56,9),sa=-34,lean=26,sway=8); A['air']=[w,mix(w,e,.55),e]
    A['parry']=[P(pel=(-3,50),lean=0,yaw=44,grip=(20,62,12),sa=98,sz=8,footL=(-17,4,0),footR=(12,4,0))]
    A['hit']=[P(pel=(-5,49),lean=-15,yaw=54,head=-14,grip=(8,60,14),sa=30,footL=(-18,4,0),footR=(11,4,10),sway=-9),P(pel=(-3,47),lean=22,yaw=34,head=16,grip=(16,50,12),sa=10,sway=6)]
    A['fall']=seq([(0,A['hit'][0]),(1,P(pel=(-9,42),lean=-38,yaw=50,head=-10,grip=(4,62,14),sa=10,footL=(-15,4,0),footR=(16,9,20),sway=-8)),(2,P(pel=(-11,22),lean=-62,yaw=48,head=-6,grip=(3,40,16),sa=-3,footL=(8,4,10),footR=(24,8,30),sway=-4)),(3,P(pel=(-10,8),lean=-86,yaw=45,head=4,grip=(0,14,18),sa=0,footL=(24,4,45),footR=(34,4,50),sway=2))],4)
    A['win']=seq([(0,b),(1,P(pel=(0,53),lean=-3,yaw=52,head=-10,grip=(12,92,10),sa=84,footL=(-10,4,0),footR=(10,4,0),sway=4))],3)[1:]
    return A
SW={'slash':(2,5),'chop':(3,6),'sweep':(2,5),'air':(0,2)}     # Bilder mit Schweif: Bereich des Klingenwinkels
# ================================================================= Strandraeuber
GR=dict(th=27,sn=27,torso=24,neck=7,hd=9,shw=9.5,hipw=4.6,ua=18,fa=19)
def raider(p):
    s=Scene(); G=GR; J=skel(p,G); up,f,r=J['up'],J['f'],J['r']; pel,ch=J['pel'],J['chest']; sw=p['sway']
    legs(s,J,G,DARK,BOOT,.86); s.ell(pel*.5+ch*.5,(6.6,14,7.6),CLOTH,3,[f,up,r]); s.ell(ch-up*1,(7.6,7.5,11.5),CLOTH,4,[f,up,r])
    for n in 'LR': s.cap(J['hip'+n]+up*3,J['hip'+n]*.5+J['kn'+n]*.5,6.6,7.0,CLOTH,4)
    s.cap(pel+up*4-r*7,pel+up*4+r*7,3.4,3.4,WOOD,0); s.chain([ch+up*4-f*4,ch-f*12-up*12+V(-sw*.4,0,0),pel-f*13+V(-3-sw,-8,0),pel+V(-17-sw*1.6,-24,0)],[8,9,8.5,4],CLOTH,5)
    hx=headax(p); hd=J['head']; ld=lambda a,b,c:hd+hx[0]*a+hx[1]*b+hx[2]*c
    s.ell(ld(1.5,-1.5,0),(6.2,7.2,5.6),SKIN,1,hx); s.cap(ld(6.6,-.5,0),ld(10.2,-3.2,0),1.6,1.0,SKIN,1); s.ell(ld(4,-6.4,0),(4.2,4.4,4.4),WOOD,1,hx)
    s.ell(ld(5.6,.8,3.0),(1.5,1.1,1.6),EYE,0,hx); s.ell(ld(-2.6,1.8,0),(8.6,9.4,8.2),CLOTH,3,hx); s.cap(ld(-3,9,0),ld(-13-sw*.3,4,0),4.5,1.5,CLOTH,4); s.cap(ld(5,6.2,-5),ld(5,6.2,5),2.2,2.2,CLOTH,2)
    g,d=sword(p); arms(s,J,G,g+d*13,g-d*9,CLOTH,WOOD,SKIN,.88)
    s.cap(g-d*26,g+d*42,1.7,1.7,WOOD,0); n_=np.array([d[1],-d[0],0]); t=g+d*42; s.cap(g+d*38,t+d*13,2.2,.5,STEEL,0); s.chain([t+d*1,t+d*4+n_*7,t-d*1+n_*11,t-d*6+n_*10.5],[1.9,1.9,1.5,.5],STEEL,1)
    return s
def raider_anims():
    b=P(pel=(0,52),lean=14,yaw=36,footL=(-15,4,0),footR=(13,4,0),grip=(14,60,9),sa=34,sz=0); A={}
    A['walk']=walk(P(b,pel=(0,52)),8,16,7)
    w=P(b,pel=(-5,51),lean=-3,yaw=58,grip=(-2,72,13),sa=22,sway=-3); e=P(b,pel=(9,48),lean=26,yaw=10,grip=(34,68,8),sa=-3,footR=(24,4,0),footL=(-17,4,-20),sway=10); A['thrust']=seq([(0,b),(1.5,w),(2.2,w),(3,e),(4,e),(5.5,b)],6)
    w=P(b,pel=(-3,53),lean=-10,yaw=48,grip=(0,90,8),sa=112,sway=-4); e=P(b,pel=(9,46),lean=32,yaw=16,grip=(30,48,8),sa=-24,footR=(23,4,0),footL=(-17,4,-22),sway=12); A['hook']=seq([(0,b),(1.6,w),(2.4,w),(3.2,mix(w,e,.6)),(3.8,e),(4.5,e),(6,b)],7)
    A['hit']=[P(b,pel=(-6,50),lean=-18,yaw=52,head=-16,grip=(8,62,12),sa=64,sway=-8)]
    A['fall']=seq([(0,A['hit'][0]),(1,P(b,pel=(-10,40),lean=-42,yaw=50,head=-12,grip=(2,60,12),sa=40,footR=(16,10,25),sway=-6)),(2,P(b,pel=(-12,20),lean=-66,yaw=48,grip=(2,36,14),sa=14,footL=(8,4,10),footR=(23,9,35))),(3,P(b,pel=(-10,7),lean=-87,yaw=45,head=4,grip=(4,11,16),sa=2,footL=(24,4,45),footR=(34,4,50)))],4)
    return A
# ================================================================= Scherenwacht
GC=dict(th=24,sn=24,torso=25,neck=4,hd=8,shw=15,hipw=7.5,ua=18,fa=18)
def crab(p):
    s=Scene(); G=GC; J=skel(p,G); up,f,r=J['up'],J['f'],J['r']; pel,ch=J['pel'],J['chest']
    legs(s,J,G,DARK,SHELL,1.12)
    for n in 'LR': s.ell(J['kn'+n]+V(1,1,0),(5.6,6,5.6),SHELL,1)
    s.ell(pel+up*4,(10,10,11),CLOTH,4,[f,up,r]); s.ell(ch-up*4,(11,13,14),SHELL,3,[f,up,r])
    for i in range(3): s.cap(pel+up*(5+i*5.2)+f*7-r*6,pel+up*(5+i*5.2)+f*7+r*6,3.4,3.4,CLOTH,0)
    bk=ch-f*9+up*1; s.ell(bk,(11.5,17,17),SHELL,2,[f,up,r])
    for a,b in ((14,-2),(9,-9),(1,-12),(-7,-11)): c=bk+up*a+f*b*.9; dd=nrm(up*a*.9+f*b); s.cap(c-dd*2,c+dd*7,3.2,.5,GOLD,0)
    hx=headax(p); hd=J['head']+f*4; ld=lambda a,b,c:hd+hx[0]*a+hx[1]*b+hx[2]*c
    s.ell(hd,(8,7,8),SHELL,2,hx); s.ell(ld(4.5,-3,0),(5,4,5.6),CLOTH,1,hx)
    for z in (-3.6,3.6): s.cap(ld(4,4,z),ld(8,10,z*1.25),1.5,1.2,CLOTH,0); s.ell(ld(8.6,11.5,z*1.3),(2.3,2.3,2.3),EYE,0)
    for z in (-2,2): s.cap(ld(8,-4,z),ld(8.5,-9,z*1.5),1.4,.6,GOLD,0)
    # Schere rechts (vorn), kleiner Buckler-Arm links
    g,d=sword(p); n_=np.array([-d[1],d[0],0]); op=p['open']; hR=g-d*6; hL=ch+f*13-up*13-r*4
    arms(s,J,G,hR,hL,SHELL,SHELL,CLOTH,1.15); s.ell(hL+f*3,(3,8.5,8.5),SHELL,0,[f,up,r]); s.ell(hL+f*6,(2,3,3),GOLD,0,[f,up,r])
    s.ell(g+d*4,(13,10.5,7.5),SHELL,2,[d,n_,np.cross(d,n_)])
    for sg,L,rr in ((1,27,6.2),(-1,23,4.8)):
        a=rad(op)*sg*.5; d2=d*math.cos(a)+n_*math.sin(a); n2=np.array([-d2[1],d2[0],0])*sg; c=g+d*9+n_*sg*4.5; s.chain([c,c+d2*L*.5+n2*3.2,c+d2*L+n2*-1.2],[rr,rr*.86,1.1],SHELL,1.5)
        for q in (.42,.62,.8): s.ell(c+d2*L*q-n2*(rr*.62),(1.5,1.5,1.5),GOLD,0)
    return s
def crab_anims():
    b=P(pel=(0,46),lean=14,yaw=34,footL=(-15,4,0),footR=(14,4,0),grip=(27,58,12),sa=22,sz=0); b['open']=22.; A={}
    A['walk']=walk(b,8,13,5,1.8,2.5)
    w=P(b,pel=(-5,45),lean=-6,yaw=56,grip=(8,70,16),sa=52); w['open']=64.; e=P(b,pel=(9,42),lean=26,yaw=10,grip=(43,56,10),sa=0,footR=(24,4,0),footL=(-17,4,-18)); e['open']=4.; A['snap']=seq([(0,b),(1.6,w),(2.6,w),(3.4,e),(4.2,e),(6,b)],7)
    g=P(b,pel=(-2,44),lean=6,yaw=30,grip=(20,66,13),sa=80); g['open']=8.; A['guard']=[g]
    h=P(b,pel=(-5,45),lean=-12,yaw=48,head=-12,grip=(16,52,14),sa=-10); h['open']=50.; A['hit']=[h]
    k=P(b,pel=(-8,34),lean=-34,yaw=46,grip=(12,56,14),sa=40,footR=(17,8,25)); k['open']=60.; l=P(b,pel=(-8,13),lean=-78,yaw=40,grip=(4,26,18),sa=24,footL=(20,4,40),footR=(28,5,50)); l['open']=30.; A['fall']=seq([(0,h),(1,k),(2,l)],4)[1:]
    return A
# ================================================================= Ankermann (Endgegner)
GA=dict(th=27,sn=27,torso=30,neck=5,hd=12,shw=18,hipw=8.5,ua=21,fa=21)
def anchor(p):
    s=Scene(); G=GA; J=skel(p,G); up,f,r=J['up'],J['f'],J['r']; pel,ch=J['pel'],J['chest']
    legs(s,J,G,CLOTH,BOOT,1.45)
    for n in 'LR': s.ell(J['kn'+n]+V(1,0,0),(8,5,8),WOOD,1)
    s.ell(pel+up*5,(13,12,14),CLOTH,4,[f,up,r]); s.ell(pel*.5+ch*.5,(13.5,18,15.5),CLOTH,4,[f,up,r]); s.ell(ch,(13,12,18),CLOTH,4,[f,up,r])
    s.cap(pel+up*5-r*11+f*2,pel+up*5+r*11+f*2,5,5,WOOD,0); s.ell(pel+up*5+f*14,(2,4,4),GOLD,0,[f,up,r]); s.ell(ch+up*7,(12,4.5,15.5),GOLD,1,[f,up,r])
    for a in range(-2,3): s.ell(ch+up*8+f*math.cos(a*.6)*11+r*math.sin(a*.6)*14,(1.7,1.7,1.7),STEEL,0)
    hx=headax(p); hd=J['head']+f*2; ld=lambda a,b,c:hd+hx[0]*a+hx[1]*b+hx[2]*c
    s.ell(hd,(12.5,12.5,12),GOLD,1,hx); s.cap(ld(-1,11,0),ld(-1,14,0),3,2.4,STEEL,0)
    for c,ax in ((ld(11,0,0),hx[0]),(ld(3,0,11.3),hx[2]*.92+hx[0]*.4)):
        ax=nrm(ax); s.cap(c-ax*2,c+ax*1.6,6.0,5.4,STEEL,0); s.cap(c,c+ax*3.4,4.2,3.6,EYE,0); u=np.array([0,1.,0]); s.cap(c+ax*6-u*4,c+ax*6+u*4,.7,.7,STEEL,0)
    s.chain([ld(-11,2,3),ld(-20,-4,4),ch-f*16-up*4,pel-f*14+up*6],[2.6,2.6,2.6,2.6],DARK,1)
    g,d=sword(p); arms(s,J,G,g+d*9,g-d*9,CLOTH,CLOTH,DARK,1.5)
    s.cap(g-d*22,g+d*36,2.8,3.4,STEEL,0); n_=np.array([-d[1],d[0],0]); e=g+d*36; z=np.array([0,0,1.])
    s.cap(g-d*17-n_*9,g-d*17+n_*9,2,2,WOOD,0); s.ell(g-d*25,(4,4,1.6),STEEL,0,[d,n_,z])
    for sg in (1,-1): s.chain([e,e+n_*sg*11-d*3,e+n_*sg*20-d*11],[4.6,4.0,2.6],STEEL,1); s.chain([e+n_*sg*15-d*13,e+n_*sg*21-d*8,e+n_*sg*24-d*16],[1.6,3.4,.8],STEEL,1)
    return s
def anchor_anims():
    b=P(pel=(0,53),lean=10,yaw=34,footL=(-18,5,0),footR=(16,5,0),grip=(20,62,17),sa=58,sz=0); A={}
    A['walk']=walk(b,8,14,6,2.,2.)
    for q in A['walk']: q['footL']=(q['footL'][0]-2,q['footL'][1]+1,q['footL'][2]); q['footR']=(q['footR'][0]+1,q['footR'][1]+1,q['footR'][2])
    w=P(b,pel=(-5,54),lean=-10,yaw=46,grip=(-4,104,12),sa=112); e=P(b,pel=(9,47),lean=34,yaw=16,grip=(38,42,12),sa=-26,footR=(26,5,0),footL=(-20,5,-20)); A['slam']=seq([(0,b),(2,w),(3,w),(3.8,mix(w,e,.55)),(4.4,e),(5.4,e),(7.4,b)],8)
    w=P(b,pel=(-6,51),lean=-2,yaw=64,grip=(-12,62,20),sa=170); e=P(b,pel=(8,49),lean=20,yaw=6,grip=(34,56,10),sa=-4,footR=(25,5,0),footL=(-20,5,-18)); A['swing']=seq([(0,b),(1.6,w),(2.4,w),(3.4,mix(w,P(e,sa=20),.62)),(4,e),(5,e),(7,b)],7)
    A['hit']=[P(b,pel=(-5,51),lean=-14,yaw=46,head=-10,grip=(14,56,18),sa=40)]
    A['fall']=seq([(0,A['hit'][0]),(1,P(b,pel=(-4,32),lean=6,yaw=36,head=14,grip=(30,40,16),sa=60,footL=(-26,5,-50),footR=(14,5,0))),(2,P(b,pel=(2,24),lean=58,yaw=30,head=20,grip=(48,18,16),sa=8,footL=(-26,5,-60),footR=(-14,5,-50))),(3,P(b,pel=(4,14),lean=84,yaw=26,head=10,grip=(52,8,16),sa=2,footL=(-40,5,-70),footR=(-34,5,-70)))],4)[1:]
    return A
# ----------------------------------------------------------------- Farben (4 Bit je Kanal)
HPAL=['','112','630','a61','fb2','124','358','933','d75','fb9','811','d42','088','467','9bd','fff']   # Sprites 17..31
HR={COAT:[1,2,3,4],TROU:[1,5,6],BOOT:[1,2,7],SKIN:[7,8,9],HAIR:[1,10,11],SCARF:[5,12,14],STEEL:[6,13,14,15],GOLD:[2,3,4,15],EYE:[1],DARK:[1,5]}
# Playfield 1: 1 Umriss, 2 Stahl/Holz dunkel, 3 hell, 4 Haut/Holz, 5-7 je Gegnerart
PF={'raider':['','112','557','eef','b85','132','264','5a7'],'crab':['','112','557','eef','c96','611','c31','f84'],'anchor':['','112','557','eef','b85','234','468','fc4']}
PR={'raider':{CLOTH:[1,5,6,7],DARK:[1,5],BOOT:[1,2,4],WOOD:[1,2,4],SKIN:[2,4,4,3],STEEL:[2,2,3],EYE:[1]},
 'crab':{SHELL:[1,5,6,7],CLOTH:[5,4,4,3],DARK:[1,5,2],GOLD:[4,3,3],EYE:[3],STEEL:[2,3]},
 'anchor':{CLOTH:[1,5,6,6],BOOT:[1,2,2],WOOD:[1,2,4],GOLD:[1,4,7,7,3],STEEL:[1,2,3],DARK:[1,1,5],EYE:[1,5,3]},
 'jorun':{STEEL:[1,2,3],GOLD:[2,4,4]}}
BOX={'jorun':(-88,104,-1,160),'raider':(-72,104,-1,140),'crab':(-60,104,-1,120),'anchor':(-72,112,-1,150)}
MODEL={'jorun':(jorun,hero),'raider':(raider,raider_anims),'crab':(crab,crab_anims),'anchor':(anchor,anchor_anims)}
def ramps_of(w): return HR if w=='jorun' else HR2 if w=='jorun2' else PR[w]
def shade_idx(m,sh,sp,ramps,bay):
    r=ramps[m]; v=np.clip(sh*1.12+sp*(.55 if m in (STEEL,GOLD,SHELL) else .06),0,.999)*len(r); i=int(v); fr=v-i
    if fr+(bay-.5)*.62>1 and i<len(r)-1: i+=1
    elif fr+(bay-.5)*.62<0 and i>0: i-=1
    return r[i]
def job(a):
    # Cache: nur Bilder neu rechnen, deren Pose, Modell oder Farben sich geaendert haben
    who=a[0]; src=[inspect.getsource(f) for f in (*((sys.modules[MODEL[who][0].__module__].blade,) if who=='jorun2' else ()),MODEL[who][0],near2d,legs,arms,skel,ik,sword,headax,job_,shade_idx,Scene,dist,render)]
    h=hashlib.md5(repr((a,src,ramps_of(who),BOX[who],GH,GR,GC,GA,getattr(sys.modules[MODEL[who][0].__module__],{'harp':'GP','guard':'GB','lord':'GL'}.get(who,'GH')))).encode()).hexdigest(); fn=f'build/cache/{h}.pkl'
    if os.path.exists(fn): return pickle.load(open(fn,'rb'))
    r=job_(a); pickle.dump(r,open(fn,'wb')); return r
def job_(a):
    who,an,i,p,arc=a; x0,x1,y0,y1=BOX[who]; m,sh,sp,z=render(MODEL[who][0](p),x0,x1,y0,y1); H,W=m.shape; o=np.zeros((H,W),np.uint8); ramps=ramps_of(who)
    solid=m>=0; pm=np.pad(solid,1); zz=np.pad(z,1,constant_values=-999)
    for y,x in zip(*np.where(solid)):
        nb=[zz[y,x+1],zz[y+2,x+1],zz[y+1,x],zz[y+1,x+2]]; edge=max(nb)-z[y,x]>7.5 and m[y,x] not in (STEEL,EYE)
        o[y,x]=1 if edge else shade_idx(m[y,x],sh[y,x],sp[y,x],ramps,BAYER[y%4,x%4])
    nbr=pm[:-2,1:-1]|pm[2:,1:-1]|pm[1:-1,:-2]|pm[1:-1,2:]; ol=nbr&~solid; o[ol]=1
    body=(solid&(m!=STEEL)&(m!=GOLD))|(ol)
    steel=np.zeros_like(solid); st=(m==STEEL)|((m==GOLD)&(who.startswith('jorun'))); steel|=st
    if arc is not None:                                                       # Schweif der Klinge: gerasterter Bogen
        (g0,s0),(g1,s1)=arc; Y,X=np.mgrid[0:H,0:W]; px=X+x0+.5; py=y1-Y-.5; n=40; best=np.zeros((H,W))
        for k in range(n):
            t=k/(n-1); gx=g0[0]+(g1[0]-g0[0])*t; gy=g0[1]+(g1[1]-g0[1])*t; a_=rad(s0+(s1-s0)*t); dx,dy=px-gx,py-gy; u=dx*math.cos(a_)+dy*math.sin(a_); v=np.abs(-dx*math.sin(a_)+dy*math.cos(a_))
            best=np.maximum(best,np.where((u>62-26*t)&(u<67)&(v<2.0+u*.012),t,0))
        ar=(o==0)&(best>0)&(px>g1[0]-24)&(best*1.05>BAYER[Y%4,X%4]); o[ar]=np.where(best[ar]>.72,15,14) if who.startswith('jorun') else 3; steel|=ar
    return who,an,i,o,steel,p
def arcs(who,an,ps,i):
    if not who.startswith('jorun') or an not in SW: return None
    a,b=SW[an]
    return ((ps[i-1]['grip'],ps[i-1]['sa']),(ps[i]['grip'],ps[i]['sa'])) if a<i<=b and abs(ps[i]['sa']-ps[i-1]['sa'])>9 else None
def allframes(whos):
    J=[]
    for w in whos:
        for an,ps in MODEL[w][1]().items(): J+=[(w,an,i,p,arcs(w,an,ps,i)) for i,p in enumerate(ps)]
    os.makedirs('build/cache',exist_ok=True)
    with Pool(12) as po: return po.map(job,J,chunksize=1)
def rgb(h): return [int(c,16)*17 for c in h] if h else [70,96,140]
def sheet(rs,who,fn,z=2):
    from PIL import Image
    pal=np.array([rgb(c) for c in (HPAL if who.startswith('jorun') else PF[who])],np.uint8); fr=[r for r in rs if r[0]==who]; n=8; H,W=fr[0][3].shape; R=-(-len(fr)//n); im=np.full((R*H,n*W,3),pal[0],np.uint8)
    for k,r in enumerate(fr): y,x=k//n*H,k%n*W; im[y:y+H,x:x+W]=pal[r[3]]
    Image.fromarray(im).resize((n*W*z//1,R*H*z),0).save(fn)
if __name__=='__main__':
    whos=sys.argv[1:] or list(MODEL); rs=allframes(whos)
    for w in whos: sheet(rs,w,f'build/sheet_{w}.png',1); pickle.dump([r for r in rs if r[0]==w],open(f'build/fig_{w}.pkl','wb')); print(w,sum(r[0]==w for r in rs))
