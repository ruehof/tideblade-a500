"""Figuren fuer Level 2 und 3: Jorun ohne Mantel, Nachtwaechter, Harpunier, Burgwache, Glutfuerst."""
from figures import *
import figures as F
FIRE,FUR=13,14
def jorun2(p):
    """Amazone: Harnisch aus Blaustahl mit Goldrand, freie Arme und freier Bauch, lederner Streifenschurz ueber kurzer Hose, Beinschienen"""
    s=Scene(); G=GH; J=skel(p,G); up,f,r=J['up'],J['f'],J['r']; pel,ch=J['pel'],J['chest']; sw=p['sway']
    for n in 'LR':
        h,k,an=J['hip'+n],J['kn'+n],J['an'+n]; s.cap(h,k,6.5,4.7,SKIN,2); s.cap(k,an,4.5,3.3,SKIN,2); s.cap(h,h*.5+k*.5,7.2,6.3,CLOTH,1)      # kurze Hose
        s.cap(k*.86+an*.14,an,5.2,4.2,COAT,1); s.ell(k+V(1.2,0,0),(5.4,5.8,5.4),COAT,0); s.cap(k*.7+an*.3,k*.7+an*.3+V(.1,.1,0),5.4,5.4,GOLD,0)
        a=J['fa'+n]; d=np.array([math.cos(a),math.sin(a),0.]); s.cap(an-d*1.5+np.array([0,-1.6,0]),an+d*8.5+np.array([0,-2.2,.6]),3.4,2.6,BOOT,1.5)
    s.ell(pel+up*2,(8.0,7.5,8.6),CLOTH,2,[f,up,r]); s.ell(pel*.5+ch*.5,(6.2,10,7.6),SKIN,4,[f,up,r]); s.ell(ch-up*1,(5.6,6.0,9.4),SKIN,3,[f,up,r])
    s.ell(ch-up*4.2+f*.6,(8.8,8.6,11.6),COAT,2,[f,up,r]); s.ell(ch+up*1.2+f*.6,(8.0,5.8,10.6),COAT,4,[f,up,r]); s.cap(ch-up*10.5-r*7.6+f*1.4,ch-up*10.5+r*7.6+f*1.4,2.9,2.9,GOLD,0)
    for sg in (-1,1): s.cap(ch-up*2+r*sg*5+f*4.5,ch+up*4.6+r*sg*7,2.6,2.6,COAT,3)
    s.cap(pel+up*5.5-r*7.6+f*1.5,pel+up*5.5+r*7.6+f*1.5,3.0,3.0,BOOT,0); s.ell(pel+up*5.5+f*8.2,(1.6,2.8,2.8),GOLD,0,[f,up,r])
    for n,sg in (('L',-1),('R',1)):                                                                   # Streifenschurz, faellt bis zur Mitte des Oberschenkels
        for q in (-1.,-.5,0.,.5,1.):
            a=pel+up*3.5+r*sg*5.5+f*q*6.5; b=J['hip'+n]*.36+J['kn'+n]*.64+f*q*8.6+np.array([-1-sw*.15,0,sg*2.6]); s.cap(a,b,2.9,3.0,CLOTH if q in (-1.,0.,1.) else BOOT,0); s.ell(b+f*.5,(1.5,1.5,3.2),GOLD,0)
    s.cap(ch+up*4,J['neck']+up*2,3.6,3.2,SKIN,2); hx=headax(p); hd=J['head']; ld=lambda a,b,c:hd+hx[0]*a+hx[1]*b+hx[2]*c
    s.ell(hd,(7.2,8.2,6.6),SKIN,1.5,hx); s.ell(ld(3.4,-4.6,0),(4.2,3.9,4.4),SKIN,3,hx); s.cap(ld(6.6,.6,.4),ld(8.1,-1.6,.4),1.0,1.25,SKIN,1.5)
    s.ell(ld(6.0,1.0,3.1),(1.2,1.5,1.3),EYE,0,hx); s.cap(ld(6.6,3.3,1.6),ld(4.6,3.5,5.0),.75,.75,HAIR,0); s.cap(ld(6.7,-5.0,1.),ld(5.8,-5.0,3.2),.5,.5,BOOT,0)
    s.ell(ld(-2.0,2.8,0),(7.9,7.7,7.6),HAIR,2,hx); s.ell(ld(3.0,6.6,.8),(5.4,3.0,6.0),HAIR,2,hx); s.cap(ld(-1.0,2,6.0),ld(.2,-5.5,6.2),2.6,1.5,HAIR,2)
    s.chain([ld(7.2,4.4,0),ld(5.4,4.6,5.6),ld(-2,4.4,7.8),ld(-8.8,4,3)],[1.2]*4,SCARF,0)             # Stirnband
    b=ld(-7,-1,0); s.chain([b,b+V(-5-sw*.45,-5,0),b+V(-9-sw*.9,-12+abs(sw)*.3,0),b+V(-10-sw*1.5,-20+abs(sw)*.6,0)],[3.6,3.9,3.4,1.6],HAIR,1.5)
    g,d=sword(p); arms(s,J,G,g+d*1.5,g-d*7.0,SKIN,COAT,SKIN)
    for n,sg in (('L',-1),('R',1)): s.ell(J['sh'+n]+up*1.8+r*sg*1.2,(6.2,5.0,5.8),COAT,0,[f,up,r])
    blade(s,g,d); return s
def blade(s,g,d):
    n_=np.cross(d,np.array([0,0,1.])); n_/=np.linalg.norm(n_)+1e-9; w=np.cross(d,n_)
    s.cap(g-d*12,g+d*5,1.5,1.5,BOOT,0); s.ell(g-d*13.5,(2.6,2.6,2.6),GOLD,0); s.cap(g+d*5.5-n_*6,g+d*5.5+n_*6,1.8,1.8,GOLD,0)
    L=56; k=14; bc=lambda t:(g+d*(7+L*t)+n_*(4.4*t*t-.6),d*math.cos(t*.15)+n_*math.sin(t*.15))
    for i in range(k):
        t=(i+.5)/k; c,d2=bc(t); n2=np.cross(w,d2); hw=(3.9+.5*t)*min(1,(1.04-t)*5)
        for sg in (1,-1): e=nrm(n2*sg*.86-w*.5); s.box(c+n2*sg*hw*.5,(L/k*.62,hw*.58,.35),[d2,e,np.cross(d2,e)],STEEL,.25)
# ================================================================= Nachtwaechter: hoher Hut, langer Mantel, Laterne und Knueppel
def watch(p):
    s=Scene(); G=GR; J=skel(p,G); up,f,r=J['up'],J['f'],J['r']; pel,ch=J['pel'],J['chest']; sw=p['sway']
    legs(s,J,G,DARK,BOOT,.92); s.ell(pel*.5+ch*.5,(8.2,15,9),CLOTH,3,[f,up,r]); s.ell(ch-up*2,(8.4,8,11.8),CLOTH,4,[f,up,r])
    for n in 'LR': q=J['hip'+n]*.3+J['kn'+n]*.7; s.cap(J['hip'+n]+up*3,q,7.0,7.6,CLOTH,4)
    s.chain([pel-f*3,pel+V(-9-sw*.5,-14,0),pel+V(-12-sw,-27,0)],[6,6,4.4],CLOTH,4); s.cap(pel+up*4-r*7,pel+up*4+r*7,4.2,4.2,WOOD,0)
    for i in range(3): s.ell(pel*(1-i*.3)+ch*i*.3+up*7+f*8.6,(1.1,1.1,1.1),STEEL,0)
    s.ell(ch+up*3,(10,3.6,12.5),DARK,2,[f,up,r]); hx=headax(p); hd=J['head']; ld=lambda a,b,c:hd+hx[0]*a+hx[1]*b+hx[2]*c
    s.ell(hd,(6.8,7.8,6.2),SKIN,1,hx); s.cap(ld(6.2,.4,0),ld(9.4,-1.6,0),1.5,1.6,SKIN,1); s.ell(ld(5.6,1.6,3.0),(1.3,1.1,1.5),EYE,0,hx); s.ell(ld(3.2,-5.4,0),(4.8,4.6,5.2),STEEL,1,hx)
    s.ell(ld(0,5.2,0),(12.5,1.7,11),DARK,0,hx); s.cap(ld(-.5,6,0),ld(-2,17,0),6.4,5.4,DARK,0); s.cap(ld(-.6,8,0),ld(-.8,9,0),6.8,6.7,WOOD,0)
    g,d=sword(p); hL=ch+f*(17+p['open']*.3)-up*(9-p['open']*.35)-r*3; h=arms(s,J,G,g,hL,CLOTH,CLOTH,SKIN,.95)
    s.cap(g-d*5,g+d*20,1.7,2.4,WOOD,0); s.cap(g+d*20,g+d*33,3.6,4.6,WOOD,0)
    for i in range(4): a=i*1.57+.4; n_=np.array([-d[1],d[0],0])*math.cos(a)+np.array([0,0,1.])*math.sin(a); s.cap(g+d*(25+i%2*5)+n_*3,g+d*(25+i%2*5)+n_*7,1.2,.4,STEEL,0)
    b=h['L']+V(3,-11,2); s.cap(h['L'],b+V(0,6,0),.7,.7,STEEL,0); s.box(b,(4,5,4),np.eye(3),EYE2,.5)
    for y in (-5.8,5.8): s.cap(b+V(-3,y,0),b+V(3,y,0),3.2,3.2,DARK,0)
    for x in (-4,4): s.cap(b+V(x,-5,3.6),b+V(x,5,3.6),.8,.8,DARK,0)
    return s
EYE2=15
def watch_anims():
    b=P(pel=(0,53),lean=6,yaw=36,footL=(-14,4,0),footR=(12,4,0),grip=(4,58,17),sa=62,sz=0); b['open']=0.; A={}
    A['walk']=walk(b,8,15,6)
    w=P(b,pel=(-3,53),lean=-8,yaw=50,grip=(-6,88,14),sa=118); e=P(b,pel=(9,46),lean=30,yaw=12,grip=(30,46,12),sa=-18,footR=(23,4,0),footL=(-17,4,-20)); A['club']=seq([(0,b),(1.6,w),(2.6,w),(3.3,mix(w,e,.6)),(4,e),(5,e),(6.4,b)],7)
    w=P(b,pel=(-4,52),lean=-4,yaw=20,grip=(-8,54,16),sa=80); w['open']=-14.; e=P(b,pel=(8,49),lean=20,yaw=50,grip=(-2,56,18),sa=100,footR=(22,4,0),footL=(-17,4,-16)); e['open']=62.; A['lamp']=seq([(0,b),(1.5,w),(2.2,w),(3,e),(4,e),(5.2,b)],6)
    h=P(b,pel=(-6,50),lean=-17,yaw=50,head=-15,grip=(4,62,16),sa=80,sway=-8); A['hit']=[h]
    A['fall']=fallen(b,h,3); return A
def fallen(b,h,n,y=9):
    k=P(b,pel=(-9,34),lean=-46,yaw=48,head=-10,grip=(2,48,15),sa=30,footR=(16,9,25)); k2=P(b,pel=(-10,y),lean=-85,yaw=44,head=4,grip=(2,14,18),sa=4,footL=(24,4,45),footR=(33,4,50)); return seq([(0,h),(1,k),(2.2,k2)],n+1)[1:]
# ================================================================= Harpunier (Endgegner Level 2)
GP=dict(th=28,sn=28,torso=30,neck=5,hd=10,shw=16,hipw=7.5,ua=21,fa=21)
def harp(p):
    s=Scene(); G=GP; J=skel(p,G); up,f,r=J['up'],J['f'],J['r']; pel,ch=J['pel'],J['chest']; sw=p['sway']
    legs(s,J,G,DARK,BOOT,1.3); s.ell(pel*.55+ch*.45,(13,17,14),CLOTH,4,[f,up,r]); s.ell(ch,(12,11,16.5),CLOTH,4,[f,up,r])
    s.ell(pel*.55+ch*.45+f*3.4,(11.6,16,10.5),WOOD,1,[f,up,r])                                       # Lederschuerze
    for n in 'LR': q=J['hip'+n]*.4+J['kn'+n]*.6; s.cap(J['hip'+n],q+f*3,8,7.4,WOOD,3)
    s.cap(pel+up*7-r*12+f*2,pel+up*7+r*12+f*2,3.6,3.6,BOOT,0); s.ell(ch+up*5-f*2,(12,6,16),FUR,2,[f,up,r])
    s.chain([ch+up*6-r*11+f*4,ch-up*4+f*13,pel+up*9+r*11+f*3],[1.6]*3,STEEL,0)                        # Tau quer ueber der Brust
    hx=headax(p); hd=J['head']+f*3; ld=lambda a,b,c:hd+hx[0]*a+hx[1]*b+hx[2]*c
    s.ell(hd,(8.6,9.4,8),SKIN,1,hx); s.cap(ld(8,.6,0),ld(10.6,-1.6,0),1.8,2.1,SKIN,1); s.ell(ld(7,2,3.6),(1.5,1.2,1.7),EYE,0,hx); s.cap(ld(8,4,1),ld(6,4.2,5.6),1.1,1.1,FUR,0)
    s.ell(ld(5,-8,0),(6.6,8.6,7),FUR,3,hx); s.cap(ld(7,-12,0),ld(8,-20,0),4.6,1.2,FUR,3); s.ell(ld(-1.4,5.6,0),(9.6,6.4,9),CLOTH,1,hx); s.cap(ld(-3,5,-8),ld(-3,5,8),3.2,3.2,FUR,2)
    g,d=sword(p); arms(s,J,G,g+d*12,g-d*12,CLOTH,SKIN,SKIN,1.4); n_=np.array([-d[1],d[0],0])
    s.cap(g-d*34,g+d*40,1.9,1.9,WOOD,0); t=g+d*40; s.cap(t,t+d*12,1.7,1.5,STEEL,0); s.chain([t+d*24,t+d*12+n_*5.5],[.6,1.7],STEEL,1); s.chain([t+d*24,t+d*12-n_*5.5],[.6,1.7],STEEL,1); s.cap(t+d*10,t+d*22,2.6,1.4,STEEL,1)
    return s
def harp_anims():
    b=P(pel=(0,55),lean=10,yaw=36,footL=(-18,5,0),footR=(16,5,0),grip=(16,64,15),sa=26,sz=0); A={}
    A['walk']=walk(b,8,15,6,1.8,2.)
    w=P(b,pel=(-6,53),lean=-6,yaw=60,grip=(-8,76,17),sa=8); e=P(b,pel=(10,50),lean=26,yaw=10,grip=(30,74,10),sa=-1,footR=(26,5,0),footL=(-20,5,-20)); A['thrust']=seq([(0,b),(1.6,w),(2.4,w),(3.2,e),(4.2,e),(6,b)],7)
    w=P(b,pel=(-5,51),lean=2,yaw=60,grip=(-6,48,19),sa=-24); e=P(b,pel=(8,46),lean=30,yaw=12,grip=(28,30,12),sa=-12,footR=(25,5,0),footL=(-20,5,-20)); A['low']=seq([(0,b),(1.6,w),(2.4,w),(3.2,e),(4.2,e),(6,b)],7)
    h=P(b,pel=(-5,53),lean=-14,yaw=46,head=-10,grip=(10,60,17),sa=50); A['hit']=[h]; A['fall']=fallen(b,h,3,12); return A
# ================================================================= Burgwache: Harnisch, Waffenrock, Schild, Streitkolben
GB=dict(th=25,sn=25,torso=25,neck=5,hd=9,shw=13,hipw=6.4,ua=18,fa=18)
def guard(p):
    s=Scene(); G=GB; J=skel(p,G); up,f,r=J['up'],J['f'],J['r']; pel,ch=J['pel'],J['chest']; sw=p['sway']
    legs(s,J,G,STEEL,STEEL,1.08)
    for n in 'LR': s.ell(J['kn'+n]+V(1.5,.5,0),(5.4,5.6,5.4),STEEL,0); q=J['hip'+n]*.42+J['kn'+n]*.58; s.cap(J['hip'+n]+up*2,q,7,7.6,CLOTH,4)
    s.ell(pel*.5+ch*.5,(9,14,10.5),CLOTH,3,[f,up,r]); s.ell(ch-up*2,(10,9,13.5),CLOTH,3,[f,up,r]); s.cap(pel+up*5-r*8,pel+up*5+r*8,4.4,4.4,WOOD,0)
    for n,sg in (('L',-1),('R',1)): s.ell(J['sh'+n]+up*1.5+r*sg*1.5,(7.4,6.4,7),STEEL,0,[f,up,r])
    hx=headax(p); hd=J['head']+up*1; ld=lambda a,b,c:hd+hx[0]*a+hx[1]*b+hx[2]*c
    s.ell(hd,(8.4,9.6,7.8),STEEL,1,hx); s.cap(ld(0,-3,0),ld(0,-7,0),7.4,7.8,STEEL,1); s.cap(ld(7.4,1.2,-1),ld(6,1.2,5.6),1.2,1.2,EYE,0); s.cap(ld(8.4,3,0),ld(8.6,-6,0),1.1,.8,STEEL,0)
    s.chain([ld(-1,9,0),ld(-5,13,0),ld(-12-sw*.4,10,0),ld(-15-sw*.7,3,0)],[2.6,3.8,3.4,1.2],CLOTH,2)  # Helmbusch
    g,d=sword(p); hL=ch+f*p['open']-up*9-r*2; h=arms(s,J,G,g,hL,STEEL,STEEL,DARK,1.1)
    s.cap(g-d*6,g+d*24,1.6,1.7,WOOD,0); s.ell(g+d*28,(6,5,5),STEEL,0,[d,np.array([-d[1],d[0],0]),np.array([0,0,1.])])
    for i in range(5): a=i*1.257; n_=np.array([-d[1],d[0],0])*math.cos(a)+np.array([0,0,1.])*math.sin(a); s.cap(g+d*28+n_*3,g+d*28+n_*8,1.7,.7,STEEL,0)
    c=h['L']+f*5; sr=nrm(r*.75+f*.65); sf=nrm(np.cross(sr,up)); sf=sf if sf@f>0 else -sf
    s.ell(c,(2.4,17,11.5),WOOD,0,[sf,up,sr]); s.ell(c+sf*.9,(2.2,14.6,9.4),CLOTH,0,[sf,up,sr]); s.ell(c+sf*2.4,(2.2,4,4),STEEL,0,[sf,up,sr]); return s
def guard_anims():
    b=P(pel=(0,48),lean=9,yaw=34,footL=(-14,4,0),footR=(13,4,0),grip=(0,56,18),sa=70,sz=0); b['open']=15.; A={}
    A['walk']=walk(b,8,14,5,1.8,2.)
    w=P(b,pel=(-4,48),lean=-6,yaw=54,grip=(-9,84,15),sa=122); w['open']=11.; e=P(b,pel=(9,43),lean=27,yaw=8,grip=(32,50,14),sa=-8,footR=(24,4,0),footL=(-17,4,-18)); e['open']=6.; A['mace']=seq([(0,b),(1.6,w),(2.6,w),(3.4,e),(4.2,e),(6,b)],7)
    k=P(b,pel=(-2,44),lean=4,yaw=24,grip=(-8,50,17),sa=100); k['open']=20.; A['guard']=[k]
    h=P(b,pel=(-5,46),lean=-14,yaw=48,head=-12,grip=(-4,60,17),sa=100); A['hit']=[h]; A['fall']=fallen(b,h,3,10); return A
# ================================================================= Glutfuerst (Endgegner Level 3)
GL=dict(th=29,sn=29,torso=31,neck=5,hd=11,shw=17,hipw=8,ua=21,fa=21)
def lord(p):
    s=Scene(); G=GL; J=skel(p,G); up,f,r=J['up'],J['f'],J['r']; pel,ch=J['pel'],J['chest']; sw=p['sway']
    legs(s,J,G,DARK,CLOTH,1.35)
    for n in 'LR': s.ell(J['kn'+n]+V(2,1,0),(6.4,7.4,6.6),CLOTH,0); s.cap(J['kn'+n]+V(4,3,0),J['kn'+n]+V(9,9,0),2,.4,GOLD,0)
    s.ell(pel+up*4,(11,10,12.5),DARK,4,[f,up,r]); s.ell(pel*.5+ch*.5,(10.5,16,13),CLOTH,3,[f,up,r]); s.ell(ch-up*1,(12.5,11.5,16.5),CLOTH,3,[f,up,r])
    for i in range(3): s.cap(ch+up*(3-i*6)+f*(10.5-i)-r*5,ch+up*(0-i*6)+f*(11-i)+r*5,1.3,1.3,FIRE,0)  # Glutrisse im Panzer
    s.cap(pel+up*6-r*10+f*2,pel+up*6+r*10+f*2,3.6,3.6,GOLD,0)
    s.chain([ch+up*6-f*7,ch-f*17-up*14+V(-sw*.4,0,0),pel-f*17+V(-4-sw,-10,0),pel+V(-23-sw*1.6,-34,0)],[9,9.5,9,5],DARK,5)
    for n,sg in (('L',-1),('R',1)): c=J['sh'+n]+up*2+r*sg*2; s.ell(c,(9,7.4,8.4),CLOTH,0,[f,up,r]); [s.cap(c+up*4+f*q,c+up*(13-abs(q))+f*q*1.7,2.2,.4,GOLD,0) for q in (-5,0,5)]
    hx=headax(p); hd=J['head']+up*1; ld=lambda a,b,c:hd+hx[0]*a+hx[1]*b+hx[2]*c
    s.ell(hd,(9,10.4,8.6),CLOTH,1,hx); s.ell(ld(4,-6,0),(6,5.4,6.4),CLOTH,2,hx); s.cap(ld(8.4,1.2,-1),ld(6.8,1.8,5.8),1.5,1.5,FIRE,0); s.cap(ld(8.8,-4,0),ld(8,-4,4.4),.9,.9,FIRE,0)
    for z in (-6,-1,4,7): s.cap(ld(2-abs(z)*.5,7,z),ld(3-abs(z)*.6,19,z*1.5),2.0,.4,GOLD,0)
    for z in (-1,1): s.chain([ld(-3,6,z*7),ld(-9,12,z*13),ld(-7,21,z*15)],[2.8,2.2,.5],GOLD,1)
    g,d=sword(p); arms(s,J,G,g+d*3,g-d*8,CLOTH,CLOTH,DARK,1.4); n_=np.array([-d[1],d[0],0])
    s.cap(g-d*15,g+d*6,2,2,DARK,0); s.ell(g-d*17,(3.4,3.4,3.4),GOLD,0); s.cap(g+d*7-n_*10,g+d*7+n_*10,2.4,2.4,GOLD,0)
    for i in range(12): t=(i+.5)/12; c=g+d*(9+58*t)+n_*math.sin(t*17+sw)*1.5; s.ell(c,(4.4,(6.4-3.4*t)+.8*math.sin(i*2.1),1.8),FIRE,1.2,[d,n_,np.array([0,0,1.])])
    s.box(g+d*32,(24,1.6,2.3),[d,n_,np.array([0,0,1.])],EYE2,.3); return s
def lord_anims():
    b=P(pel=(0,57),lean=8,yaw=36,footL=(-19,5,0),footR=(17,5,0),grip=(16,66,17),sa=64,sz=0); A={}
    A['walk']=walk(b,8,15,6,1.9,2.)
    w=P(b,pel=(-5,57),lean=-9,yaw=46,grip=(-4,102,13),sa=116); e=P(b,pel=(10,49),lean=34,yaw=16,grip=(34,44,12),sa=-22,footR=(27,5,0),footL=(-21,5,-20)); A['slam']=seq([(0,b),(1.8,w),(2.9,w),(3.7,mix(w,e,.55)),(4.3,e),(5.4,e),(7.2,b)],8)
    w=P(b,pel=(-6,54),lean=-2,yaw=62,grip=(-12,76,19),sa=168); e=P(b,pel=(8,52),lean=18,yaw=6,grip=(30,78,10),sa=2,footR=(26,5,0),footL=(-20,5,-18)); A['swing']=seq([(0,b),(1.6,w),(2.4,w),(3.4,mix(w,P(e,sa=20),.62)),(4,e),(5,e),(7,b)],7)
    h=P(b,pel=(-5,54),lean=-14,yaw=46,head=-10,grip=(10,62,17),sa=60); A['hit']=[h]; A['fall']=fallen(b,h,3,13); return A
F.HR2={**F.HR,SCARF:[5,12,14],COAT:[5,6,13,14,15],CLOTH:[1,2,2,3],BOOT:[1,2,2,3]}
F.PF.update({'watch':['','112','557','eef','c96','214','437','86a'],'harp':['','112','557','eef','c85','124','357','69a'],'guard':['','112','668','fee','f93','411','922','d53'],'lord':['','112','557','fed','f92','312','624','e41']})
F.PR.update({'watch':{CLOTH:[1,5,6,7],DARK:[1,1,5,6],BOOT:[1,2],WOOD:[1,2,4],SKIN:[2,4,4,3],STEEL:[2,2,3],EYE:[1],EYE2:[3,3,3]},
 'harp':{CLOTH:[1,5,6,7],DARK:[1,1,5],BOOT:[1,2],WOOD:[1,2,4],SKIN:[2,4,4,3],STEEL:[2,3,3],EYE:[1],FUR:[2,3,3]},
 'guard':{CLOTH:[1,5,6,7],DARK:[1,1,2],WOOD:[2,4,4],STEEL:[1,2,2,2,3],EYE:[1]},
 'lord':{CLOTH:[1,1,5,6,2],DARK:[1,1,5,5],GOLD:[2,4,4,3],FIRE:[7,7,4,4],EYE2:[4,3,3],EYE:[1]}})
F.BOX.update({'jorun2':(-88,104,-1,160),'watch':(-68,96,-1,140),'harp':(-76,120,-1,140),'guard':(-60,92,-1,132),'lord':(-84,116,-1,156)})
F.MODEL.update({'jorun2':(jorun2,hero),'watch':(watch,watch_anims),'harp':(harp,harp_anims),'guard':(guard,guard_anims),'lord':(lord,lord_anims)})
if __name__=='__main__':
    whos=sys.argv[1:] or ['jorun2','watch','harp','guard','lord']; rs=allframes(whos)
    for w in whos: sheet(rs,w,f'build/sheet_{w}.png',1); pickle.dump([r for r in rs if r[0]==w],open(f'build/fig_{w}.pkl','wb')); print(w,sum(r[0]==w for r in rs))
