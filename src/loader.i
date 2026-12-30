; ---------------------------------------------------------------------------
; Hardware-Trackloader (kein trackdisk.device, laeuft ohne Betriebssystem)
;   a0 = Ziel, d2 = erster Track (Zylinder*2+Kopf), d3 = Laenge in Bytes
;   a6 = $dff000.  MFM-Puffer liegt bei MFMBUF im Chip-RAM.
; ---------------------------------------------------------------------------
MFMBUF		equ	$1000
MFMWORDS	equ	6656

LoadTracks:
		movem.l	d0-d7/a0-a5,-(sp)
		lea	$bfd100,a5
		move.b	#$7f,(a5)		; Motor an, nichts selektiert
		nop
		move.b	#$77,(a5)		; DF0 selektieren -> Motor-Latch
		move.w	#1200,d0		; max. ca. 600 ms auf READY warten
.rdy		btst	#5,$bfe001
		beq.s	.ready
		moveq	#7,d1
		bsr	WaitLines
		dbf	d0,.rdy
.ready		bset	#1,(a5)			; Richtung: nach aussen
.home		btst	#4,$bfe001		; Spur 0 erreicht?
		beq.s	.home0
		bsr	Step
		bra.s	.home
.home0		bclr	#1,(a5)			; ab jetzt nach innen
		move.w	#300,d1
		bsr	WaitLines
		moveq	#0,d7			; aktueller Zylinder
.track		move.w	d2,d0
		lsr.w	#1,d0
.seek		cmp.w	d0,d7
		beq.s	.there
		bsr	Step
		addq.w	#1,d7
		bra.s	.seek
.there		bset	#2,(a5)			; Kopf 0 = SIDE high
		btst	#0,d2
		beq.s	.side
		bclr	#2,(a5)
.side		move.w	#240,d1			; Kopf beruhigen (15 ms)
		bsr	WaitLines
.retry		move.w	#$8210,$96(a6)
		move.w	#$7f00,$9e(a6)
		move.w	#$9500,$9e(a6)		; MFM, WORDSYNC, FAST
		move.w	#$4489,$7e(a6)
		lea	MFMBUF,a1
		move.w	#$4489,(a1)+		; kuenstlicher Sync vorweg
		move.l	a1,$20(a6)
		move.w	#$4000,$24(a6)
		move.w	#2,$9c(a6)
		move.w	#$8000|MFMWORDS,$24(a6)
		move.w	#$8000|MFMWORDS,$24(a6)
.dma		btst	#1,$1f(a6)
		beq.s	.dma
		move.w	#$4000,$24(a6)
		subq.l	#2,a1
		lea	MFMBUF+MFMWORDS*2,a4
		moveq	#0,d6			; Maske gelesener Sektoren
		move.l	#$55555555,d5
.find		cmp.l	a4,a1
		bcc	.check
		cmp.w	#$4489,(a1)+
		bne.s	.find
.skip		cmp.w	#$4489,(a1)
		bne.s	.head
		addq.l	#2,a1
		bra.s	.skip
.head		movem.l	(a1),d0/d1
		and.l	d5,d0
		and.l	d5,d1
		add.l	d0,d0
		or.l	d1,d0			; $FF Track Sektor Rest
		move.l	d0,d1
		swap	d1
		cmp.b	d2,d1
		bne.s	.find
		lsr.w	#8,d0			; Sektornummer
		cmp.w	#10,d0
		bhi.s	.find
		lea	56+1024(a1),a2
		cmp.l	a4,a2
		bhi	.check			; Sektor abgeschnitten
		movem.l	48(a1),d1/d4		; Daten-Pruefsumme
		and.l	d5,d1
		and.l	d5,d4
		add.l	d1,d1
		or.l	d4,d1
		lea	56(a1),a1
		lea	512(a1),a2
		move.w	d0,-(sp)
		moveq	#0,d4
		move.w	d0,d4
		lsl.l	#8,d4
		add.l	d4,d4
		cmp.l	d3,d4			; hinter dem Dateiende -> nur zaehlen
		bcc.s	.past
		lea	0(a0,d4.l),a3
		movem.l	d2/d3,-(sp)
		moveq	#127,d3
.dec		move.l	(a1)+,d0
		move.l	(a2)+,d4
		eor.l	d0,d1
		eor.l	d4,d1
		and.l	d5,d0
		and.l	d5,d4
		add.l	d0,d0
		or.l	d4,d0
		move.l	d0,(a3)+
		dbf	d3,.dec
		movem.l	(sp)+,d2/d3
		move.l	a2,a1
		and.l	d5,d1			; Summe muss 0 ergeben
		beq.s	.good
		addq.l	#2,sp
		bra	.find
.past		lea	1024(a1),a1
.good		move.w	(sp)+,d0
		bset	d0,d6
		bra	.find
.check		cmp.w	#$7ff,d6
		bne	.retry
		lea	5632(a0),a0
		addq.w	#1,d2
		PROGRESS
		sub.l	#5632,d3
		bgt	.track
		move.b	#$ff,(a5)		; Motor aus
		bclr	#3,(a5)
		nop
		bset	#3,(a5)
		movem.l	(sp)+,d0-d7/a0-a5
		rts

Step:		bclr	#0,(a5)
		nop
		nop
		bset	#0,(a5)
		moveq	#55,d1			; 3,5 ms
WaitLines:	move.l	d2,-(sp)		; d1 Rasterzeilen warten
.w		move.b	$6(a6),d2
.v		cmp.b	$6(a6),d2
		beq.s	.v
		dbf	d1,.w
		move.l	(sp)+,d2
		rts
