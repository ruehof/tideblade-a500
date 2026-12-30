; ---------------------------------------------------------------------------
;  Musik + Effekte.  Kanal 0 Schlagzeug, 1 Bass, 2 Glocken, 3 Streicher/Effekt
;  Ablauf ohne Warteschleifen: Tick n-1 DMA aus, Tick 0 neue Werte, Tick 1 Loop
; ---------------------------------------------------------------------------
MUSSPEED	equ	5
Music:		move.w	RelVol,d0		; Melodie klingt nach dem Notenende aus (Hallfahne)
		beq.s	.nr
		move.w	d0,d1
		lsr.w	#4,d1
		addq.w	#1,d1
		sub.w	d1,d0
		move.w	d0,RelVol
		move.w	d0,$c8(a6)
.nr		lea	Chans,a4
		move.w	MusTick,d0
		addq.w	#1,d0
		cmp.w	#MUSSPEED,d0
		blt.s	.t
		moveq	#0,d0
.t		move.w	d0,MusTick
		cmp.w	#MUSSPEED-1,d0
		beq	.pre
		tst.w	d0
		beq.s	.row
		cmp.w	#1,d0
		beq	.loops
		bra	.sfx
.row		move.l	MusPos,a0		; vorbereitete Zeile starten
		lea	$a0(a6),a1
		moveq	#0,d5
		moveq	#3,d7
.ch		move.b	(a0),d0
		beq	.next
		cmp.w	#0,d7
		bne.s	.free
		tst.w	SfxTime			; Kanal 3 gerade vom Effekt belegt
		bne.s	.next
.free		cmp.b	#255,d0
		bne.s	.play
		cmp.w	#1,d7			; Kanal 2 = Melodie
		beq.s	.rel
		move.w	#0,8(a1)
		bra.s	.next
.rel		move.w	LeadVol,RelVol
		bra.s	.next
.play		and.w	#$ff,d0
		subq.w	#1,d0
		lsl.w	#3,d0
		lea	smp_tab,a2
		add.w	d0,a2
		move.l	(a2)+,d1
		move.l	d1,(a1)
		move.w	(a2)+,d4
		move.w	d4,4(a1)
		moveq	#0,d2
		move.b	1(a0),d2
		move.w	d2,8(a1)
		cmp.w	#1,d7
		bne.s	.nl
		move.w	d2,LeadVol
		clr.w	RelVol
.nl
		move.w	2(a0),6(a1)
		move.w	(a2),d3
		bne.s	.lp
		move.l	#NULLSMP,d1
		moveq	#1,d3
		bra.s	.ls
.lp		sub.w	d3,d4			; die Schleife liegt am Ende des Samples
		add.w	d4,d4
		ext.l	d4
		add.l	d4,d1
.ls		move.l	d1,(a4)
		move.w	d3,4(a4)
		moveq	#3,d4
		sub.w	d7,d4
		bset	d4,d5
.next		addq.l	#4,a0
		lea	16(a1),a1
		addq.l	#6,a4
		dbf	d7,.ch
		cmp.l	#Song+SONGLEN,a0
		blt.s	.pos
		lea	Song+SONGLOOP,a0
.pos		move.l	a0,MusPos
		move.w	d5,MusTrig
		or.w	#$8000,d5
		move.w	d5,$96(a6)
		bra.s	.sfx
.loops		move.w	MusTrig,d5
		lea	$a0(a6),a1
		moveq	#0,d4
.l1		btst	d4,d5
		beq.s	.l2
		move.l	(a4),(a1)
		move.w	4(a4),4(a1)
.l2		addq.l	#6,a4
		lea	16(a1),a1
		addq.w	#1,d4
		cmp.w	#4,d4
		blt.s	.l1
		bra.s	.sfx
.pre		move.l	MusPos,a0		; DMA der gleich neu angeschlagenen Kanaele aus
		moveq	#0,d5
		moveq	#0,d4
.p1		move.b	(a0),d0
		beq.s	.p2
		cmp.b	#255,d0
		beq.s	.p2
		cmp.w	#3,d4
		bne.s	.p3
		tst.w	SfxTime
		bne.s	.p2
.p3		bset	d4,d5
.p2		addq.l	#4,a0
		addq.w	#1,d4
		cmp.w	#4,d4
		blt.s	.p1
		move.w	d5,$96(a6)
.sfx		; --- Effektkanal
		tst.w	SfxTime
		beq.s	.idle
		subq.w	#1,SfxTime
.idle		move.w	SfxPhase,d0
		beq.s	.new
		subq.w	#1,d0
		bne.s	.ph2
		move.l	SfxPtr,a0		; Phase 1: starten
		move.l	(a0)+,$d0(a6)
		move.w	(a0),$d4(a6)
		move.w	SfxPer,$d6(a6)
		move.w	SfxVol,$d8(a6)
		move.w	#$8008,$96(a6)
		move.w	#2,SfxPhase
		rts
.ph2		move.l	#NULLSMP,$d0(a6)	; Phase 2: Schleife stumm
		move.w	#1,$d4(a6)
		clr.w	SfxPhase
		rts
.new		move.w	SfxReq,d0
		beq.s	.none
		clr.w	SfxReq
		clr.w	SfxPrioN
		subq.w	#1,d0
		lsl.w	#4,d0
		lea	SfxTab,a0
		add.w	d0,a0
		move.w	(a0)+,d1		; Sample
		move.w	(a0)+,SfxPer
		move.w	(a0)+,SfxVol
		move.w	(a0)+,SfxTime
		subq.w	#1,d1
		lsl.w	#3,d1
		lea	smp_tab,a0
		add.w	d1,a0
		move.l	a0,SfxPtr
		move.w	#8,$96(a6)
		move.w	#1,SfxPhase
.none		rts

; d0 = Effektnummer (hoehere Nummer = hoehere Prioritaet)
Sfx:		cmp.w	SfxPrioN,d0
		blt.s	.no
		move.w	d0,SfxPrioN
		move.w	d0,SfxReq
.no		rts
SX_SWISH	equ	1
SX_CLANG	equ	2
SX_HIT		equ	3
SX_HEAL		equ	4
SX_GRUNT	equ	5
SX_HURT		equ	6
SX_SLAM		equ	7
SfxTab:		dc.w	SM_SWISH,220,40,9,0,0,0,0
		dc.w	SM_CLANG,200,54,15,0,0,0,0
		dc.w	SM_HIT,212,64,11,0,0,0,0
		dc.w	SM_HEAL,212,50,14,0,0,0,0
		dc.w	SM_GRUNT,424,64,17,0,0,0,0
		dc.w	SM_HURT,424,64,13,0,0,0,0
		dc.w	SM_SLAM,230,64,20,0,0,0,0
