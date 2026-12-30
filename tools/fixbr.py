# macht zu weite Kurzspruenge (.s) lang, bis alles passt
import subprocess,re,sys
for _ in range(12):
    r=subprocess.run([sys.executable,'build.py']+sys.argv[1:],capture_output=True,text=True,errors='replace'); o=r.stdout+r.stderr
    hits=re.findall(r'error 2029 in line (\d+) of "([^"]+)"',o)
    if not hits: print(o[-3500:]); break
    for ln,f in hits:
        L=open(f,encoding='utf8').read().split('\n'); L[int(ln)-1]=re.sub(r'\b(b\w\w)\.s\b',r'\1',L[int(ln)-1]); open(f,'w',encoding='utf8').write('\n'.join(L))
    print('korrigiert',len(hits))
