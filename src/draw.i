; ===========================================================================
;  Copperlisten, Zeilen-Parallax, Blitter-Warteschlange, Figuren, HUD
; ===========================================================================
; a0 = Copperliste, d0 = Figurenpuffer
MOV		macro				; Register, Wert
		move.w	#\1,(a0)+
		move.w	\2,(a0)+
		endm
CSPR		equ	11*4			; Lage der Spritezeiger
CBG		equ	CSPR+16*4		; Lage der Hintergrundzeiger
BuildCop:	move.l	a0,a4
		move.l	d0,d6
		lea	CopHead,a1
.h		move.l	(a1)+,d0
		beq.s	.hd
		move.l	d0,(a0)+
		bra.s	.h
.hd		move.w	#$120,d1		; Sprites
		moveq	#15,d2
.sp		move.w	d1,(a0)+
		clr.w	(a0)+
		addq.w	#2,d1
		dbf	d2,.sp
		move.w	#$e4,d1			; Hintergrund: Planes 2, 4, 6
		moveq	#2,d2
.bg		move.w	d1,(a0)+
		clr.w	(a0)+
		addq.w	#2,d1
		move.w	d1,(a0)+
		clr.w	(a0)+
		addq.w	#6,d1
		dbf	d2,.bg
		move.l	#HUD,d0			; vorn: Planes 1, 3, 5
		move.w	#$e0,d1
		moveq	#2,d2
.fg		swap	d0
		move.w	d1,(a0)+
		move.w	d0,(a0)+
		swap	d0
		addq.w	#2,d1
		move.w	d1,(a0)+
		move.w	d0,(a0)+
		addq.w	#6,d1
		add.l	#SCRROW,d0
		dbf	d2,.fg
		lea	SprPal,a1
		move.w	#$1a2,d1
		moveq	#14,d2
		bsr	.cols
		lea	HudPal,a1
		bsr	.cols7
		lea	RowOfs,a2
		move.l	LRowBase,a3
		move.l	LPals,a5
		moveq	#0,d7			; Zeile
.row		move.w	d7,d0
		add.w	#43,d0
		lsl.w	#8,d0
		or.w	#$df,d0
		move.w	d0,(a0)+
		move.w	#$fffe,(a0)+
		cmp.w	#17,d7			; --- Sonderbefehle einzelner Zeilen
		bne.s	.n17
		move.l	a0,d0
		sub.l	a4,d0
		move.w	d0,OfsPfPal
		lea	PfPals,a1
		bsr	.cols7
.n17		cmp.w	#FIGTOP-1,d7
		bne.s	.n19
		move.l	d6,d0
		sub.l	#HUD+(FIGTOP-1)*ROW3+FETCH,d0
		MOV	$108,d0			; Sprung per Modulo: HUD -> Figurenpuffer
.n19		cmp.w	#FIGTOP,d7
		bne.s	.n20
		MOV	$108,#ROW3-FETCH
.n20		cmp.w	#FIGTOP+1,d7		; Schriftzeilen: Text vor den Sprites, damit ihn das Schwert nicht verdeckt
		bne.s	.n21
		MOV	$104,#$20
.n21		cmp.w	#FIGTOP+36,d7
		bne.s	.n22
		MOV	$104,#$24
.n22		cmp.w	#FIGBOT-2,d7
		bne.s	.n184
		move.l	LStripPal,a1
		bsr	.cols7
.n184		cmp.w	#FIGBOT,d7
		bne.s	.n186
		move.l	a0,d0
		sub.l	a4,d0
		move.w	d0,OfsStrip
		move.w	#$e0,d1
		moveq	#2,d2
.st		move.w	d1,(a0)+
		clr.w	(a0)+
		addq.w	#2,d1
		move.w	d1,(a0)+
		clr.w	(a0)+
		addq.w	#6,d1
		dbf	d2,.st
		MOV	$108,#STRIPROW*3-FETCH
.n186		move.l	a0,d0
		sub.l	a4,d0
		move.w	d0,(a2)+
		move.w	#$102,d1		; BPLCON1 (im Himmel nur am Bandanfang noetig)
		move.l	LRowKind,a1
		tst.b	0(a1,d7.w)
		bne.s	.con
		move.w	#$1fe,d1
.con		move.w	d1,(a0)+
		clr.w	(a0)+
		move.w	#$10a,(a0)+		; BPL2MOD: Zeilenbreite - DMA
		move.w	2(a3),d1
		sub.w	(a3)+,d1
		sub.w	#FETCH,d1
		move.w	d1,(a0)+
		move.l	a5,a1
		move.w	#$192,d1
		moveq	#6,d2
		bsr.s	.cols
		move.l	a1,a5
		addq.w	#1,d7
		cmp.w	#LINES,d7
		bne	.row
		move.l	#$fffffffe,(a0)+
		moveq	#-1,d0
		move.l	d0,CamLast
		rts
.cols7		move.w	#$182,d1
		moveq	#6,d2
.cols		move.w	d1,(a0)+
		move.w	(a1)+,(a0)+
		addq.w	#2,d1
		dbf	d2,.cols
		rts
CopHead:	dc.w	$8e,$2c91,$90,$fcc1,$92,$38,$94,$d0,$100,$6600,$102,0,$104,$24
		dc.w	$108,ROW3-FETCH,$10a,0,$1fe,0,$180,0
		dc.l	0

; ---------------------------------------------------------------------------
;  Scrolling: 4 Wolken-/Kuestenbaender, darunter jede Zeile mit eigenem Tempo.
;  BPLCON1 = Feinverschiebung, BPL2MOD = Sprung zur Wortposition der naechsten Zeile.
; ---------------------------------------------------------------------------
UpdateScroll:	move.l	CurCop,a1
		move.w	CamX,d7
		move.w	CurBuf,d0
		add.w	d0,d0
		lea	CamLast,a0
		cmp.w	0(a0,d0.w),d7
		beq	.done
		move.w	d7,0(a0,d0.w)
		; Vordergrund: Tempo 1,5, Periode 640
		moveq	#0,d0
		move.w	d7,d0
		mulu	#3,d0
		lsr.l	#1,d0
		divu	#640,d0
		swap	d0
		move.w	d0,d4
		neg.w	d4
		and.w	#15,d4			; PF1-Feinwert
		add.w	#15,d0
		lsr.w	#4,d0
		add.w	d0,d0
		ext.l	d0
		add.l	#STRIP,d0
		move.w	OfsStrip,d1
		lea	2(a1,d1.w),a0
		moveq	#2,d2
.st		swap	d0
		move.w	d0,(a0)
		swap	d0
		move.w	d0,4(a0)
		addq.l	#8,a0
		add.l	#STRIPROW,d0
		dbf	d2,.st
		move.w	d4,StripFine
		move.l	LSegs,a2		; Abschnitte: Band (ein Tempo) oder Perspektive (Tempo waechst je Zeile)
		move.l	LRowBase,a0
		lea	RowOfs,a3
		lea	ModScr,a4
		moveq	#0,d5
		moveq	#15,d6
.seg		move.w	(a2)+,d7
		bmi	.done
		move.w	(a2)+,d2
		move.w	CamX,d3
		btst	#0,d2			; Abschnitt wiederholt sich alle 1024 Kamerapixel
		beq.s	.nw
		and.w	#1023,d3
.nw		moveq	#0,d4
		btst	#1,d2
		beq.s	.ns
		move.w	StripFine,d4
.ns		move.w	(a2)+,d0
		mulu	d3,d0
		swap	d0
		move.w	(a2)+,d1
		mulu	d3,d1
		add.l	d1,d0			; Lage der ersten Zeile, 16.16
		move.w	(a2)+,d1
		mulu	d3,d1			; Zuwachs je Zeile
		tst.w	(a2)+
		beq.s	.ps
		neg.l	d1
.ps		cmp.l	#ModScr,a4
		bne.s	.nf
		move.l	d0,d5			; oberste Bildzeile: Zeiger setzen
		swap	d5
		add.w	d6,d5
		lsr.w	#4,d5
		add.w	d5,d5
		move.l	d2,-(sp)
		moveq	#0,d3
		move.w	d5,d3
		add.l	#BGDATA,d3
		lea	CBG+2(a1),a5
		moveq	#2,d2
.bp		swap	d3
		move.w	d3,(a5)
		swap	d3
		move.w	d3,4(a5)
		addq.l	#8,a5
		add.l	LBgPlane,d3
		dbf	d2,.bp
		move.l	(sp)+,d2
.nf		btst	#2,d2
		bne.s	.band
		bsr.s	.lines
		bra	.seg
.band		swap	d0
		move.w	d0,d3
		neg.w	d3
		and.w	d6,d3
		lsl.w	#4,d3
		add.w	d6,d0
		lsr.w	#4,d0
		add.w	d0,d0
		move.w	d0,d2
		add.w	(a0),d2
		sub.w	d5,d2
		move.w	d2,(a4)
		move.w	(a3),d2
		move.w	d3,2(a1,d2.w)
		add.w	d7,d7
		add.w	d7,a0
		add.w	d7,a3
		move.w	(a0)+,d5
		add.w	d0,d5
		add.w	#FETCH,d5
		move.w	(a3)+,d2
		lea	6(a1,d2.w),a4
		bra	.seg
.done		rts
.lines		move.l	d0,d2
		add.l	d1,d0
		swap	d2
		move.w	d2,d3
		neg.w	d3
		and.w	d6,d3
		lsl.w	#4,d3
		or.w	d4,d3
		add.w	d6,d2
		lsr.w	#4,d2
		add.w	d2,d2
		add.w	(a0)+,d2
		sub.w	d5,d2
		move.w	d2,(a4)
		add.w	d2,d5
		add.w	#FETCH,d5
		move.w	(a3)+,d2
		lea	2(a1,d2.w),a4
		move.w	d3,(a4)
		addq.l	#4,a4
		dbf	d7,.lines
		rts

; Lichtstimmung: Zeilenfarben wandern mit der Kamera von Abend nach Nacht (8 Zeilen je Bild)
UpdatePal:	tst.w	LFlick
		bne.s	Flicker
		move.w	CamX,d0
		mulu	#NPALS,d0
		divu	#CAMMAX+1,d0
		cmp.w	PalSet,d0
		beq.s	.go
		move.w	d0,PalSet
		clr.w	PalPos
.go		move.w	PalPos,d1
		cmp.w	#LINES,d1
		bge.s	.x
		addq.w	#8,PalPos
		move.w	PalSet,d0
		bra	PalRows
.x		rts
; Feuerschein: alle vier Bilder eine etwas andere Helligkeit, sie wandert in Streifen zu 8 Zeilen nach oben
Flicker:	moveq	#3,d0
		and.w	Frame,d0
		bne.s	.k
		bsr	Rnd
		and.w	#3,d0
		move.b	.d(pc,d0.w),d0
		ext.w	d0
		add.w	FlickSet,d0
		bpl.s	.a
		moveq	#1,d0
.a		cmp.w	#NPALS-1,d0
		ble.s	.b
		moveq	#NPALS-2,d0
.b		move.w	d0,FlickSet
.k		subq.w	#8,FlickRow
		bpl.s	.c
		move.w	#LINES-8,FlickRow
.c		move.w	FlickRow,d1
		move.w	FlickSet,d0
		bsr.s	PalRows
		lea	FlameTab,a0		; Flammen: zwei eigene Farben je Zeile, die nach oben zuengeln
		moveq	#31,d0
		and.w	Frame,d0
		add.w	d0,d0
		add.w	d0,d0
		add.w	d0,a0
		lea	RowOfs+66*2,a1
		move.l	CurCop,a2
		moveq	#19,d1
.f		move.w	(a1)+,d0
		move.w	(a0)+,30(a2,d0.w)
		move.w	(a0)+,34(a2,d0.w)
		dbf	d1,.f
		rts
.d		dc.b	-2,-1,1,2
; 8 Zeilen ab d1 auf Stimmung d0 setzen (beide Listen)
PalRows:	mulu	#LINES*14,d0
		move.w	d1,d2
		mulu	#14,d2
		add.l	d2,d0
		move.l	LPals,a0
		add.l	d0,a0
		add.w	d1,d1
		lea	RowOfs,a1
		add.w	d1,a1
		moveq	#7,d2
.r		move.w	(a1)+,d0
		lea	COP1+10,a2
		add.w	d0,a2
		lea	COP2+10,a3
		add.w	d0,a3
v		set	0
		rept	7
		move.w	(a0)+,d0
		move.w	d0,v(a2)
		move.w	d0,v(a3)
v		set	v+4
		endr
		dbf	d2,.r
		rts

; d0 = Palette fuer Figuren (Gegnerart) in beide Listen
SetPfPal:	mulu	#14,d0
		lea	PfPals,a0
		add.w	d0,a0
		move.w	OfsPfPal,d0
		lea	COP1+2,a1
		add.w	d0,a1
		lea	COP2+2,a2
		add.w	d0,a2
		moveq	#6,d1
.c		move.w	(a0),(a1)
		move.w	(a0)+,(a2)
		addq.l	#4,a1
		addq.l	#4,a2
		dbf	d1,.c
		rts

; ---------------------------------------------------------------------------
;  Blitter-Warteschlange
; ---------------------------------------------------------------------------
QKick:		tst.w	QBusy			; laeuft sie noch, holt der Interrupt den Auftrag selbst
		bne.s	.x
		move.w	#$2700,sr
		tst.w	QBusy
		bne.s	.y
		move.w	#1,QBusy
		move.w	#$8040,$9c(a6)
.y		move.w	#$2000,sr
.x		rts

QueueClears:	lea	Queue,a0		; hier ist die Schlange immer leer
		move.l	a0,QHead
		move.l	a0,QTail
		clr.w	Rects
		lea	Dirty,a1
		tst.w	CurBuf
		beq.s	.b
		lea	2+16*8(a1),a1
.b		move.w	(a1),d7
		clr.w	(a1)+
		subq.w	#1,d7
		bmi.s	.x
.l		move.l	#$01000000,(a0)+
		moveq	#-1,d0
		move.l	d0,(a0)+
		clr.l	(a0)+
		clr.l	(a0)+
		clr.l	(a0)+
		move.l	(a1)+,(a0)+
		clr.l	(a0)+
		clr.w	(a0)+
		move.w	2(a1),(a0)+		; Modulo
		move.w	(a1),(a0)+		; Groesse
		addq.l	#4,a1
		dbf	d7,.l
		move.l	a0,QTail
		bsr	QKick
.x		rts

; Objekt in den Figurenpuffer: d0 = x (Pixel), d1 = y (Zeile im Puffer), d2 = Worte, d3 = Zeilen,
; a0 = Daten (Planes zeilenweise verschachtelt), a1 = Maske.  Ueberlappt nichts, genuegt eine reine Kopie.
AddBob:		movem.l	d2-d7/a2-a5,-(sp)
		move.w	d2,a5			; volle Breite
		tst.w	d1			; oben abschneiden
		bpl.s	.t
		add.w	d1,d3
		ble	.out
		neg.w	d1
		move.w	d2,d4
		add.w	d4,d4
		mulu	d1,d4
		add.l	d4,a1
		add.l	d4,a0
		add.l	d4,a0
		add.l	d4,a0
		moveq	#0,d1
.t		move.w	d1,d4
		add.w	d3,d4
		sub.w	#FIGH-2,d4		; unten
		ble.s	.b
		sub.w	d4,d3
		ble	.out
.b		move.w	d0,d5
		and.w	#15,d5			; Verschiebung
		asr.w	#4,d0			; Wortspalte
		moveq	#0,d6			; ALWM
		addq.w	#1,d2
		move.w	d0,d4
		bpl.s	.l
		add.w	d0,d2			; links abschneiden
		ble	.out
		neg.w	d4
		add.w	d4,d4
		add.w	d4,a0
		add.w	d4,a1
		moveq	#0,d0
.l		move.w	d0,d4
		add.w	d2,d4
		sub.w	#20,d4
		ble.s	.r
		sub.w	d4,d2
		ble	.out
		moveq	#-1,d6			; hinausgeschobene Bits duerfen nicht in die naechste Zeile
		lsl.w	d5,d6
.r		; Ueberlappung mit schon gezeichneten Rechtecken?
		lea	Rects,a2
		move.w	(a2)+,d7
		move.w	d0,d4
		add.w	d2,d4			; rechte Spalte
		move.w	d1,a3
		add.w	d3,a3			; untere Zeile
		moveq	#0,d0			; Merker
		bra.s	.on
.ol		movem.w	(a2)+,a4
		cmp.w	a4,d4			; x0
		ble.s	.o6
		movem.w	(a2)+,a4		; x1
		move.w	d4,-(sp)
		sub.w	d2,d4
		cmp.w	a4,d4
		movem.w	(sp)+,d4
		bge.s	.o4
		movem.w	(a2)+,a4		; y0
		cmp.w	a4,a3
		ble.s	.o2
		movem.w	(a2)+,a4		; y1
		cmp.w	a4,d1
		bge.s	.on
		moveq	#1,d0
		bra.s	.on
.o6		addq.l	#2,a2
.o4		addq.l	#2,a2
.o2		addq.l	#2,a2
.on		dbf	d7,.ol
		lea	Rects,a2		; eintragen
		move.w	(a2),d7
		cmp.w	#15,d7
		bge	.out
		addq.w	#1,(a2)+
		lsl.w	#3,d7
		add.w	d7,a2
		move.w	d4,d7
		sub.w	d2,d7
		move.w	d7,(a2)+
		move.w	d4,(a2)+
		move.w	d1,(a2)+
		move.w	a3,(a2)+
		mulu	#ROW3,d1		; Zieladresse
		add.w	d7,d7
		ext.l	d7
		add.l	d7,d1
		add.l	CurPF,d1
		move.w	d3,d4
		mulu	#3*64,d4
		or.w	d2,d4			; BLTSIZE ueber alle drei Planes
		move.w	#SCRROW,d7
		sub.w	d2,d7
		sub.w	d2,d7
		tst.w	NoDirty			; Kopie des vorderen Gegners: DrawFirst raeumt selbst auf
		bne.s	.nodirt
		lea	Dirty,a2
		tst.w	CurBuf
		beq.s	.d
		lea	2+16*8(a2),a2
.d		move.w	(a2),a4
		addq.w	#1,(a2)+
		add.w	a4,a4
		add.w	a4,a4
		add.w	a4,a4
		add.w	a4,a2
		move.l	d1,(a2)+
		move.w	d4,(a2)+
		move.w	d7,(a2)+
.nodirt
		ror.w	#4,d5			; Verschiebung in Bits 12-15
		move.l	QTail,a2
		tst.w	d0
		bne.s	.cookie
		or.w	#$09f0,d5		; --- Kopie A->D, alle Planes in einem Blit
		move.w	d5,(a2)+
		clr.w	(a2)+
		move.w	#$ffff,(a2)+
		move.w	d6,(a2)+
		clr.l	(a2)+
		clr.l	(a2)+
		move.l	a0,(a2)+
		move.l	d1,(a2)+
		clr.l	(a2)+
		move.w	a5,d0
		sub.w	d2,d0
		add.w	d0,d0
		move.w	d0,(a2)+
		move.w	d7,(a2)+
		move.w	d4,(a2)+
		move.l	a2,QTail
		bsr	QKick
		bra.s	.out
.cookie		move.w	d3,d4			; --- mit Maske, je Plane ein Blit
		lsl.w	#6,d4
		or.w	d2,d4
		add.w	#SCRROW*2,d7
		move.w	a5,d0
		sub.w	d2,d0
		add.w	d0,d0			; Modulo der Maske
		move.w	a5,d2
		add.w	d2,d2			; Bytes je Datenzeile
		move.w	d2,d3
		add.w	d3,d3
		add.w	d0,d3			; Modulo der Daten
		ext.l	d2
		move.w	d5,a3
		or.w	#$0fca,d5
		move.w	d6,LwmSave
		moveq	#2,d6
.pl		move.w	d5,(a2)+
		move.w	a3,(a2)+
		move.w	#$ffff,(a2)+
		move.w	LwmSave,(a2)+
		move.l	d1,(a2)+		; C
		move.l	a0,(a2)+		; B
		move.l	a1,(a2)+		; A
		move.l	d1,(a2)+		; D
		move.w	d7,(a2)+
		move.w	d3,(a2)+
		move.w	d0,(a2)+
		move.w	d7,(a2)+
		move.w	d4,(a2)+
		add.l	d2,a0
		add.l	#SCRROW,d1
		dbf	d6,.pl
		move.l	a2,QTail
		bsr	QKick
.out		movem.l	(sp)+,d2-d7/a2-a5
		rts
LwmSave:	dc.w	0

; d0 = Bob-Nummer, d1 = x (Pixel), d2 = Fusszeile (Bild): zeichnen
PutBob:		mulu	#16,d0
		lea	Bobs,a2
		add.w	d0,a2
		move.l	(a2)+,a0
		move.l	(a2)+,a1
		move.w	d1,d0
		move.w	d2,d1
		movem.w	(a2)+,d2-d5
		add.w	d4,d0
		sub.w	d5,d1
		sub.w	#FIGTOP,d1
		bra	AddBob

; ---------------------------------------------------------------------------
DrawAll:	; Pfosten am hinteren Dammrand (Tempo 0,73)
		move.l	LPosts,a3
.post		move.w	(a3)+,d0
		cmp.w	#$8000,d0
		beq.s	.pd
		sub.w	CamX,d0
		muls	#POSTSPD/4,d0
		add.l	d0,d0
		add.l	d0,d0
		swap	d0
		add.w	#168,d0
		move.w	(a3)+,d3
		cmp.w	#-7,d0
		ble.s	.post
		cmp.w	#329,d0
		bge.s	.pd
		move.w	d0,d1
		move.w	d3,d0
		cmp.w	#B_BRAZ0,d0		; Feuerschale: Flamme flackert
		bne.s	.nb
		move.w	Frame,d2
		lsr.w	#2,d2
		add.w	hx,d2
		and.w	#3,d2
		cmp.w	#3,d2
		bne.s	.f3
		moveq	#1,d2
.f3		add.w	d2,d0
.nb		move.w	#151,d2
		move.l	a3,-(sp)
		bsr.s	PutBob
		move.l	(sp)+,a3
		bra.s	.post
.pd		tst.w	Mode
		bne.s	.game
		moveq	#B_LOGO,d0		; Titelbild
		moveq	#18,d1
		moveq	#28,d2
		bsr	PutBob
.game		move.l	LLamps,a3		; Laternen zum Auftanken
		moveq	#0,d4
.lamp		move.w	(a3)+,d1
		bmi.s	.ld
		move.w	LampBits,d0
		btst	d4,d0
		bne.s	.ln
		sub.w	CamX,d1
		add.w	#168,d1
		cmp.w	#8,d1
		ble.s	.ln
		cmp.w	#328,d1
		bge.s	.ln
		moveq	#B_LAMP,d0
		move.w	#FEET,d2
		movem.l	d4/a3,-(sp)
		bsr	PutBob
		movem.l	(sp)+,d4/a3
.ln		addq.w	#1,d4
		bra.s	.lamp
.ld		bsr	DrawFirst
		lea	Enemy2,a4
		bsr	DrawEnemy
		tst.w	SprHide
		bne.s	.nosh		; Schatten nach den Gegnern: so bleibt der vordere Gegner eine reine Kopie
		moveq	#B_SHADOW,d0
		bsr	HeroPos
		move.w	#FEET+1,d2
		bsr	PutBob
.nosh		bsr	DrawBlade
		lea	Sparks,a3
		moveq	#3,d4
.sp		tst.w	(a3)
		beq.s	.sn
		subq.w	#1,(a3)
		move.w	(a3),d0
		lsr.w	#1,d0
		neg.w	d0
		addq.w	#2,d0
		bpl.s	.s1
		moveq	#0,d0
.s1		add.w	#B_SPARK0,d0
		move.w	2(a3),d1
		move.w	4(a3),d2
		movem.l	d4/a3,-(sp)
		bsr	PutBob
		movem.l	(sp)+,d4/a3
.sn		addq.l	#8,a3
		dbf	d4,.sp
		tst.w	MsgT
		beq.s	.nm
		subq.w	#1,MsgT
		move.w	Msg,d0
		moveq	#48,d1
		moveq	#26,d2
		cmp.w	#B_MWIN,d0		; Siegtext neben das erhobene Schwert
		bne.s	.mp
		move.w	#146,d1
.mp		bsr	PutBob
.nm		rts

HeroPos:	move.w	hx,d1			; -> d1 = x im Puffer
		sub.w	CamX,d1
		add.w	#168,d1
		rts
HeroFrame:	move.w	hfr,d0
		mulu	#58,d0
		move.l	LHFrames,a3
		add.w	d0,a3
		rts
DrawBlade:	tst.w	SprHide
		bne.s	.x
		bsr.s	HeroFrame
		lea	10(a3),a3
		bsr	.one
		bsr	.one
.one		movem.w	(a3)+,d2-d5
		move.l	(a3)+,a0
		move.l	(a3)+,a1
		tst.w	d2
		beq.s	.x
		bsr.s	HeroPos
		move.w	d1,d0
		add.w	d4,d0
		move.w	#FEET-FIGTOP,d1
		sub.w	hy,d1
		sub.w	d5,d1
		move.l	a3,-(sp)
		bsr	AddBob
		move.l	(sp)+,a3
.x		rts

; Heldin: 4 gekoppelte Spritepaare. Kopfworte direkt in die Bilddaten schreiben.
SetSprites:	move.l	CurCop,a1
		lea	CSPR+2(a1),a1
		tst.w	SprHide
		beq.s	.on
		moveq	#7,d7
.off		move.w	#NULLSPR>>16,(a1)
		move.w	#NULLSPR&$ffff,4(a1)
		addq.l	#8,a1
		dbf	d7,.off
		rts
.on		bsr.s	HeroFrame
		move.l	(a3)+,a0
		movem.w	(a3)+,d3-d5		; Hoehe, x, y
		bsr	HeroPos
		add.w	d4,d1
		add.w	#$81-1,d1		; HSTART
		move.w	#$2c+FEET,d2
		sub.w	hy,d2
		sub.w	d5,d2			; VSTART
		move.w	d2,d6
		add.w	d3,d6			; VSTOP
		addq.w	#2,d3
		lsl.w	#2,d3			; Bytes je Sprite
		moveq	#3,d7
.pair		move.w	d2,d0
		lsl.w	#8,d0
		move.w	d1,d4
		lsr.w	#1,d4
		move.b	d4,d0			; SPRxPOS
		move.w	d6,d5
		lsl.w	#8,d5
		btst	#8,d2
		beq.s	.v1
		addq.w	#4,d5
.v1		btst	#8,d6
		beq.s	.v2
		addq.w	#2,d5
.v2		btst	#0,d1
		beq.s	.v3
		addq.w	#1,d5
.v3		moveq	#1,d4
.two		move.w	d0,(a0)
		move.w	d5,2(a0)
		move.l	a0,a2
		add.w	d3,a0
		move.l	a2,d2
		swap	d2
		move.w	d2,(a1)
		move.w	a2,4(a1)
		addq.l	#8,a1
		or.w	#$80,d5			; zweites Sprite angekoppelt
		dbf	d4,.two
		add.w	#16,d1
		move.w	d0,d2			; VSTART wiederherstellen
		lsr.w	#8,d2
		dbf	d7,.pair
		rts

; ---------------------------------------------------------------------------
;  Gegnerbilder liegen im Zusatzspeicher; je Gegner zwei Plaetze im Chip-RAM.
;  Das naechste Bild wird haeppchenweise vorausgeladen, die Maske rechnet der Blitter.
; ---------------------------------------------------------------------------
LOADCHUNK	equ	28			; mal 40 Bytes je Bild und Gegner
DrawEnemy:	tst.w	e_type(a4)
		beq.s	.x
		move.w	e_show(a4),d0
		bmi.s	.x
		move.w	e_type(a4),d1
		btst	#0,e_blink+1(a4)
		bne.s	.x
		add.w	d0,d0
		move.w	e_fr(a4,d0.w),d2
		move.l	e_slot(a4),a0
		tst.w	d0
		beq.s	.s
		lea	SLOTSIZE(a0),a0
.s		move.l	e_frames(a4),a3
		mulu	#EFSIZE,d2
		lea	4(a3,d2.w),a3
		move.w	(a3)+,d0
		lea	0(a0,d0.w),a1		; Masken hinter den Daten
		bsr	.band
.band		movem.w	(a3)+,d2-d5		; Worte, Zeilen, x, y
		move.w	d2,d6
		beq.s	.x
		mulu	d3,d6
		add.l	d6,d6			; Bytes je Plane
		move.w	e_x(a4),d0
		sub.w	CamX,d0
		add.w	#168,d0
		add.w	d4,d0
		move.w	#FEET-FIGTOP,d1
		sub.w	d5,d1
		movem.l	a0/a1,-(sp)
		bsr	AddBob
		movem.l	(sp)+,a0/a1
		add.l	d6,a1
		add.l	d6,a0
		add.l	d6,a0
		add.l	d6,a0
.x		rts

; ---------------------------------------------------------------------------
;  Vorderer Gegner: Ueberlappt er nichts, wird er rein kopiert.  Die Kopie ueberschreibt
;  das alte Bild, geloescht werden nur Raender, die sie nicht ueberdeckt.
; ---------------------------------------------------------------------------
DrawFirst:	lea	Enemy1,a4
		lea	DefTab,a2
		tst.w	CurBuf
		beq.s	.b
		lea	16(a2),a2
.b		lea	OldR,a1
		movem.l	(a2),d0-d3
		movem.l	d0-d3,(a1)
		moveq	#0,d0
		moveq	#0,d1
		moveq	#0,d2
		moveq	#0,d3
		movem.l	d0-d3,(a2)
		movem.l	d0-d3,NewR
		tst.w	e_type(a4)
		beq	.full
		move.w	e_show(a4),d0
		bmi	.full
		btst	#0,e_blink+1(a4)
		bne	.full
		add.w	d0,d0
		move.w	e_fr(a4,d0.w),d0
		mulu	#EFSIZE,d0
		move.l	e_frames(a4),a3
		lea	6(a3,d0.w),a3
		lea	NewR,a0
		moveq	#1,d7
.calc		movem.w	(a3)+,d2-d5		; Rechteck jedes Bandes, wie AddBob es beschneidet
		tst.w	d2
		beq.s	.cn
		move.w	e_x(a4),d0
		sub.w	CamX,d0
		add.w	#168,d0
		add.w	d4,d0
		asr.w	#4,d0
		move.w	d0,d1
		add.w	d2,d1
		addq.w	#1,d1
		tst.w	d0
		bpl.s	.c1
		moveq	#0,d0
.c1		cmp.w	#20,d1			; Spalten 0-19 werden angezeigt
		ble.s	.c2
		moveq	#20,d1
.c2		cmp.w	d1,d0
		bge.s	.cn
		move.w	#FEET-FIGTOP,d2
		sub.w	d5,d2
		add.w	d2,d3
		tst.w	d2
		bpl.s	.c3
		moveq	#0,d2
.c3		cmp.w	#FIGH-2,d3
		ble.s	.c4
		move.w	#FIGH-2,d3
.c4		cmp.w	d3,d2
		bge.s	.cn
		movem.w	d0-d3,(a0)
		lea	Rects,a1		; beruehrt er schon Gezeichnetes?
		move.w	(a1)+,d6
		bra.s	.on
.ol		cmp.w	(a1),d1
		ble.s	.o
		cmp.w	2(a1),d0
		bge.s	.o
		cmp.w	4(a1),d3
		ble.s	.o
		cmp.w	6(a1),d2
		blt	.full
.o		addq.l	#8,a1
.on		dbf	d6,.ol
.cn		addq.l	#8,a0
		dbf	d7,.calc
		movem.l	NewR,d0-d3
		movem.l	d0-d3,(a2)
		bsr.s	Strips
		move.w	#1,NoDirty
		bsr	DrawEnemy
		clr.w	NoDirty
		rts
.full		moveq	#0,d0			; alles Alte loeschen, normal zeichnen
		moveq	#0,d1
		moveq	#0,d2
		moveq	#0,d3
		movem.l	d0-d3,NewR
		bsr.s	Strips
		bra	DrawEnemy

; OldR ohne NewR loeschen (je zwei Rechtecke x0,x1,y0,y1 in Worten/Zeilen)
Strips:		lea	OldR,a0
		lea	NewR,a1
		moveq	#1,d7
.l		movem.w	(a0),d0-d3		; oben
		cmp.w	d0,d1
		ble.s	.n
		cmp.w	4(a1),d3
		ble.s	.1
		move.w	4(a1),d3
.1		bsr.s	QClear
		movem.w	(a0),d0-d3		; unten
		cmp.w	6(a1),d2
		bge.s	.2
		move.w	6(a1),d2
.2		bsr.s	QClear
		movem.w	(a0),d0-d3
		cmp.w	4(a1),d2
		bge.s	.3
		move.w	4(a1),d2
.3		cmp.w	6(a1),d3
		ble.s	.4
		move.w	6(a1),d3
.4		movem.w	d0/d1,-(sp)
		cmp.w	(a1),d1			; links
		ble.s	.5
		move.w	(a1),d1
.5		bsr.s	QClear
		movem.w	(sp)+,d0/d1
		cmp.w	2(a1),d0		; rechts
		bge.s	.6
		move.w	2(a1),d0
.6		bsr.s	QClear
.n		addq.l	#8,a0
		addq.l	#8,a1
		dbf	d7,.l
		rts
; Rechteck d0..d1 (Worte), d2..d3 (Zeilen) loeschen, falls nicht leer
QClear:		cmp.w	d0,d1
		ble.s	.x
		cmp.w	d2,d3
		ble.s	.x
		movem.l	d0-d4/a2,-(sp)
		sub.w	d0,d1
		sub.w	d2,d3
		mulu	#ROW3,d2
		add.w	d0,d0
		ext.l	d0
		add.l	d0,d2
		add.l	CurPF,d2
		move.l	QTail,a2
		move.l	#$01000000,(a2)+
		moveq	#-1,d0
		move.l	d0,(a2)+
		clr.l	(a2)+
		clr.l	(a2)+
		clr.l	(a2)+
		move.l	d2,(a2)+
		clr.l	(a2)+
		clr.w	(a2)+
		move.w	#SCRROW,d0
		sub.w	d1,d0
		sub.w	d1,d0
		move.w	d0,(a2)+
		mulu	#3*64,d3
		or.w	d1,d3
		move.w	d3,(a2)+
		move.l	a2,QTail
		bsr	QKick
		movem.l	(sp)+,d0-d4/a2
.x		rts

LoadEnemies:	lea	Enemy1,a4		; je Bild laedt hoechstens einer, abwechselnd zuerst gefragt
		lea	Enemy2,a5
		btst	#0,Frame+1
		beq.s	.o
		exg	a4,a5
.o		clr.w	Loaded
		move.l	a5,-(sp)
		bsr.s	.one
		move.l	(sp)+,a4
.one		tst.w	e_type(a4)
		beq	.x
		move.w	e_show(a4),d0
		bmi.s	.miss
		add.w	d0,d0
		move.w	e_fr(a4,d0.w),d1
		cmp.w	e_want(a4),d1
		bne.s	.miss
		move.w	e_next(a4),d2		; gewuenschtes Bild steht: Nachfolger vorausladen
		cmp.w	d1,d2
		beq	.x
		bra.s	.need
.miss		move.w	e_want(a4),d2
.need		moveq	#1,d3			; Zielplatz = der gerade nicht gezeigte
		tst.w	e_show(a4)
		beq.s	.z
		moveq	#0,d3
.z		move.w	d3,d0
		add.w	d0,d0
		cmp.w	e_fr(a4,d0.w),d2
		bne.s	.load
		cmp.w	e_want(a4),d2		; schon da: umschalten
		bne	.x
		move.w	d3,e_show(a4)
		bra	.x
.load		tst.w	Loaded
		bne	.x
		move.w	#1,Loaded
		cmp.w	e_lfr(a4),d2
		beq.s	.cont
		move.w	d2,e_lfr(a4)		; neu beginnen
		move.w	#-1,e_fr(a4,d0.w)
		clr.w	e_lpos(a4)
.cont		move.l	e_slot(a4),a1
		tst.w	d3
		beq.s	.c1
		lea	SLOTSIZE(a1),a1
.c1		move.l	a1,a5			; Platzanfang
		move.l	e_frames(a4),a3
		mulu	#EFSIZE,d2
		add.w	d2,a3
		move.l	(a3)+,a0
		move.w	(a3)+,d6		; Bytes gesamt
		move.w	d6,d4
		moveq	#0,d7
		move.w	e_lpos(a4),d7
		add.l	d7,a0
		add.l	d7,a1
		sub.w	d7,d6			; Rest
		movem.l	d3/d4/a3-a5,-(sp)
		moveq	#LOADCHUNK-1,d7
		move.w	d6,-(sp)
.cp		movem.l	(a0)+,d0-d5/a2-a5
		movem.l	d0-d5/a2-a5,(a1)
		lea	40(a1),a1
		sub.w	#40,(sp)
		dble	d7,.cp			; Ende, wenn Rest <= 0 oder Haeppchen voll
		move.w	(sp)+,d6
		movem.l	(sp)+,d3/d4/a3-a5
		tst.w	d6
		ble.s	.full
		add.w	#LOADCHUNK*40,e_lpos(a4)
		rts
.full		move.w	d3,d0
		add.w	d0,d0
		move.w	e_lfr(a4),e_fr(a4,d0.w)
		move.w	#-1,e_lfr(a4)
		move.l	QTail,a0
		lea	0(a5,d4.w),a2		; Masken liegen hinter den Daten
		bsr.s	.mask
		bsr.s	.mask
		move.l	a0,QTail
		bsr	QKick
		move.w	e_want(a4),d0
		add.w	d3,d3
		cmp.w	e_fr(a4,d3.w),d0
		bne.s	.x
		lsr.w	#1,d3
		move.w	d3,e_show(a4)		; ab dem naechsten Bild sichtbar
.x		rts
.mask		move.w	(a3)+,d1		; Maske eines Bandes = Plane 0 | 1 | 2
		move.w	(a3)+,d2
		addq.l	#4,a3
		tst.w	d1
		beq.s	.x
		move.l	#$0ffe0000,(a0)+
		moveq	#-1,d0
		move.l	d0,(a0)+
		moveq	#0,d0
		move.w	d1,d0
		add.w	d0,d0			; Bytes je Zeile
		move.l	a5,(a0)+		; C
		add.l	d0,a5
		move.l	a5,(a0)+		; B
		add.l	d0,a5
		move.l	a5,(a0)+		; A
		sub.l	d0,a5
		sub.l	d0,a5
		move.l	a2,(a0)+		; D
		move.w	d0,d5
		add.w	d5,d5
		move.w	d5,(a0)+
		move.w	d5,(a0)+
		move.w	d5,(a0)+
		clr.w	(a0)+
		move.w	d2,d5
		lsl.w	#6,d5
		or.w	d1,d5
		move.w	d5,(a0)+
		mulu	d2,d0			; weiter zum naechsten Band
		add.l	d0,a2
		add.l	d0,a5
		add.l	d0,a5
		add.l	d0,a5
		rts

; ---------------------------------------------------------------------------
;  HUD: steht still, wird nur bei Aenderung von der CPU gezeichnet
; ---------------------------------------------------------------------------
; a0 = Text (0-Ende), d0 = Bytespalte, d1 = Farbe
HudText:	move.l	TxtBase,a1
		add.w	d0,a1
		lea	FontMap,a2
.c		moveq	#0,d0
		move.b	(a0)+,d0
		beq.s	.x
		move.b	0(a2,d0.w),d0
		mulu	#10,d0
		lea	Font8,a3
		add.w	d0,a3
		move.l	a1,a4
		moveq	#9,d2
.y		move.b	(a3)+,d0
v		set	0
		rept	3
		moveq	#0,d3
		btst	#v,d1
		beq.s	*+4
		move.b	d0,d3
		move.b	d3,SCRROW*v(a4)
v		set	v+1
		endr
		lea	ROW3(a4),a4
		dbf	d2,.y
		addq.l	#1,a1
		bra.s	.c
.x		rts
; Balken: d0 = Bytespalte, d1 = Fuellung 0..96, 12 Bytes breit, Zeilen 11-16
HudBar:		lea	HUD+11*ROW3,a1
		add.w	d0,a1
		moveq	#5,d3
.y		moveq	#0,d2
.b		move.w	d1,d0
		sub.w	d2,d0
		ble.s	.e
		cmp.w	#8,d0
		bge.s	.f
		move.b	BarTab(pc,d0.w),d0
		bra.s	.p
.f		moveq	#-1,d0
		bra.s	.p
.e		moveq	#0,d0
.p		tst.w	d3			; oberste/unterste Zeile: Rand
		beq.s	.edge
		cmp.w	#5,d3
		beq.s	.edge
		move.b	d0,(a1)			; gefuellt 5 (rot), oben 4 (gold); leer 6 (dunkelrot)
		cmp.w	#4,d3
		bne.s	.m
		clr.b	(a1)
.m		move.b	#-1,SCRROW*2(a1)
		not.b	d0
		move.b	d0,SCRROW(a1)
		bra.s	.n
.edge		move.b	#-1,(a1)
		clr.b	SCRROW(a1)
		clr.b	SCRROW*2(a1)
.n		addq.l	#1,a1
		addq.w	#8,d2
		cmp.w	#96,d2
		bne.s	.b
		lea	ROW3-12(a1),a1
		dbf	d3,.y
		rts
BarTab:		dc.b	0,$80,$c0,$e0,$f0,$f8,$fc,$fe
ClearHud:	lea	HUD,a0
		move.w	#HUDH*ROW3/4-1,d0
.c		clr.l	(a0)+
		dbf	d0,.c
		moveq	#-1,d0
		move.l	d0,HudHp
		move.l	d0,HudScore
		move.w	d0,HudEn
		rts
DrawHud:	tst.w	Mode
		beq	.x
		move.w	hhp,d1
		cmp.w	HudHp,d1
		beq.s	.n1
		move.w	d1,HudHp
		moveq	#3,d0
		bsr	HudBar
		rts				; hoechstens eine Aenderung je Bild
.n1		move.w	Lives,d1
		cmp.w	HudLives,d1
		beq.s	.n2
		move.w	d1,HudLives
		add.b	#'0',d1
		lea	LiveTxt+7,a0
		move.b	d1,(a0)
		lea	LiveTxt,a0
		moveq	#3,d0
		moveq	#4,d1
		bra	HudText
.n2		move.w	Score,d1
		cmp.w	HudScore,d1
		beq.s	.n3
		move.w	d1,HudScore
		lea	ScoreTxt+5,a0
		moveq	#0,d0
		move.w	d1,d0
		moveq	#4,d2
.dg		divu	#10,d0
		swap	d0
		add.b	#'0',d0
		move.b	d0,-(a0)
		clr.w	d0
		swap	d0
		dbf	d2,.dg
		moveq	#19,d0
		moveq	#3,d1
		bra	HudText
.n3		move.l	LastEn,d0		; Gegneranzeige rechts
		beq.s	.x
		move.l	d0,a4
		move.w	e_type(a4),d0
		cmp.w	HudEn,d0
		beq.s	.n4
		move.w	d0,HudEn
		move.w	#-1,HudEhp
		mulu	#12,d0
		lea	EnNames,a0
		add.w	d0,a0
		moveq	#29,d0
		moveq	#7,d1
		bra	HudText
.n4		move.w	e_hp(a4),d1
		bpl.s	.n5
		moveq	#0,d1
.n5		cmp.w	HudEhp,d1
		beq.s	.x
		move.w	d1,HudEhp
		mulu	#96,d1
		divu	e_hpmax(a4),d1
		moveq	#28,d0
		bra	HudBar
.x		rts
ScoreTxt:	dc.b	'00000',0
LiveTxt:	dc.b	'JORUN *3',0
EnNames:	dc.b	'           ',0,'STRANDDIEB ',0,'SCHERENMANN',0,'ANKERMANN  ',0
		dc.b	'NACHTWACHE ',0,'HARPUNIER  ',0,'BURGWACHE  ',0,'GLUTF',$dc,'RST  ',0
		even
