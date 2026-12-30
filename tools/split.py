import sys,pickle,numpy as np; sys.path.insert(0,'gfx'); import figures as F
for who in ('raider','crab','anchor'):
    A=B=0
    for r in pickle.load(open(f'build/fig_{who}.pkl','rb')):
        o=r[3][:,::-1]; y=np.where(o.any(1))[0]; o=o[y[0]:y[-1]+1]; w=lambda a:(np.ptp(np.where(a.any(0))[0])+16)//16+1
        f=len(o)*w(o); g=min(c*w(o[:c])+(len(o)-c)*w(o[c:]) for c in range(8,len(o)-8)); A+=f; B+=min(f,g)
    print(who,'Worte ganz',A,'geteilt',B,'%.0f%%'%(100*B/A))
