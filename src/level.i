; ===========================================================================
;  Level laden: gepackte Bloecke von Diskette, Ladebild, Levelwerte setzen
; ===========================================================================
LADETITEL	equ	26*30*3			; Bytes je Schriftzug im Zusatzspeicher
; Felder wie LevVars in main.s: 14 Langworte, dann Worte
LV		macro
		dc.l	Waves\1,Posts\1,Lamps\1,HFrames\2,RowBase\1,RowKind\1,Segs\1,StripPal\1
		dc.l	PALOFS\1,BGPL\1,Song+SONG\1,Song+SONGE\1,Song+SONGL\1,Story\1
		dc.w	\3,\4,\2-1,SEG_LCHIP\1,SEG_LFAST\1,0
		endm
LEVSIZE		equ	14*4+12
LevTab:		LV	1,1,5,0
		LV	2,1,6,0
		LV	3,2,4,1
Story1:		dc.b	'DIE FLUT STEIGT. JORUN HAT WACHE.',0
		dc.b	'NIEMAND KOMMT UNGESEHEN VOM MEER.',0
Story2:		dc.b	'DIE DIEBE KAMEN AUS SALZHAFEN.',0
		dc.b	'DORT BRENNT NACHTS NOCH LICHT...',0
Story3:		dc.b	'IN DER GLUTBURG IST ES HEISS WIE IN',0
		dc.b	'EINER ESSE. JORUN LEGT DEN MANTEL AB.',0
		even
LoadCop:	dc.w	$8e,$2c91,$90,$fcc1,$92,$38,$94,$d0,$100,$3200,$102,0,$104,0
		dc.w	$108,ROW3-FETCH,$10a,ROW3-FETCH
		dc.w	$e0,PFA>>16,$e2,PFA&$ffff,$e4,(PFA+SCRROW)>>16,$e6,(PFA+SCRROW)&$ffff,$e8,(PFA+SCRROW*2)>>16,$ea,(PFA+SCRROW*2)&$ffff
		dc.w	$180,0,$182,$112,$184,$556,$186,$fff,$188,$fb4,$18a,$a62,$18c,$234,$18e,$7bd
		dc.w	$d001,$fffe,$100,$200,$ffff,$fffe
LoadCopE:

; d0 = Level 0..2.  Laedt, was fehlt, und baut die Copperlisten neu.
LoadLevel:	move.w	d0,CurLevel
		move.w	d0,SelLevel
.q		tst.w	QBusy
		bne.s	.q
		move.w	#$01a0,$96(a6)		; Bild, Copper und Sprites aus
		move.w	#0,$180(a6)
		mulu	#LEVSIZE,d0
		lea	LevTab,a0
		add.l	d0,a0
		lea	LevVars,a1
		move.w	#$2700,sr		; der Musik-Interrupt darf keine halben Werte sehen
		moveq	#LEVSIZE/2-1,d1
.v		move.w	(a0)+,(a1)+
		dbf	d1,.v
		move.l	LSong,MusPos
		move.w	#$2000,sr
		move.l	FastData,d1
		add.l	d1,LPals
		move.l	d1,d0
		add.l	#FASTMAX,d0
		move.l	d0,PackBuf
		; --- Ladebild: Levelname, zwei Zeilen Geschichte, Balken
		lea	PFA,a0
		move.w	#(PFB+FIGH*ROW3-PFA)/4-1,d0
.clr		clr.l	(a0)+
		dbf	d0,.clr
		lea	Titles,a0
		move.w	CurLevel,d0
		mulu	#LADETITEL,d0
		add.l	d0,a0
		lea	PFA+44*ROW3+4,a1
		moveq	#25*3+2,d1
.t		moveq	#14,d2
.t1		move.w	(a0)+,(a1)+
		dbf	d2,.t1
		lea	SCRROW-30(a1),a1
		dbf	d1,.t
		move.l	#PFA+86*ROW3,TxtBase
		move.l	LStory,a0
		moveq	#2,d0
		moveq	#3,d1
		bsr	HudText
		move.l	#PFA+100*ROW3,TxtBase
		moveq	#2,d0
		moveq	#3,d1
		bsr	HudText
		move.l	#HUD,TxtBase
		lea	LoadCop,a0
		lea	PFB,a1
		moveq	#(LoadCopE-LoadCop)/2-1,d0
.lc		move.w	(a0)+,(a1)+
		dbf	d0,.lc
.vb		bsr	Beam
		cmp.w	#280,d0
		blt.s	.vb
		move.l	#PFB,$80(a6)
		move.w	d0,$88(a6)
		move.w	#$83c0,$96(a6)
		; --- was fehlt?
		lea	SegList,a2
		tst.w	CommonIn
		bne.s	.c1
		move.w	#SEG_COMMON,(a2)+
		move.w	#SEG_RAIDER,(a2)+
.c1		move.w	LJor,d0
		addq.w	#1,d0
		cmp.w	JorIn,d0
		beq.s	.c2
		move.w	d0,JorIn
		add.w	#SEG_JOR1-1,d0
		move.w	d0,(a2)+
.c2		move.w	CurLevel,d0
		addq.w	#1,d0
		cmp.w	LevIn,d0
		beq.s	.c3
		move.w	d0,LevIn
		move.w	LSegChip,(a2)+
		move.w	LSegFast,(a2)+
.c3		move.w	#-1,(a2)
		lea	SegList,a2		; Spuren zaehlen fuer den Balken
		moveq	#0,d3
.sum		move.w	(a2)+,d0
		bmi.s	.sd
		mulu	#16,d0
		lea	SegDir,a0
		move.l	4(a0,d0.w),d1
		add.l	#5631,d1
		divu	#5632,d1
		add.w	d1,d3
		bra.s	.sum
.sd		move.w	d3,LoadTot
		clr.w	LoadPos
		lea	SegList,a2
.load		move.w	(a2)+,d0
		bmi.s	.ld
		bsr	LoadSeg
		tst.w	CommonIn		; Klang ist da: ab jetzt spielt Musik weiter, auch beim Laden
		bne.s	.load
		move.w	#1,CommonIn
		move.w	#1,MusicOn
		bra.s	.load
.ld		; --- Bild aufbauen
		move.w	#$0180,$96(a6)
		lea	PFA,a0
		move.w	#(PFB+FIGH*ROW3-PFA)/4-1,d0
.clr2		clr.l	(a0)+
		dbf	d0,.clr2
		lea	LevClr,a0
		move.w	#(LevClrE-LevClr)/2-1,d0
.bc		clr.w	(a0)+
		dbf	d0,.bc
		move.w	#LINES,PalPos
		lea	COP1,a0
		move.l	#PFA,d0
		bsr	BuildCop
		lea	COP2,a0
		move.l	#PFB,d0
		bsr	BuildCop
		clr.w	CurBuf
		move.l	#COP1,CurCop
		move.l	#PFA,CurPF
		move.w	#1,SprHide
		bsr	SetSprites
		move.l	#COP2,CurCop
		bsr	SetSprites
		clr.w	SprHide
.vb2		bsr	Beam
		cmp.w	#280,d0
		blt.s	.vb2
		move.l	#COP1,$80(a6)
		move.w	d0,$88(a6)
		move.w	#$83e0,$96(a6)
		move.w	VbiCnt,LoopVbi
		rts

; d0 = Blocknummer: von Diskette in den Puffer, dann an seinen Platz entpacken
LoadSeg:	movem.l	d0-d7/a0-a5,-(sp)
		mulu	#16,d0
		lea	SegDir,a3
		add.w	d0,a3
		moveq	#0,d2
		move.w	(a3)+,d2
		add.w	#CODETRACKS+1,d2
		move.w	(a3)+,d4
		move.l	(a3)+,d3
		move.l	(a3)+,d5
		move.l	(a3)+,a1
		tst.w	d4			; Ziel im Zusatzspeicher?
		beq.s	.c
		add.l	FastData,a1
.c		move.l	PackBuf,a0
		bsr	LoadTracks
		lea	0(a1,d5.l),a2
		bsr.s	Unpack
		movem.l	(sp)+,d0-d7/a0-a5
		rts

; Entpacker (Gegenstueck zu gfx/pack.py): a0 = gepackt, a1 = Ziel, a2 = Zielende
GETBIT		macro
		add.b	d0,d0
		bne.s	.\@
		move.b	(a0)+,d0
		addx.b	d0,d0
.\@
		endm
Unpack:		moveq	#-128,d0
		moveq	#0,d2
UpLit:		bsr.s	UpGamma
		subq.w	#1,d1
.l		move.b	(a0)+,(a1)+
		dbf	d1,.l
		cmp.l	a2,a1
		bcc.s	UpEnd
		GETBIT
		bcs.s	UpNew
		bsr.s	UpGamma			; gleicher Abstand wie zuvor
		bra.s	UpCopy
UpNew:		bsr.s	UpGamma
		subq.w	#1,d1
		lsl.w	#8,d1
		move.b	(a0)+,d1
		moveq	#0,d2
		move.w	d1,d2
		addq.l	#1,d2
		bsr.s	UpGamma
		addq.w	#1,d1
UpCopy:		move.l	a1,a3
		sub.l	d2,a3
		subq.w	#1,d1
.c		move.b	(a3)+,(a1)+
		dbf	d1,.c
		cmp.l	a2,a1
		bcc.s	UpEnd
		GETBIT
		bcs.s	UpNew
		bra.s	UpLit
UpEnd:		rts
UpGamma:	moveq	#1,d1
.g		GETBIT
		bcs.s	.x
		GETBIT
		addx.w	d1,d1
		bra.s	.g
.x		rts

; ein Schritt des Ladebalkens (je gelesene Spur), aendert keine Register
LoadTick:	movem.l	d0-d1/a0,-(sp)
		addq.w	#1,LoadPos
		move.w	LoadPos,d0
		mulu	#36,d0
		divu	LoadTot,d0
		cmp.w	#36,d0
		ble.s	.k
		moveq	#36,d0
.k		lea	PFA+126*ROW3+2,a0
		bra.s	.n
.b		moveq	#5,d1
.y		move.b	#-1,(a0)
		move.b	#-1,SCRROW(a0)
		move.b	#-1,SCRROW*2(a0)
		lea	ROW3(a0),a0
		dbf	d1,.y
		lea	1-6*ROW3(a0),a0
.n		dbf	d0,.b
		movem.l	(sp)+,d0-d1/a0
		rts
