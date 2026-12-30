; ===========================================================================
;  G E Z E I T E N K L I N G E  -  Level 1: Der Damm
;  Amiga 500 (OCS, 68000, 512 KB Chip + 512 KB Slow/Fast), PAL, 50 Bilder/s
;  a6 zeigt ueberall auf $dff000.
; ===========================================================================
		include	"build/equ.i"
		ifnd	ORGADR
ORGADR		equ	$c10000
		endif
		org	ORGADR
B_UP		equ	0
B_DOWN		equ	1
B_LEFT		equ	2
B_RIGHT		equ	3
B_A		equ	4
SCRROW		equ	48			; Bytes je Zeile und Plane im Figurenpuffer
ROW3		equ	SCRROW*3
FETCH		equ	40			; 20 Worte DMA je Zeile: 304 sichtbare Pixel
PP		macro
		ifd	PROF
		movem.l	d0-d2/a0,-(sp)
		moveq	#\1,d1
		bsr	ProfPt
		movem.l	(sp)+,d0-d2/a0
		endc
		endm

Start:		bra.w	Entry
CodeSize:	dc.l	0			; vom Build eingetragen
Entry:		lea	Start(pc),a0		; selbst relozieren
		move.l	a0,d1
		sub.l	#Start,d1
		move.l	CodeSize(pc),d0
		lea	0(a0,d0.l),a1
.rel		moveq	#0,d0
		move.w	(a1)+,d0
		beq.s	.reldone
		cmp.w	#$ffff,d0
		bne.s	.r1
		add.l	#$fffe,a0
		bra.s	.rel
.r1		add.l	d0,a0
		add.l	d1,(a0)
		bra.s	.rel
.reldone	lea	$dff000,a6
		move.l	#BssEnd+15,d0
		and.b	#$f0,d0
		lea	Bss,a0
		move.w	#(BssEnd-Bss)/2-1,d1
.bss		clr.w	(a0)+
		dbf	d1,.bss
		move.l	d0,FastData
		lea	$8.w,a0
		moveq	#61,d0
.v		move.l	#Dummy,(a0)+
		dbf	d0,.v
		move.l	#Lev3,$6c.w
		move.w	#$2000,sr
		move.l	#CODETRACKS+1,d2
		lea	CHIPIMG,a0
		move.l	#CHIPLEN,d3
		bsr	LoadTracks
		move.l	#CODETRACKS+1+CHIPTRACKS,d2
		move.l	FastData,a0
		move.l	#FASTFILE,d3
		bsr	LoadTracks
		move.w	#$7fff,$96(a6)
		lea	PFA,a0			; Bildpuffer + HUD loeschen
		move.w	#(PFB+FIGH*ROW3-PFA)/4-1,d0
.clr		clr.l	(a0)+
		dbf	d0,.clr
		lea	F_raider,a0		; Bildadressen auf Fast-RAM umrechnen
		move.w	#RF_FALL+RN_FALL+CF_FALL+CN_FALL+AF_FALL+AN_FALL-1,d0
		move.l	FastData,d1
.fx		add.l	d1,(a0)
		lea	EFSIZE(a0),a0
		dbf	d0,.fx
		lea	COP1,a0
		move.l	#PFA,d0
		bsr	BuildCop
		lea	COP2,a0
		move.l	#PFB,d0
		bsr	BuildCop
		bsr	InitTitle
		move.l	#COP1,$80(a6)
		move.w	d0,$88(a6)
		move.w	#$7fff,$9c(a6)
		move.w	#$c060,$9a(a6)		; VBI + Blitter-Interrupt
.vb		tst.w	VbiCnt
		beq.s	.vb
		move.w	#$83e0,$96(a6)		; BPL, COP, BLT, SPR
		move.w	#$ff00,$34(a6)
		move.w	#1,MusicOn
; ===========================================================================
;  Hauptschleife: ein Durchlauf je Bild.
;  Der Blitter arbeitet seine Warteschlange per Interrupt ab, die CPU rechnet weiter.
; ===========================================================================
MainLoop:	move.w	VbiCnt,d0
.w		cmp.w	VbiCnt,d0
		beq.s	.w
Main2:		move.w	VbiCnt,d0
		move.w	d0,d1
		sub.w	LoopVbi,d1
		subq.w	#1,d1
		ble.s	.nd
		add.w	d1,PerfDrops
.nd		move.w	d0,LoopVbi
		eor.w	#1,CurBuf		; der eben abgeloeste Puffer ist frei
		bne.s	.b1
		move.l	#COP1,CurCop
		move.l	#PFA,CurPF
		bra.s	.b2
.b1		move.l	#COP2,CurCop
		move.l	#PFB,CurPF
.b2		addq.w	#1,Frame
		bsr	QueueClears		; Blitter loescht, waehrend die Logik laeuft
		bsr	ReadInput
		bsr	Logic
		PP	0
		bsr	DrawAll
		PP	1
		bsr	UpdateScroll
		PP	2
		bsr	UpdatePal
		bsr	LoadEnemies
		bsr	DrawHud
		PP	3
		move.w	#$8400,$96(a6)		; BLTPRI: die CPU wartet jetzt nur noch, der Blitter bekommt den Bus
.q		tst.w	QBusy			; alle Blits fertig?
		bne.s	.q
		move.w	#$0400,$96(a6)
		PP	4
.b		bsr	Beam			; Spritekoepfe erst aendern, wenn das laufende Bild sie gelesen hat
		cmp.w	#30,d0
		blt.s	.b
		bsr	SetSprites
		move.l	CurCop,$80(a6)
		bsr	Beam
		move.w	VbiCnt,d1
		sub.w	LoopVbi,d1
		mulu	#312,d1
		add.w	d1,d0
		move.w	d0,PerfLast
		cmp.w	PerfMax,d0
		ble.s	.nm
		move.w	d0,PerfMax
.nm		ext.l	d0
		add.l	d0,PerfSum
		addq.l	#1,PerfCnt
		tst.w	PerfMode		; Taste R: Restzeit als roter Rahmen
		beq	MainLoop
		move.w	#$800,$180(a6)
.vv		move.w	VbiCnt,d0
		cmp.w	LoopVbi,d0
		beq.s	.vv
		move.w	#0,$180(a6)
		bra	Main2			; Bildwechsel ist schon da

Beam:		move.l	$4(a6),d0
		lsr.l	#8,d0
		and.w	#$1ff,d0
		rts
		ifd	PROF
ProfPt:		bsr.s	Beam
		move.w	VbiCnt,d2
		sub.w	LoopVbi,d2
		mulu	#312,d2
		add.w	d2,d0
		lea	ProfTab,a0
		lsl.w	#3,d1
		add.w	d1,a0
		ext.l	d0
		add.l	d0,(a0)+
		cmp.l	(a0),d0
		ble.s	.x
		move.l	d0,(a0)
.x		rts
		endc
Dummy:		move.w	#$7fff,$dff09c
		rte
; ---------------------------------------------------------------------------
Lev3:		btst	#6,$dff01f		; Blitter fertig -> naechster Auftrag
		beq.s	Vbi
		movem.l	d0-d5/a0/a6,-(sp)
		lea	$dff000,a6
		move.w	#$0040,$9c(a6)
		btst	#6,$2(a6)
.bw		btst	#6,$2(a6)
		bne.s	.bw
		move.l	QHead,a0
		cmp.l	QTail,a0
		beq.s	.idle
		movem.l	(a0)+,d0-d5
		movem.l	d0-d5,$40(a6)
		move.l	(a0)+,$60(a6)
		move.l	(a0)+,$64(a6)
		move.w	(a0)+,$58(a6)
		move.l	a0,QHead
		movem.l	(sp)+,d0-d5/a0/a6
		rte
.idle		clr.w	QBusy
		movem.l	(sp)+,d0-d5/a0/a6
		rte
Vbi:		movem.l	d0-d7/a0-a6,-(sp)
		lea	$dff000,a6
		btst	#5,$1f(a6)
		beq.s	.end
		move.w	#$0020,$9c(a6)
		addq.w	#1,VbiCnt
		bsr	Keyboard
		tst.w	MusicOn
		beq.s	.end
		bsr	Music
.end		movem.l	(sp)+,d0-d7/a0-a6
		rte

		include	"src/sound.i"
		include	"src/input.i"
		include	"src/draw.i"
		include	"src/game.i"
PROGRESS	macro
		move.w	d2,d0			; Ladeanzeige: Rahmenfarbe laeuft von Nacht nach Meer
		lsr.w	#4,d0
		move.w	d0,$180(a6)
		endm
		include	"src/loader.i"
; ===========================================================================
		include	"build/tables.i"
		even
Song:		incbin	"build/song.bin"
Pals:		incbin	"build/pals.bin"
Font8:		incbin	"build/font8.bin"
		even
FastData:	dc.l	0
Seed:		dc.l	$12345679
CurCop:		dc.l	COP1
CurPF:		dc.l	PFA
MusPos:		dc.l	Song
QHead:		dc.l	Queue
QTail:		dc.l	Queue
PerfLast:	dc.w	0
PerfMax:	dc.w	0
PerfDrops:	dc.w	0
PerfSum:	dc.l	0
PerfCnt:	dc.l	0
PerfMode:	dc.w	0
		cnop	0,4
Bss:
ProfTab:	ds.l	16
Queue:		ds.b	34*64
QBusy:		ds.w	1
VbiCnt:		ds.w	1
LoopVbi:	ds.w	1
Frame:		ds.w	1
CurBuf:		ds.w	1
MusicOn:	ds.w	1
MusTick:	ds.w	1
MusTrig:	ds.w	1
RelVol:		ds.w	1
LeadVol:	ds.w	1
Chans:		ds.b	24
SfxReq:		ds.w	1
SfxPrioN:	ds.w	1
SfxPhase:	ds.w	1
SfxTime:	ds.w	1
SfxPer:		ds.w	1
SfxVol:		ds.w	1
SfxPtr:		ds.l	1
Joy:		ds.w	1
JoyOld:		ds.w	1
Keys:		ds.b	128
KeyAck:		ds.b	1
LastKey:	ds.b	1
RowOfs:		ds.w	LINES			; Lage des BPLCON1-Befehls jeder Zeile
OfsPfPal:	ds.w	1
OfsStrip:	ds.w	1
CamLast:	ds.w	2
Dirty:		ds.b	2*(2+16*8)		; je Puffer: Anzahl, dann Adresse.l, BLTSIZE.w, Modulo.w
Rects:		ds.w	1+16*4			; in diesem Bild belegte Rechtecke
DefTab:		ds.w	16			; je Puffer: zuletzt kopierte Baender des vorderen Gegners
OldR:		ds.w	8
NewR:		ds.w	8
NoDirty:	ds.w	1
Loaded:		ds.w	1
PalPos:		ds.w	1
PalSet:		ds.w	1
SprHide:	ds.w	1
GameVars:
Mode:		ds.w	1
ModeT:		ds.w	1
CamX:		ds.w	1
CamLock:	ds.w	1
Wave:		ds.l	1
WaveN:		ds.w	1
WaveT:		ds.w	1
WaveP:		ds.l	1
Msg:		ds.w	1
MsgT:		ds.w	1
Score:		ds.w	1
Lives:		ds.w	1
LampBits:	ds.w	1
Shake:		ds.w	1
HitStop:	ds.w	1
HudHp:		ds.w	1
HudEhp:		ds.w	1
HudScore:	ds.w	1
HudLives:	ds.w	1
HudEn:		ds.w	1
LastEn:		ds.l	1
AutoPlay:	ds.w	1
hx:		ds.l	1			; 16.16 Welt
hy:		ds.l	1			; 16.16 Hoehe
hvy:		ds.l	1
hst:		ds.w	1
ht:		ds.w	1
hfr:		ds.w	1
hphase:		ds.w	1
hhp:		ds.w	1
hinv:		ds.w	1
hatk:		ds.l	1
hidx:		ds.w	1
hhit:		ds.w	1
hpush:		ds.w	1
Enemy1:		ds.b	e_SIZE
Enemy2:		ds.b	e_SIZE
Sparks:		ds.w	4*4			; Zeit, x (Bild), y, -
SparkN:		ds.w	1
GameEnd:
		even
BssEnd:
CodeEnd:
