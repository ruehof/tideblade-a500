# Start ueber start.bat mit Originalgeschwindigkeit der Diskette
import sys,time,subprocess,os; sys.path.insert(0,'tools'); import uae
run=lambda:subprocess.run('tasklist /fi "imagename eq winuae64.exe" /nh',capture_output=True,text=True,errors='replace').stdout.count('winuae64')
assert run()==0,'WinUAE laeuft schon'
try:
    subprocess.Popen(['cmd','/c',os.path.abspath('start.bat')]); t=time.time(); time.sleep(3); S=uae.syms()
    while time.time()-t<100 and uae.mem(S['MusicOn'],2)!=b'\0\1': time.sleep(1)
    print('spielbereit nach %.0f s'%(time.time()-t))
finally: uae.ipc('EVT SPC_QUIT 1')
time.sleep(2); print('noch laufende Emulatoren:',run())
