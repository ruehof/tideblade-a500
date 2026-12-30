# Hoerprobe: spielt Lied und Samples wie Paula (Haltestufen, Schleifen, Ausklang) in eine WAV. hoerprobe.py sound-Datei Ziel [alt]
import sys,importlib.util,numpy as np,wave
sp=importlib.util.spec_from_file_location('s',sys.argv[1]); S=importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
old=len(sys.argv)>3; FS=44100; TK=FS//50; rows,lp=S.song(); rows=rows[:48+192+96]; N=len(rows)*5*TK; mix=np.zeros((N,2)); lead=np.zeros(N)
for ch in range(4):
    ev=[(i,r[ch]) for i,r in enumerate(rows) if r[ch]]+[(len(rows),None)]; out=np.zeros(N); last=None
    for (i,e),(j,_) in zip(ev,ev[1:]):
        a,b=i*5*TK,j*5*TK; n=b-a
        if e[1]<0:
            if old or last is None: continue
            v=float(last[2]); V=[]
            for _ in range(n//TK): v=max(0,v-(int(v)>>4)-1); V.append(v)
            t0=last[3]; vol=np.repeat(V,TK); e2=last
        else: t0=0; vol=np.full(n,e[2],float); e2=(*e,n); last=e2
        d,l=S.S[e2[0]]; per=S.period(e2[1],e2[0]) if e2[0] in('bass','reed','pluck') else 212
        p=((np.arange(n)+t0)*(S.PAL/per/FS)).astype(int)
        if l: p=np.where(p<len(d),p,len(d)-l+(p-len(d))%l); x=d[p].astype(float)
        else: x=np.where(p<len(d),d[np.minimum(p,len(d)-1)],0).astype(float)
        out[a:b]=x*vol/64
    if ch==2: lead=out
    mix[:,0 if ch in(0,3) else 1]+=out*.75; mix[:,1 if ch in(0,3) else 0]+=out*.25
w=wave.open(sys.argv[2],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(FS); w.writeframes((mix/max(1,np.abs(mix).max())*30000).astype('<i2').tobytes()); w.close()
f=np.abs(np.fft.rfft(lead))**2; q=np.fft.rfftfreq(N,1/FS); print(sys.argv[2],'Melodie: Schwerpunkt %.0f Hz, Anteil ueber 3 kHz %.1f %%, RMS %.1f'%((f*q).sum()/f.sum(),100*f[q>3000].sum()/f.sum(),lead.std()))
