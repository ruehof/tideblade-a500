"""LZ-Packer fuer die Diskette (Gegenstueck: Unpack in src/level.i).
Strom: Literallauf (Laenge gamma), dann Bit 0 = Kopie vom letzten Abstand (Laenge gamma) oder 1 = neuer Abstand:
gamma(high+1), Byte low, gamma(Laenge-1).  Nach einer Kopie: Bit 0 = Literallauf, 1 = neuer Abstand.  Bits und Bytes liegen verschraenkt."""
import hashlib, os
def gl(n): return 2*n.bit_length()-1
def mlen(d,a,b,n):
    k=0
    while k<n:
        s=min(64,n-k)
        if d[a+k:a+k+s]==d[b+k:b+k+s]: k+=s; continue
        while d[a+k]==d[b+k]: k+=1
        return k
    return n
def pack(d,cand=40):
    n=len(d); INF=1<<60; cost=[INF]*(n+1); prev=[None]*(n+1); off=[0]*(n+1); run=[0]*(n+1); cost[0]=0; head={}; skip=0; G=[0]+[gl(i) for i in range(1,65537)]
    # Vorwaertssuche: je Position der billigste Weg; run = Laenge des laufenden Literallaufs (0 = nach Kopie)
    for i in range(n):
        c=cost[i]; key=d[i:i+3]; ch=head.get(key)
        if c<INF:
            r=run[i]; q=c+8+((G[r+1]-G[r]) if r else 1+(1 if i else -1))
            if r<60000 and q<cost[i+1]: cost[i+1]=q; prev[i+1]=(i,0,1); off[i+1]=off[i]; run[i+1]=r+1
            o=off[i]; mx=min(n-i,60000)
            if i>=skip:
                if r and o and d[i]==d[i-o]:
                    l=mlen(d,i-o,i,mx)
                    for k in (range(1,l+1) if l<20 else (*range(1,12),l)):
                        q=c+1+G[k]
                        if q<cost[i+k]: cost[i+k]=q; prev[i+k]=(i,o,k); off[i+k]=o; run[i+k]=0
                    if l>400: skip=i+l-2
                if ch:
                    best=1
                    for j in ch[:-cand-1:-1]:
                        o=i-j
                        if o>65000: break
                        if best>1 and i+best<n and d[j+best]!=d[i+best]: continue
                        l=mlen(d,j,i,mx)
                        if l>best:
                            b=c+9+G[(o-1>>8)+1]
                            for k in (range(best+1,l+1) if l-best<24 else (*range(best+1,best+13),l)):
                                q=b+G[k-1]
                                if q<cost[i+k]: cost[i+k]=q; prev[i+k]=(i,o,k); off[i+k]=o; run[i+k]=0
                            best=l
                            if l>400: skip=i+l-2; break
        if len(key)==3:
            if ch is None: head[key]=[i]
            else: ch.append(i)
    ops=[]; i=n
    while i: p=prev[i]; ops.append((p[0],p[1],p[2])); i=p[0]
    ops.reverse(); M=[]
    for p,o,k in ops:
        if o==0 and M and M[-1][1]==0: M[-1][2]+=k
        else: M.append([p,o,k])
    out=bytearray(); bp=-1; bc=8
    def bit(b):
        nonlocal bp,bc
        if bc==8: out.append(0); bp=len(out)-1; bc=0
        out[bp]|=b<<(7-bc); bc+=1
    def gam(v):
        for k in range(v.bit_length()-2,-1,-1): bit(0); bit(v>>k&1)
        bit(1)
    last=0; lit=True; first=True
    for p,o,k in M:
        if o==0:
            if not first: bit(0)
            gam(k); out+=d[p:p+k]; lit=True
        else:
            if lit and o==last: bit(0); gam(k)
            else: bit(1); gam((o-1>>8)+1); out.append((o-1)&255); gam(k-1)
            last=o; lit=False
        first=False
    return bytes(out)
def unpack(s,n):
    o=bytearray(); p=0; buf=0; bc=0
    def bit():
        nonlocal p,buf,bc
        if bc==0: buf=s[p]; p+=1; bc=8
        bc-=1; return buf>>bc&1
    def gam():
        v=1
        while not bit(): v=v*2+bit()
        return v
    last=0; st='L'
    while len(o)<n:
        if st=='L': k=gam(); o+=s[p:p+k]; p+=k; st='N' if len(o)>=n or bit() else 'R'; continue
        if st=='R': k=gam()
        else: h=gam()-1; last=(h<<8|s[p])+1; p+=1; k=gam()+1
        for _ in range(k): o.append(o[-last])
        if len(o)<n: st='N' if bit() else 'L'
    return bytes(o)
def packed(d):
    os.makedirs('build/cache',exist_ok=True); fn='build/cache/'+hashlib.md5(bytes(d)+open(__file__,'rb').read()).hexdigest()+'.lz'
    if os.path.exists(fn): return open(fn,'rb').read()
    s=pack(bytes(d)); assert unpack(s,len(d))==bytes(d); open(fn,'wb').write(s); return s
def pfile(f): return len(packed(open(f,'rb').read()))
if __name__=='__main__':
    import sys
    from multiprocessing import Pool
    with Pool(8) as p: p.map(pfile,sys.argv[1:],chunksize=1)
