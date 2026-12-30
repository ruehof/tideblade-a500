"""Kleiner 3D-Renderer (Signed Distance Fields) fuer die vorberechneten Figuren. x = rechts, y = oben, z = zum Betrachter."""
import numpy as np
F=np.float32
def V(*a): return np.array(a,dtype=F)
def nrm(v): return v/(np.linalg.norm(v)+1e-9)
class Scene:
    def __init__(s): s.p=[]; s.arcs=[]
    def cap(s,a,b,ra,rb,m,k=2.): s.p.append(('c',V(*a),V(*b),ra,rb,m,k))
    def ell(s,c,r,m,k=2.,ax=None):      # ax: 3x3 Achsen (Zeilen)
        s.p.append(('e',V(*c),V(*r),np.eye(3,dtype=F) if ax is None else np.array(ax,dtype=F),m,k))
    def box(s,c,h,ax,m,rd=.3,k=0.): s.p.append(('b',V(*c),V(*h),np.array(ax,dtype=F),rd,m,k))
    def chain(s,pts,rs,m,k=2.):
        for i in range(len(pts)-1): s.cap(pts[i],pts[i+1],rs[i],rs[i+1],m,k)
def dist(P,prims):
    D={}
    for p in prims:
        if p[0]=='c':
            _,a,b,ra,rb,m,k=p; ba=b-a; pa=P-a; h=np.clip(pa@ba/max(float(ba@ba),1e-6),0,1); q=pa-h[:,None]*ba
            d=np.sqrt(np.einsum('ij,ij->i',q,q))-(ra+(rb-ra)*h)
        elif p[0]=='e':
            _,c,r,ax,m,k=p; q=(P-c)@ax.T; k0=np.linalg.norm(q/r,axis=1); k1=np.linalg.norm(q/(r*r),axis=1); d=k0*(k0-1)/np.maximum(k1,1e-6)
        else:
            _,c,h,ax,rd,m,k=p; q=np.abs((P-c)@ax.T)-h; d=np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-rd
        if m in D and k>0:
            e=D[m]; h=np.clip(.5+.5*(e-d)/k,0,1); D[m]=e+(d-e)*h-k*h*(1-h)
        elif m in D: D[m]=np.minimum(D[m],d)
        else: D[m]=d
    ms=list(D); A=np.stack([D[m] for m in ms]); i=A.argmin(0); return A[i,np.arange(len(P))],np.array(ms)[i]
def near2d(X,Y,prims,marg=5.):
    # Strahlen verwerfen, die in der Projektion an allen Koerpern vorbeigehen (marg > weiche Uebergaenge)
    o=np.zeros(len(X),bool)
    for p in prims:
        if p[0]=='c': a,b,r=p[1],p[2],max(p[3],p[4])
        else: a=b=p[1]; r=float(np.linalg.norm(p[2])) if p[0]=='b' else float(p[2].max())
        bx,by=b[0]-a[0],b[1]-a[1]; h=np.clip(((X-a[0])*bx+(Y-a[1])*by)/max(bx*bx+by*by,1e-6),0,1); o|=(X-a[0]-h*bx)**2+(Y-a[1]-h*by)**2<(r+marg)**2
    return o
def render(sc,x0,x1,y0,y1,ss=3,zr=70,light=(-.45,.75,.62),rim=(.9,.25,-.35)):
    """liefert je Zielpixel: Material (-1 leer), Helligkeit 0..1, Tiefe"""
    W,H=x1-x0,y1-y0; xs=x0+(np.arange(W*ss)+.5)/ss; ys=y1-(np.arange(H*ss)+.5)/ss
    X,Y=np.meshgrid(xs,ys); n=X.size; P=np.stack([X.ravel(),Y.ravel(),np.full(n,zr)],1).astype(F)
    act=np.where(near2d(X.ravel(),Y.ravel(),sc.p))[0]; hit=np.zeros(n,bool); mat=np.full(n,-1)
    for _ in range(60):
        d,m=dist(P[act],sc.p); h=d<.06; hit[act[h]]=True; mat[act[h]]=m[h]
        go=~h; P[act[go],2]-=np.maximum(d[go]*.92,.05); act=act[go]; act=act[P[act,2]>-zr]
        if not len(act): break
    I=np.where(hit)[0]; Q=P[I]; e=.35; N=np.zeros_like(Q)
    for s in ((1,-1,-1),(-1,-1,1),(-1,1,-1),(1,1,1)): s=V(*s); N+=s*dist(Q+s*e,sc.p)[0][:,None]
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; L=nrm(V(*light)); R=nrm(V(*rim))
    ao=np.clip(dist(Q+N*3.5,sc.p)[0]/3.5,0,1)
    hv=nrm(L+V(0,0,1)); sp=np.maximum(N@hv,0)**24
    sh=(.16+.70*np.clip(N@L*.62+.38,0,1)**1.25)*(.55+.45*ao)+.30*np.maximum(N@R,0)**2
    S=np.zeros(n,F); S[I]=sh; SP=np.zeros(n,F); SP[I]=sp; Z=np.full(n,-999.,F); Z[I]=Q[:,2]
    rs=lambda a:a.reshape(H,ss,W,ss).transpose(0,2,1,3).reshape(H,W,ss*ss)
    M=rs(mat); S=rs(S); SP=rs(SP); Z=rs(Z); cov=(M>=0).mean(2); out=np.full((H,W),-1); best=np.zeros((H,W))
    for m in np.unique(M[M>=0]):
        c=(M==m).sum(2); b=c>best; out[b]=m; best=np.where(b,c,best)
    sel=M==out[:,:,None]; cnt=np.maximum(sel.sum(2),1); shade=(S*sel).sum(2)/cnt; spec=(SP*sel).sum(2)/cnt; z=np.where(sel,Z,0).sum(2)/cnt
    out[cov<.42]=-1; z[out<0]=-999
    return out,shade,spec,z
