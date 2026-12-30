"""Fernsteuerung von WinUAE ueber die IPC-Pipe (nur fuer Tests)."""
import subprocess, time, os, sys, glob, struct
R=os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(R,'winuae','shots'),exist_ok=True); EXE=os.path.join(R,'winuae','winuae64.exe'); PIPE=r'\\.\pipe\WinUAE'; proc=None
def start(cfg='a500.uae',*extra):
    global proc
    ini=os.path.join(R,'winuae','winuae.ini')
    if not os.path.exists(ini): open(ini,'w').write('[WinUAE]\n')
    proc=subprocess.Popen([EXE,'-f',os.path.join(R,cfg),'-s','use_gui=no','-s','win32.start_not_captured=true',*extra],cwd=os.path.dirname(EXE)); time.sleep(3); return proc
def ipc(msg):
    for _ in range(40):
        try:
            with open(PIPE,'r+b',buffering=0) as f:
                f.write(msg.encode('latin1')+b'\0'); return f.read(16384).split(b'\0')[0].decode('latin1',errors='replace')
        except OSError: time.sleep(.1)
    raise SystemExit('Pipe nicht erreichbar')
def evt(name,state): return ipc(f'EVT {name} {state}')
def tap(name,t=.12): evt(name,1); time.sleep(t); evt(name,0); time.sleep(.08)
def mem(addr,n):
    p=os.path.join(R,'winuae','dump.bin')
    if os.path.exists(p): os.remove(p)
    ipc(f'DBG S {p} {addr:x} {n:x}')
    for _ in range(20):
        if os.path.exists(p) and os.path.getsize(p)>=n: return open(p,'rb').read()
        time.sleep(.05)
    return b''
def stop():
    global proc
    if proc: proc.terminate(); proc.wait(5)
def warp(on): return ipc('CFG warp='+('true' if on else 'false'))
def shot(name):
    d=os.path.dirname(EXE); old=set(glob.glob(d+'/*.png'))
    evt('SPC_SCREENSHOT',1)
    for _ in range(40):
        new=set(glob.glob(d+'/*.png'))-old
        if new:
            time.sleep(.15); p=os.path.join(R,'winuae','shots',name+'.png'); os.replace(new.pop(),p); return p
        time.sleep(.05)
def regs(): return ipc('DBG r')
import re
def syms():
    s={}
    for l in open(os.path.join(R,'..','build','main.sym')): a,b=l.split(); s[a]=int(b,16)
    return s
def boot(maxt=40):
    """startet, wartet bis das Hauptprogramm laeuft (CurCop gesetzt + VBI zaehlt)"""
    start('a500.uae','-s','floppy_speed=800','-s','floppy0='+os.path.join(R,'..','GEZEITENKLINGE.adf')); warp(True); S=syms(); t=time.time()
    while time.time()-t<maxt:
        time.sleep(.5); m=mem(S['MusicOn'],2)
        if m==b'\0\1': warp(False); print('gebootet nach %.1fs'%(time.time()-t)); return S
    warp(False); print('NICHT gebootet'); print(regs()); return S
import atexit; atexit.register(stop)     # nie eine Instanz zuruecklassen
