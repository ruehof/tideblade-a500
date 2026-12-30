; ===========================================================================
;  Spielregeln
; ===========================================================================
		rsreset
e_type		rs.w	1			; 0 leer, 1 Strandraeuber, 2 Scherenmann, 3 Ankermann, 4 Nachtwache, 5 Harpunier, 6 Burgwache, 7 Glutfuerst
e_x		rs.l	1			; 16.16 Welt
e_st		rs.w	1
e_t		rs.w	1
e_idx		rs.w	1
e_phase		rs.w	1
e_hp		rs.w	1
e_hpmax		rs.w	1
e_cool		rs.w	1
e_atk		rs.l	1
e_hit		rs.w	1
e_push		rs.w	1
e_blink		rs.w	1
e_want		rs.w	1			; gewuenschtes Bild
e_next		rs.w	1			; vermutlich naechstes
e_show		rs.w	1			; gezeigter Platz (-1 = keiner)
e_fr		rs.w	2			; Bild je Platz
e_lfr		rs.w	1			; wird gerade geladen
e_lpos		rs.w	1
e_slot		rs.l	1
e_frames	rs.l	1
e_def		rs.l	1
e_SIZE		rs.b	0
ES_WALK		equ	0
ES_ATK		equ	1
ES_HIT		equ	2
ES_FALL		equ	3
ES_GUARD	equ	4
HS_WALK		equ	0
HS_CROUCH	equ	1
HS_JUMP		equ	2
HS_ATK		equ	3
HS_PARRY	equ	4
HS_HIT		equ	5
HS_DEAD		equ	6
HS_WIN		equ	7
GROUND		equ	0
HPMAX		equ	96

; --- Angriffe der Heldin: erstes Bild, Anzahl, Trefferbild von/bis, Reichweite von/bis, Hoehe von/bis, Schaden, Dauern
HA_SLASH:	dc.w	HF_SLASH,HN_SLASH,3,4,0,96,45,100,10
		dc.b	2,2,3,2,2,3,3,2
HA_CHOP:	dc.w	HF_CHOP,HN_CHOP,4,6,0,100,10,120,18
		dc.b	3,3,5,3,2,2,5,4,3,0
HA_SWEEP:	dc.w	HF_SWEEP,HN_SWEEP,3,4,0,96,0,40,12
		dc.b	2,2,3,2,3,4,3,0
HA_AIR:		dc.w	HF_AIR,HN_AIR,1,2,-10,92,0,120,14
		dc.b	4,3,30,0
; --- Angriffe der Gegner: ..., Schaden, 1 = nicht parierbar, Dauern
EA_THRUST:	dc.w	RF_THRUST,RN_THRUST,3,4,0,108,79,95,9,0
		dc.b	5,14,7,4,9,6
EA_HOOK:	dc.w	RF_HOOK,RN_HOOK,4,5,0,104,0,22,9,0
		dc.b	5,12,8,3,4,10,7,0
EA_SNAP:	dc.w	CF_SNAP,CN_SNAP,4,5,0,92,40,72,14,0
		dc.b	5,8,12,4,4,12,8,0
EA_SLAM:	dc.w	AF_SLAM,AN_SLAM,5,6,0,104,0,55,22,1
		dc.b	6,8,16,7,3,4,18,9
EA_SWING:	dc.w	AF_SWING,AN_SWING,4,5,0,112,79,100,16,0
		dc.b	6,10,12,4,3,12,8,0
EA_CLUB:	dc.w	WF_CLUB,WN_CLUB,4,5,0,84,0,72,13,0
		dc.b	5,9,11,4,4,11,8,0
EA_LAMP:	dc.w	WF_LAMP,WN_LAMP,3,4,0,86,79,95,10,0
		dc.b	5,12,6,4,9,7
EA_STAB:	dc.w	PF_THRUST,PN_THRUST,3,4,0,112,79,95,18,0
		dc.b	5,11,10,4,8,10,8,0
EA_LOW:		dc.w	PF_LOW,PN_LOW,3,4,0,108,0,24,18,0
		dc.b	5,11,10,4,8,10,8,0
EA_MACE:	dc.w	GF_MACE,GN_MACE,3,4,0,82,0,72,17,0
		dc.b	5,8,12,4,5,11,8,0
EA_FIRE:	dc.w	LF_SLAM,LN_SLAM,4,6,0,110,0,60,26,1
		dc.b	6,8,15,7,3,4,15,9
EA_FLAME:	dc.w	LF_SWING,LN_SWING,4,5,0,114,79,100,20,0
		dc.b	6,9,11,4,3,11,8,0
; --- Gegnerarten: Bilder, Leben, Tempo 8.8, Abstand, Phase, Laufbilder, Treffer, Fall, Fallbilder, Pause, Punkte, Angriff 1, Angriff 2
EDefs:		dc.l	F_raider
		dc.w	30,300,92,42,RN_WALK,RF_HIT,RF_FALL,RN_FALL,34,150
		dc.l	EA_THRUST,EA_HOOK
		dc.l	F_crab
		dc.w	54,230,80,40,CN_WALK,CF_HIT,CF_FALL,CN_FALL,44,250
		dc.l	EA_SNAP,EA_SNAP
		dc.l	F_anchor
		dc.w	150,210,96,34,AN_WALK,AF_HIT,AF_FALL,AN_FALL,46,2000
		dc.l	EA_SLAM,EA_SWING
		dc.l	F_watch
		dc.w	42,300,74,42,WN_WALK,WF_HIT,WF_FALL,WN_FALL,32,200
		dc.l	EA_CLUB,EA_LAMP
		dc.l	F_harp
		dc.w	170,240,88,36,PN_WALK,PF_HIT,PF_FALL,PN_FALL,38,3000
		dc.l	EA_STAB,EA_LOW
		dc.l	F_guard
		dc.w	62,260,72,38,GN_WALK,GF_HIT,GF_FALL,GN_FALL,34,300
		dc.l	EA_MACE,EA_MACE
		dc.l	F_lord
		dc.w	200,220,90,34,LN_WALK,LF_HIT,LF_FALL,LN_FALL,40,5000
		dc.l	EA_FIRE,EA_FLAME
ED_SIZE		equ	32
; --- Wellen: Kamera, Gegnerart, Anzahl
Waves1:		dc.w	100,1,1, 480,1,2, 860,2,1, 1240,1,3, 1620,2,2, 2000,1,4, 2380,2,2, CAMMAX,3,1, -1
; Pfosten stehen so, dass in keiner Kampfzone einer hinter den Gegnern steht: dann genuegt fuer den ersten Gegner eine Kopie ohne Maske
Posts1:		dc.w	-60,B_POST0,330,B_POST1,710,B_POST0,1090,B_POST0,1470,B_POST1,1850,B_POST0,2230,B_POST1,2608,B_POST0,3000,B_POST1,$8000
Posts2:		dc.w	-60,B_POST0,330,B_POST0,710,B_POST0,1090,B_POST0,1470,B_POST0,1850,B_POST0,2230,B_POST0,2608,B_POST0,3000,B_POST0,$8000
Posts3:		dc.w	-60,B_BRAZ0,330,B_BRAZ0,710,B_BRAZ0,1090,B_BRAZ0,1470,B_BRAZ0,1850,B_BRAZ0,2230,B_BRAZ0,2608,B_BRAZ0,3000,B_BRAZ0,$8000
Lamps1:		dc.w	1070,1830,2590,-1
Lamps2:		dc.w	1070,1830,2590,-1
Lamps3:		dc.w	690,1450,2210,2590,-1
Waves2:		dc.w	100,4,1, 480,1,2, 860,4,2, 1240,4,3, 1620,1,3, 2000,4,3, 2380,4,3, CAMMAX,5,1, -1
Waves3:		dc.w	100,6,1, 480,1,3, 860,6,2, 1240,6,3, 1620,1,4, 2000,6,3, 2380,6,4, CAMMAX,7,1, -1

; ---------------------------------------------------------------------------
InitTitle:	lea	GameVars,a0
		move.w	#(GameEnd-GameVars)/2-1,d0
.c		clr.w	(a0)+
		dbf	d0,.c
		bsr	ClearHud
		moveq	#7,d0
		bsr	SetPfPal
		move.w	#100<<0,hx
		move.w	#HF_IDLE,hfr
TitleText:	move.w	SelLevel,d0
		mulu	#37,d0
		lea	TxtTitle,a0
		add.w	d0,a0
		moveq	#2,d0
		moveq	#4,d1
		bra	HudText
TxtTitle:	dc.b	' PRESS FIRE < LEVEL 1 THE CAUSEWAY >',0,' PRESS FIRE < LEVEL 2 SALT HARBOUR >',0,' PRESS FIRE   < LEVEL 3 EMBER KEEP >',0
		even
StartLevel:	bsr.s	StartGame		; nach dem Laden: Punkte und Leben mitnehmen
		tst.w	Carry
		beq.s	.x
		clr.w	Carry
		move.w	NextScore,Score
		move.w	NextLives,Lives
.x		rts
StartGame:	bsr	InitTitle
		bsr	ClearHud
		move.w	#1,Mode
		move.l	LWaves,WaveP
		move.w	#3,Lives
		move.w	#HPMAX,hhp
		move.w	#-60,hx
		move.w	#B_MLEVEL,Msg
		move.w	#150,MsgT
		moveq	#0,d0
		bra	SetPfPal

Logic:		tst.w	Mode
		bne	Game
		addq.w	#1,ModeT		; --- Titel: Kamerafahrt ueber den ganzen Damm
		move.w	ModeT,d0
		lsr.w	#1,d0
		cmp.w	#CAMMAX,d0
		ble.s	.c
		clr.w	ModeT
		moveq	#0,d0
.c		move.w	d0,CamX
		add.w	#-60,d0
		move.w	d0,hx
		bsr	HeroWalkAnim2
		move.w	ModeT,d0
		cmp.w	#1500,d0		; nach 30 s: Vorfuehrung
		bne.s	.nd
		bsr	StartGame
		move.w	#1,AutoPlay
		rts
.nd		move.w	Joy,d0			; frisch gedrueckt?
		move.w	JoyOld,d1
		not.w	d1
		and.w	d1,d0
		move.w	SelLevel,d1
		btst	#B_RIGHT,d0
		beq.s	.nr
		addq.w	#1,d1
		cmp.w	#3,d1
		blt.s	.sel
		moveq	#0,d1
		bra.s	.sel
.nr		btst	#B_LEFT,d0
		beq.s	.nl
		subq.w	#1,d1
		bpl.s	.sel
		moveq	#2,d1
.sel		move.w	d1,SelLevel
		bra	TitleText
.nl		btst	#B_A,d0
		beq.s	.x
		clr.w	Carry
		cmp.w	CurLevel,d1
		bne.s	.ld
		bra	StartGame
.ld		addq.w	#1,d1
		move.w	d1,LoadReq
.x		rts

Game:		tst.w	AutoPlay
		beq.s	.man
		btst	#B_A,Joy+1		; Feuer beendet die Vorfuehrung
		beq.s	.auto
		btst	#B_A,JoyOld+1
		beq	InitTitle
.auto		move.w	Joy,-(sp)
		bsr	AutoInput
		bsr.s	.man
		move.w	(sp)+,Joy
		rts
.man		tst.b	Keys+$45		; ESC
		bne	InitTitle
		tst.w	HitStop			; Trefferpause: zwei Bilder Stillstand geben Wucht
		beq.s	.run
		subq.w	#1,HitStop
		rts
.run		bsr	Hero
		lea	Enemy1,a4
		lea	Enemy2,a5
		bsr	Enemy
		lea	Enemy2,a4
		lea	Enemy1,a5
		bsr	Enemy
		bsr	Waving
		bsr	Pickup
		; Kamera folgt weich
		move.w	hx,d0
		add.w	#58,d0
		move.w	CamX,d1
		sub.w	d1,d0
		beq.s	.cd
		bmi.s	.cb
		tst.w	CamLock
		bne.s	.cd
		cmp.w	#3,d0
		ble.s	.ca
		moveq	#3,d0
		bra.s	.ca
.cb		tst.w	CamLock
		bne.s	.cd
		add.w	#40,d0			; zurueck erst, wenn sie links am Rand ist
		bpl.s	.cd
		cmp.w	#-3,d0
		bge.s	.ca
		moveq	#-3,d0
.ca		add.w	d0,d1
		bpl.s	.c1
		moveq	#0,d1
.c1		cmp.w	#CAMMAX,d1
		ble.s	.c2
		move.w	#CAMMAX,d1
.c2		move.w	d1,CamX
.cd		tst.w	ModeT			; Ende-Zaehler
		beq.s	.x
		subq.w	#1,ModeT
		bne.s	.x
		cmp.w	#HS_WIN,hst		; gewonnen: weiter ins naechste Level
		bne	InitTitle
		tst.w	AutoPlay
		bne	InitTitle
		cmp.w	#2,CurLevel
		bge	InitTitle
		move.w	#1,Carry
		move.w	Score,NextScore
		move.w	Lives,NextLives
		move.w	CurLevel,d0
		addq.w	#2,d0
		move.w	d0,LoadReq
.x		rts

; ---------------------------------------------------------------------------
Waving:		move.l	WaveP,a0
		move.w	(a0),d0
		bmi	.x
		tst.w	CamLock
		bne.s	.fight
		cmp.w	CamX,d0
		bgt	.x
		move.w	#1,CamLock
		move.w	4(a0),WaveN
		clr.w	WaveT
		move.w	2(a0),d0
		subq.w	#1,d0
		bsr	SetPfPal
		rts
.fight		tst.w	WaveT
		beq.s	.go
		subq.w	#1,WaveT
		bra.s	.chk
.go		tst.w	WaveN
		beq.s	.chk
		lea	Enemy1,a4
		tst.w	e_type(a4)
		beq.s	.spawn
		lea	Enemy2,a4
		tst.w	e_type(a4)
		bne.s	.chk
.spawn		subq.w	#1,WaveN
		move.w	#150,WaveT		; der naechste kommt drei Sekunden spaeter
		move.w	2(a0),d0
		bra.s	Spawn
.chk		tst.w	WaveN
		bne.s	.x
		tst.w	Enemy1+e_type
		bne.s	.x
		tst.w	Enemy2+e_type
		bne.s	.x
		clr.w	CamLock
		addq.l	#6,WaveP
		move.l	WaveP,a0
		tst.w	(a0)
		bpl.s	.x
		tst.w	hhp			; letzter Gegner besiegt
		beq.s	.x
		move.w	#HS_WIN,hst
		clr.w	ht
		move.w	#B_MWIN,Msg
		move.w	#300,MsgT
		move.w	#400,ModeT
.x		rts
Spawn:		move.l	a4,a1			; a4 = Platz, d0 = Art
		moveq	#e_SIZE/2-1,d1
.c		clr.w	(a1)+
		dbf	d1,.c
		move.w	d0,e_type(a4)
		subq.w	#1,d0
		mulu	#ED_SIZE,d0
		lea	EDefs,a1
		add.w	d0,a1
		move.l	a1,e_def(a4)
		move.l	(a1)+,e_frames(a4)
		move.w	(a1),e_hp(a4)
		move.w	(a1),e_hpmax(a4)
		move.w	CamX,d0
		add.w	#222,d0
		move.w	d0,e_x(a4)
		move.w	#60,e_cool(a4)
		moveq	#-1,d0
		move.w	d0,e_show(a4)
		move.l	d0,e_fr(a4)
		move.w	d0,e_lfr(a4)
		move.l	#SLOTS,d0
		cmp.l	#Enemy1,a4
		beq.s	.s
		add.l	#SLOTSIZE*2,d0
.s		move.l	d0,e_slot(a4)
		move.l	a4,LastEn
		move.w	#-1,HudEhp
		rts

Pickup:		move.l	LLamps,a0
		moveq	#0,d1
.l		move.w	(a0)+,d0
		bmi.s	.x
		sub.w	hx,d0
		add.w	#14,d0
		cmp.w	#28,d0
		bhi.s	.n
		move.w	LampBits,d2
		bset	d1,d2
		bne.s	.n
		move.w	d2,LampBits
		add.w	#40,hhp
		cmp.w	#HPMAX,hhp
		ble.s	.s
		move.w	#HPMAX,hhp
.s		moveq	#SX_HEAL,d0
		bra	Sfx
.n		addq.w	#1,d1
		bra.s	.l
.x		rts

; d1 = x (Puffer), d2 = y (Bild)
AddSpark:	lea	Sparks,a0
		move.w	SparkN,d0
		addq.w	#8,d0
		and.w	#31,d0
		move.w	d0,SparkN
		add.w	d0,a0
		move.w	#6,(a0)+
		move.w	d1,(a0)+
		move.w	d2,(a0)+
		rts

; ===========================================================================
;  Heldin
; ===========================================================================
Hero:		tst.w	hinv
		beq.s	.ni
		subq.w	#1,hinv
.ni		move.w	hpush,d0		; Rueckstoss
		beq.s	.np
		ext.l	d0
		lsl.l	#8,d0
		sub.l	d0,hx
		sub.w	#40,hpush
		bpl.s	.np
		clr.w	hpush
.np		move.w	hst,d0
		add.w	d0,d0
		move.w	.tab(pc,d0.w),d0
		jsr	.tab(pc,d0.w)
		; Grenzen
		move.w	CamX,d1
		sub.w	#118,d1
		tst.w	CamLock			; in der Kampfzone nicht bis zum Pfosten zurueck
		beq.s	.g0
		add.w	#50,d1
		cmp.w	hx,d1
		ble.s	.g4
		move.w	d1,hx
.g4		sub.w	#50,d1
.g0		cmp.w	hx,d1
		ble.s	.g1
		move.w	d1,hx
.g1		add.w	#118+90,d1
		tst.w	CamLock			; im Kampf hoechstens bis zur Bildmitte, sonst stuende der Gegner draussen
		beq.s	.g3
		sub.w	#100,d1
.g3
		cmp.w	hx,d1
		bge.s	.g2
		move.w	d1,hx
.g2		rts
.tab		dc.w	HWalk-.tab,HCrouch-.tab,HJump-.tab,HAtk-.tab,HParry-.tab,HHit-.tab,HDead-.tab,HWin-.tab

HWalk:		move.w	Joy,d7
		btst	#B_A,d7
		beq.s	.nofire
		btst	#B_LEFT,d7
		bne	.parry
		btst	#B_A,JoyOld+1
		bne.s	.nofire
		lea	HA_SLASH,a0
		btst	#B_RIGHT,d7
		beq.s	.a1
		lea	HA_CHOP,a0
.a1		btst	#B_DOWN,d7
		beq	HStartAtk
		lea	HA_SWEEP,a0
		bra	HStartAtk
.nofire		btst	#B_DOWN,d7
		bne.s	.crouch
		btst	#B_UP,d7
		bne.s	.jump
		btst	#B_RIGHT,d7
		beq.s	.nr
		bsr	HBlocked		; Gegner im Weg?
		bne.s	.idle
		add.l	#$1c000,hx
		bra	HeroWalkAnim
.nr		btst	#B_LEFT,d7
		beq.s	.idle
		sub.l	#$18000,hx
		move.w	hphase,d0
		sub.w	#63,d0
		bpl.s	.p
		add.w	#HN_WALK*256,d0
.p		move.w	d0,hphase
		bra	HeroWalkSet
.idle		addq.w	#1,ht
		move.w	ht,d0
		lsr.w	#3,d0
		cmp.w	#HN_IDLE,d0
		blt.s	.i
		clr.w	ht
		moveq	#0,d0
.i		add.w	#HF_IDLE,d0
		move.w	d0,hfr
		rts
.crouch		move.w	#HS_CROUCH,hst
		move.w	#HF_CROUCH,hfr
		rts
.jump		move.w	#HS_JUMP,hst
		move.l	#$48000,hvy
		move.w	#HF_JUMP,hfr
		clr.l	hatk
		moveq	#SX_SWISH,d0
		bra	Sfx
.parry		move.w	#HS_PARRY,hst
		clr.w	ht
		move.w	#HF_PARRY,hfr
		rts
HStartAtk:	move.l	a0,hatk
		move.w	#HS_ATK,hst
		clr.w	hidx
		clr.w	hhit
		moveq	#0,d0
		move.b	18(a0),d0
		move.w	d0,ht
		move.w	(a0),hfr
		rts
HeroWalkAnim2:	move.w	#21,d1			; Titel: halbes Schritttempo
		bra.s	HWA
HeroWalkAnim:	move.w	#73,d1
HWA:		move.w	hphase,d0
		add.w	d1,d0
		cmp.w	#HN_WALK*256,d0
		blt.s	.p
		sub.w	#HN_WALK*256,d0
.p		move.w	d0,hphase
HeroWalkSet:	lsr.w	#8,d0
		add.w	#HF_WALK,d0
		move.w	d0,hfr
		rts
; Z = frei
HBlocked:	lea	Enemy1,a0
		bsr.s	.t
		bne.s	.x
		lea	Enemy2,a0
.t		tst.w	e_type(a0)
		beq.s	.x
		cmp.w	#ES_FALL,e_st(a0)
		beq.s	.x
		move.w	e_x(a0),d0
		sub.w	hx,d0
		cmp.w	#52,d0
		bge.s	.z
		moveq	#1,d0
		rts
.z		moveq	#0,d0
.x		rts

HCrouch:	move.w	Joy,d7
		btst	#B_DOWN,d7
		bne.s	.s
		clr.w	hst
		bra	HWalk
.s		btst	#B_A,d7
		beq.s	.x
		btst	#B_A,JoyOld+1
		bne.s	.x
		lea	HA_SWEEP,a0
		bra	HStartAtk
.x		rts

HJump:		move.w	Joy,d7
		move.l	hvy,d0
		add.l	d0,hy
		sub.l	#$3400,hvy
		btst	#B_RIGHT,d7
		beq.s	.nr
		bsr	HBlocked
		bne.s	.nl
		add.l	#$1c000,hx
.nr		btst	#B_LEFT,d7
		beq.s	.nl
		sub.l	#$18000,hx
.nl		tst.l	hatk
		bne.s	.atk
		btst	#B_A,d7
		beq.s	.na
		btst	#B_A,JoyOld+1
		bne.s	.na
		move.l	#HA_AIR,hatk
		clr.w	hhit
		clr.w	hidx
		move.w	#4,ht
		move.w	#HF_AIR,hfr
		moveq	#SX_SWISH,d0
		bsr	Sfx
		bra.s	.land
.na		moveq	#HF_JUMP,d0
		cmp.l	#$20000,hvy
		bgt.s	.f
		addq.w	#1,d0
		cmp.l	#-$20000,hvy
		bgt.s	.f
		addq.w	#1,d0
.f		move.w	d0,hfr
		bra.s	.land
.atk		subq.w	#1,ht
		bne.s	.chk
		addq.w	#1,hidx
		cmp.w	#HN_AIR-1,hidx
		ble.s	.k
		move.w	#HN_AIR-1,hidx
.k		move.w	hidx,d0
		add.w	#HF_AIR,d0
		move.w	d0,hfr
		move.w	#4,ht
.chk		tst.w	hidx
		beq.s	.land
		bsr	HeroHits
.land		tst.l	hy
		bgt.s	.x
		tst.l	hvy
		bgt.s	.x
		clr.l	hy
		clr.w	hst
		clr.w	ht
		move.w	#HF_IDLE,hfr
.x		rts

HAtk:		move.l	hatk,a0
		subq.w	#1,ht
		bgt.s	.act
		addq.w	#1,hidx
		move.w	hidx,d0
		cmp.w	2(a0),d0
		bge.s	.end
		moveq	#0,d1
		move.b	18(a0,d0.w),d1
		move.w	d1,ht
		move.w	d0,d1
		add.w	(a0),d1
		move.w	d1,hfr
		addq.w	#1,d0
		cmp.w	4(a0),d0		; ein Bild vor dem Treffer: Schwung
		bne.s	.act
		moveq	#SX_SWISH,d0
		bsr	Sfx
.act		move.l	hatk,a0
		move.w	hidx,d0
		cmp.w	4(a0),d0
		blt.s	.x
		cmp.w	6(a0),d0
		ble.s	HeroHits
.x		rts
.end		clr.w	hst
		clr.w	ht
		cmp.l	#HA_SWEEP,a0
		bne.s	.x
		btst	#B_DOWN,Joy+1
		beq.s	.x
		move.w	#HS_CROUCH,hst
		move.w	#HF_CROUCH,hfr
		rts

HeroHits:	lea	Enemy1,a4
		moveq	#0,d6
		bsr.s	.one
		lea	Enemy2,a4
		moveq	#1,d6
.one		tst.w	e_type(a4)
		beq	.x
		cmp.w	#ES_FALL,e_st(a4)
		beq	.x
		move.w	hhit,d0
		btst	d6,d0
		bne	.x
		move.l	hatk,a0
		move.w	e_x(a4),d1
		sub.w	hx,d1
		cmp.w	8(a0),d1
		blt	.x
		cmp.w	10(a0),d1
		bgt	.x
		bset	d6,d0
		move.w	d0,hhit
		move.l	a4,LastEn
		move.w	d1,d3
		bsr	HeroPos
		lsr.w	#1,d3
		add.w	#14,d3
		add.w	d3,d1
		move.w	#FEET,d2
		sub.w	12(a0),d2
		sub.w	14(a0),d2
		sub.w	#FEET,d2
		asr.w	#1,d2
		add.w	#FEET,d2		; Funke in Hoehe der Klinge
		sub.w	hy,d2
		cmp.w	#ES_GUARD,e_st(a4)	; Panzer deckt nur den mittleren Hieb
		bne.s	.hit
		cmp.l	#HA_SLASH,a0
		bne.s	.hit
		bsr	AddSpark
		move.w	#160,hpush
		moveq	#SX_CLANG,d0
		bra	Sfx
.hit		move.w	16(a0),d3
		bsr	AddSpark
		sub.w	d3,e_hp(a4)
		move.w	#2,HitStop
		add.w	d3,Score
		tst.w	e_hp(a4)
		bgt.s	.alive
		clr.w	e_hp(a4)
		move.w	#ES_FALL,e_st(a4)
		clr.w	e_idx(a4)
		move.w	#6,e_t(a4)
		move.w	#500,e_push(a4)
		move.l	e_def(a4),a1
		move.w	22(a1),d0
		add.w	d0,Score
		moveq	#SX_GRUNT,d0
		bra	Sfx
.alive		move.w	e_type(a4),d0		; Endgegner lassen sich nicht unterbrechen
		cmp.w	#3,d0
		beq.s	.arm
		cmp.w	#5,d0
		beq.s	.arm
		cmp.w	#7,d0
		beq.s	.arm
		move.w	#ES_HIT,e_st(a4)
		move.w	#16,e_t(a4)
		move.w	#340,e_push(a4)
.arm		moveq	#SX_HIT,d0
		bra	Sfx
.x		rts

HParry:		addq.w	#1,ht
		move.w	Joy,d7
		btst	#B_A,d7
		beq.s	.e
		btst	#B_LEFT,d7
		bne.s	.x
.e		clr.w	hst
.x		rts
HHit:		subq.w	#1,ht
		bgt.s	.x
		clr.w	hst
		clr.w	ht
.x		tst.l	hy			; im Sprung getroffen: herunterfallen
		ble.s	.g
		sub.l	#$30000,hy
		bpl.s	.g
		clr.l	hy
.g		rts
HDead:		addq.w	#1,ht
		move.w	ht,d0
		lsr.w	#3,d0
		cmp.w	#HN_FALL-1,d0
		ble.s	.f
		moveq	#HN_FALL-1,d0
.f		add.w	#HF_FALL,d0
		move.w	d0,hfr
		clr.l	hy
		cmp.w	#90,ht
		bne.s	.x
		tst.w	Lives
		beq.s	.over
		subq.w	#1,Lives
		move.w	#HPMAX,hhp
		clr.w	hst
		clr.w	ht
		move.w	#120,hinv
		rts
.over		move.w	#B_MOVER,Msg
		move.w	#230,MsgT
		move.w	#250,ModeT
.x		rts
HWin:		move.w	ht,d0
		addq.w	#1,ht
		move.w	#HF_WIN,hfr
		cmp.w	#10,d0
		blt.s	.x
		move.w	#HF_WIN+HN_WIN-1,hfr
.x		clr.l	hy
		rts

; ===========================================================================
;  Gegner: a4 = dieser, a5 = der andere
; ===========================================================================
Enemy:		tst.w	e_type(a4)
		beq	.x
		tst.w	e_blink(a4)
		beq.s	.nb
		subq.w	#1,e_blink(a4)
		bne.s	.nb
		clr.w	e_type(a4)		; verschwunden
		rts
.nb		move.w	e_push(a4),d0
		beq.s	.np
		ext.l	d0
		lsl.l	#8,d0
		add.l	d0,e_x(a4)
		sub.w	#32,e_push(a4)
		bpl.s	.pl
		clr.w	e_push(a4)
.pl
		move.w	CamX,d0			; nicht aus dem Bild stossen
		add.w	#125,d0
		cmp.w	e_x(a4),d0
		bge.s	.np
		move.w	d0,e_x(a4)
.np
		move.l	e_def(a4),a3
		move.w	e_st(a4),d0
		add.w	d0,d0
		move.w	.tab(pc,d0.w),d0
		jmp	.tab(pc,d0.w)
.x		rts
.tab		dc.w	EWalk-.tab,EAtk-.tab,EHit-.tab,EFall-.tab,EGuard-.tab

EWalk:		move.w	e_x(a4),d3
		sub.w	hx,d3			; Abstand zur Heldin
		move.w	8(a3),d4		; Wunschabstand
		tst.w	e_type(a5)		; steht der andere davor, dahinter anstellen
		beq.s	.al			; (auch hinter einem Gefallenen, bis er verschwunden ist: zwei Masken-Blits waeren zu teuer)
		move.w	e_x(a5),d0
		cmp.w	e_x(a4),d0
		bgt.s	.al
		bne.s	.q
		cmp.l	a4,a5			; gleichauf: Platz 1 geht vor
		bhi.s	.al
.q		move.w	#166,d4
.al		subq.w	#1,e_cool(a4)
		move.w	d3,d0
		sub.w	d4,d0
		moveq	#0,d1
		move.w	6(a3),d1		; Tempo 8.8
		lsl.l	#8,d1
		cmp.w	#3,d0
		bgt	.fwd
		cmp.w	#-14,d0
		blt	.back
		; in Reichweite: angreifen?
		cmp.w	#74,d4
		tst.w	e_cool(a4)
		bgt.s	.stand
		move.w	8(a3),d0
		cmp.w	d0,d4
		bne.s	.stand			; nur der vordere greift an
		cmp.w	#HS_DEAD,hst
		bge.s	.stand
		tst.w	hinv
		bne.s	.stand
		bsr	Rnd
		move.l	24(a3),a0
		btst	#3,d0
		beq.s	.a1
		move.l	28(a3),a0
.a1		move.l	a0,e_atk(a4)
		move.w	#ES_ATK,e_st(a4)
		clr.w	e_idx(a4)
		clr.w	e_hit(a4)
		moveq	#0,d0
		move.b	20(a0),d0
		move.w	d0,e_t(a4)
		bra	EAtkFrame
.stand		move.w	#CF_GUARD,d2		; Scherenmann und Burgwache decken sich gegen Hiebe
		cmp.w	#2,e_type(a4)
		beq.s	.gd
		move.w	#GF_GUARD,d2
		cmp.w	#6,e_type(a4)
		bne.s	.st
.gd
		cmp.w	#HS_ATK,hst
		bne.s	.st
		cmp.w	#1,hidx
		bne.s	.st
		bsr	Rnd
		and.w	#3,d0
		beq.s	.st
		move.w	#ES_GUARD,e_st(a4)
		move.w	#26,e_t(a4)
		move.w	d2,e_want(a4)
		move.w	d2,e_next(a4)
.st		rts
.fwd		sub.l	d1,e_x(a4)
		move.w	e_phase(a4),d0
		add.w	10(a3),d0
		move.w	12(a3),d1
		lsl.w	#8,d1
		cmp.w	d1,d0
		blt.s	.p
		sub.w	d1,d0
.p		move.w	d0,e_phase(a4)
		lsr.w	#8,d0
		move.w	d0,e_want(a4)
		addq.w	#1,d0
		cmp.w	12(a3),d0
		blt.s	.n
		moveq	#0,d0
.n		move.w	d0,e_next(a4)
		rts
.back		lsr.l	#1,d1
		add.l	d1,e_x(a4)
		move.w	10(a3),d1
		lsr.w	#1,d1
		move.w	e_phase(a4),d0
		sub.w	d1,d0
		bpl.s	.b1
		move.w	12(a3),d1
		lsl.w	#8,d1
		add.w	d1,d0
.b1		move.w	d0,e_phase(a4)
		lsr.w	#8,d0
		move.w	d0,e_want(a4)
		subq.w	#1,d0
		bpl.s	.n
		move.w	12(a3),d0
		subq.w	#1,d0
		bra.s	.n

EAtkFrame:	move.w	e_idx(a4),d0
		add.w	(a0),d0
		move.w	d0,e_want(a4)
		move.w	e_idx(a4),d1
		addq.w	#1,d1
		cmp.w	2(a0),d1
		bge.s	.l
		addq.w	#1,d0
		bra.s	.n
.l		moveq	#0,d0
.n		move.w	d0,e_next(a4)
		rts
EAtk:		move.l	e_atk(a4),a0
		subq.w	#1,e_t(a4)
		bgt.s	.act
		addq.w	#1,e_idx(a4)
		move.w	e_idx(a4),d0
		cmp.w	2(a0),d0
		bge	.end
		moveq	#0,d1
		move.b	20(a0,d0.w),d1
		move.w	d1,e_t(a4)
		addq.w	#1,d0
		cmp.w	4(a0),d0
		bne.s	.ns
		moveq	#SX_SWISH,d0
		cmp.l	#EA_SLAM,a0
		beq.s	.sl
		cmp.l	#EA_FIRE,a0
		bne.s	.sx
.sl
		moveq	#SX_SLAM,d0
.sx		move.l	a0,-(sp)
		bsr	Sfx
		move.l	(sp)+,a0
.ns		bsr.s	EAtkFrame
.act		tst.w	e_hit(a4)
		bne	.x
		move.w	e_idx(a4),d0
		cmp.w	4(a0),d0
		blt	.x
		cmp.w	6(a0),d0
		bgt	.x
		move.w	e_x(a4),d1
		sub.w	hx,d1
		cmp.w	10(a0),d1
		bgt	.x
		tst.w	hinv
		bne	.x
		cmp.w	#HS_DEAD,hst
		bge	.x
		move.w	hy,d1			; Hoehenbereich der Heldin
		add.w	#4,d1
		cmp.w	14(a0),d1
		bgt.s	.x
		move.w	hy,d1
		moveq	#76,d2			; geduckt
		cmp.w	#HS_CROUCH,hst
		beq.s	.du
		cmp.l	#HA_SWEEP,hatk
		bne.s	.up
		cmp.w	#HS_ATK,hst
		beq.s	.du
.up		moveq	#104,d2
.du		add.w	d2,d1
		cmp.w	12(a0),d1
		blt.s	.x
		move.w	#1,e_hit(a4)
		cmp.w	#HS_PARRY,hst
		bne.s	HurtHero
		tst.w	18(a0)
		bne.s	HurtHero
		bsr	HeroPos			; pariert: Funken, Gegner taumelt
		add.w	#34,d1
		move.w	#FEET-72,d2
		bsr	AddSpark
		move.w	#ES_HIT,e_st(a4)
		move.w	#34,e_t(a4)
		move.w	#200,e_push(a4)
		move.w	#120,hpush
		addq.w	#5,Score
		moveq	#SX_CLANG,d0
		bra	Sfx
.x		rts
.end		clr.w	e_st(a4)
		bsr	Rnd
		and.w	#31,d0
		add.w	20(a3),d0
		move.w	d0,e_cool(a4)
		rts
HurtHero:	move.w	16(a0),d0
		sub.w	d0,hhp
		bsr	HeroPos
		move.w	#FEET-60,d2
		sub.w	hy,d2
		bsr	AddSpark
		move.w	#420,hpush
		move.w	#3,HitStop
		move.w	#40,hinv
		clr.w	hidx
		move.w	#HS_HIT,hst
		move.w	#16,ht
		move.w	e_type(a4),d0
		and.w	#1,d0
		add.w	#HF_HIT,d0
		move.w	d0,hfr
		tst.w	hhp
		bgt.s	.a
		clr.w	hhp
		clr.w	ht
		move.w	#HS_DEAD,hst
.a		moveq	#SX_HURT,d0
		bra	Sfx
EHit:		move.w	14(a3),d0
		move.w	d0,e_want(a4)
		clr.w	e_next(a4)
		subq.w	#1,e_t(a4)
		bgt.s	.x
		clr.w	e_st(a4)
		move.w	#14,e_cool(a4)
.x		rts
EGuard:		subq.w	#1,e_t(a4)
		bgt.s	.x
		clr.w	e_st(a4)
.x		rts
EFall:		move.w	16(a3),d0
		add.w	e_idx(a4),d0
		move.w	d0,e_want(a4)
		move.w	e_idx(a4),d1
		addq.w	#1,d1
		cmp.w	18(a3),d1
		bge.s	.last
		addq.w	#1,d0
		move.w	d0,e_next(a4)
		subq.w	#1,e_t(a4)
		bgt.s	.x
		addq.w	#1,e_idx(a4)
		move.w	#7,e_t(a4)
		rts
.last		move.w	d0,e_next(a4)
		tst.w	e_blink(a4)
		bne.s	.x
		move.w	#40,e_blink(a4)
.x		rts

; ===========================================================================
;  Autopilot fuer Vorfuehrung und Test: ueberschreibt Joy
; ===========================================================================
AutoInput:	moveq	#0,d6
		lea	Enemy1,a0
		move.w	#999,d5
		sub.l	a1,a1
		moveq	#1,d4
.l		tst.w	e_type(a0)
		beq.s	.n
		cmp.w	#ES_FALL,e_st(a0)
		beq.s	.n
		move.w	e_x(a0),d0
		sub.w	hx,d0
		cmp.w	d5,d0
		bge.s	.n
		move.w	d0,d5
		move.l	a0,a1
.n		lea	Enemy2,a0
		dbf	d4,.l
		cmp.w	#96,d5
		bgt.s	.walk
		cmp.w	#ES_ATK,e_st(a1)
		bne.s	.hit
		move.l	e_atk(a1),a0
		tst.w	18(a0)
		bne.s	.away
		cmp.w	#HS_ATK,hst
		beq.s	.set
		moveq	#1<<B_LEFT|1<<B_A,d6
		bra.s	.set
.away		moveq	#1<<B_LEFT,d6
		bra.s	.set
.hit		move.w	Frame,d0
		and.w	#15,d0
		bne.s	.set
		bsr	Rnd
		and.w	#3,d0
		move.b	.moves(pc,d0.w),d6
		bra.s	.set
.walk		moveq	#1<<B_RIGHT,d6
.set		move.w	d6,Joy
		rts
.moves		dc.b	1<<B_A,1<<B_A|1<<B_RIGHT,1<<B_A|1<<B_DOWN,1<<B_A|1<<B_RIGHT
		even
