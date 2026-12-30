"""Baut GEZEITENKLINGE: Grafik (nur bei Bedarf) -> Assembler -> bootfaehige ADF."""
import subprocess, sys, os, struct
R=os.path.dirname(os.path.abspath(__file__)); os.chdir(R); os.makedirs('build',exist_ok=True)
PY=sys.executable; V=os.path.join(R,*'tools/vasm/vasmm68k_mot.exe'.split('/'))
def run(*a):
    r=subprocess.run(a,capture_output=True,text=True,errors='replace')
    if r.returncode: print(r.stdout[-3000:],r.stderr[-5000:]); sys.exit('Fehler: '+' '.join(a[:3]))
    return r.stdout
def newer(t,*s): return not os.path.exists(t) or any(os.path.getmtime(x)>os.path.getmtime(t) for x in s)
os.environ.setdefault('PYTHONIOENCODING','utf-8')
FIG=['jorun','raider','crab','anchor']; FIG2=['jorun2','watch','harp','guard','lord']
if any(newer(f'build/fig_{f}.pkl','gfx/figures.py','gfx/sdf.py') for f in FIG): print('Figuren rendern ...'); run(PY,'gfx/figures.py')
if any(newer(f'build/fig_{f}.pkl','gfx/figures.py','gfx/figures2.py','gfx/sdf.py') for f in FIG2): print('Figuren fuer Level 2 und 3 rendern ...'); run(PY,'gfx/figures2.py')
if newer('build/stage.npz','gfx/stage.py'): print('Buehne malen ...'); run(PY,'gfx/stage.py')
if newer('build/stage3.npz','gfx/stage.py','gfx/stage2.py'): print('Ort und Burg malen ...'); run(PY,'gfx/stage2.py')
if newer('build/segs.bin','gfx/assets.py','gfx/sound.py','gfx/pack.py','gfx/font.py','gfx/figures.py','gfx/figures2.py','build/stage.npz','build/stage2.npz','build/stage3.npz',*[f'build/fig_{f}.pkl' for f in FIG+FIG2]): print(run(PY,'gfx/assets.py'))
TR=5632; trk=lambda n:-(-n//TR)
segs=open('build/segs.bin','rb').read()
def asm(org,ct,out):
    print(run(V,'-Fbin','-m68000','-quiet','-maxerrors=0','-nowarn=62',f'-DORGADR={org}',f'-DCODETRACKS={ct}',*(['-DPROF=1'] if 'prof' in sys.argv else []),'-L','build/main.lst','-o',out,'src/main.s'),end=''); return bytearray(open(out,'rb').read())
ct=12
for _ in range(4):
    a=asm(0xc10000,ct,'build/a.bin'); b=asm(0xc20000,ct,'build/b.bin'); assert len(a)==len(b)
    rel=[]; i=0
    while i<len(a)-3:                         # Unterschiede beider Laeufe = Relokationstabelle
        if a[i:i+4]!=b[i:i+4] and struct.unpack_from('>I',b,i)[0]-struct.unpack_from('>I',a,i)[0]==0x10000: rel.append(i); i+=4
        else: assert a[i]==b[i],hex(i); i+=1 if a[i:i+2]!=b[i:i+2] else 1
    t=b''; p=0
    for r in rel:
        d=r-p; p=r
        while d>=0xffff: t+=b'\xff\xff'; d-=0xfffe
        t+=struct.pack('>H',d)
    t+=b'\0\0'
    if len(a)&1: a+=b'\0'
    struct.pack_into('>I',a,4,len(a)); code=bytes(a)+t; n=trk(len(code))
    if n==ct: break
    ct=n
print(f'Programm {len(a)} Bytes, {len(rel)} Relokationen, Spuren: Code {ct} Daten {trk(len(segs))}')
run(V,'-Fbin','-m68000','-quiet','-maxerrors=0',f'-DMAINLEN={len(code)}','-o','build/boot.bin','src/boot.s')
boot=bytearray(open('build/boot.bin','rb').read()); assert len(boot)<=1024,len(boot); print('Bootblock',len(boot)); boot+=bytes(1024-len(boot))
s=0
for i in range(0,1024,4):
    if i!=4: s+=struct.unpack_from('>I',boot,i)[0]; s=(s&0xffffffff)+(s>>32)
struct.pack_into('>I',boot,4,~s&0xffffffff)
pad=lambda d:d+bytes(-len(d)%TR)
img=pad(bytes(boot))+pad(code)+pad(segs); assert len(img)<=901120,len(img)
open('GEZEITENKLINGE.adf','wb').write(img+bytes(901120-len(img))); print('GEZEITENKLINGE.adf fertig,',len(img)//1024,'KB belegt')
# Symboltabelle (Adressen fuer Slow-RAM bei $c00000) fuer die Tests
run(V,'-Ftest','-m68000','-quiet','-nowarn=62','-DORGADR=12648448',f'-DCODETRACKS={ct}',*(['-DPROF=1'] if 'prof' in sys.argv else []),'-o','build/test.txt','src/main.s')
import re
open('build/main.sym','w').write('\n'.join(f'{m[1]} {int(m[2],16)-0x10000 if int(m[2],16)>=0xc10000 else int(m[2],16):x}' for m in re.finditer(r'^(\w+) (?:EXPR|LAB)[^=\n]*=0x([0-9a-f]+)',open('build/test.txt',errors='replace').read(),re.M))+'\n')
