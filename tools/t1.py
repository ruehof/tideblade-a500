import sys,time,struct; sys.path.insert(0,'tools'); import uae
S=uae.boot(45); time.sleep(1.5); print(uae.shot('title'))
rd=lambda n,k=2:int.from_bytes(uae.mem(S[n],k),'big')
print('Mode',rd('Mode'),'Cam',rd('CamX'),'Last',rd('PerfLast'),'Max',rd('PerfMax'),'Drops',rd('PerfDrops'))
uae.tap('KEY_F'); time.sleep(1.2); uae.shot('g1'); uae.evt('KEY_D',1); time.sleep(3.5); uae.evt('KEY_D',0); uae.shot('g2'); time.sleep(1.5); uae.shot('g3'); uae.tap('KEY_F'); uae.shot('g4')
print('Mode',rd('Mode'),'Cam',rd('CamX'),'hx',rd('hx'),'Last',rd('PerfLast'),'Max',rd('PerfMax'),'Drops',rd('PerfDrops')); print(uae.regs()[:300])
