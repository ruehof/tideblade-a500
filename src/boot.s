; Bootblock: sucht Fast-/Slow-RAM, schaltet das Betriebssystem ab, laedt das Hauptprogramm.
PROGRESS	macro
		move.w	d2,$180(a6)
		endm
		org	0
Boot:		dc.b	'DOS',0
		dc.l	0
		dc.l	880
		move.l	4.w,a6
		move.l	322(a6),a0		; ExecBase->MemList
.mem		move.l	(a0),d0
		beq.s	.nomem
		btst	#2,15(a0)		; MEMF_FAST (auch $C00000)
		beq.s	.next
		move.l	20(a0),d1
		clr.w	d1
		move.l	24(a0),d2
		sub.l	d1,d2
		cmp.l	#$7f000,d2
		bge.s	.found
.next		move.l	d0,a0
		bra.s	.mem
.nomem		move.w	#$f00,$dff180		; roter Schirm: keine 512 KB Zusatzspeicher
		bra.s	.nomem
.found		move.l	d1,a4			; Basis
		lea	Super(pc),a5
		jsr	-30(a6)			; Supervisor()
Super:		move.w	#$2700,sr
		lea	$dff000,a6
		move.w	#$7fff,d0
		move.w	d0,$9a(a6)
		move.w	d0,$9c(a6)
		move.w	d0,$96(a6)
		move.w	#0,$180(a6)
		move.l	a4,a1
		add.l	#$7f000,a1
		move.l	a1,sp
		move.l	a4,a1
		add.l	#$70000,a1
		lea	Boot(pc),a0
		move.l	a1,a2
		move.w	#255,d0
.copy		move.l	(a0)+,(a1)+
		dbf	d0,.copy
		jmp	Go-Boot(a2)
Go:		move.l	a4,a0
		moveq	#1,d2
		move.l	#MAINLEN,d3
		bsr	LoadTracks
		jmp	(a4)
		include	"src/loader.i"
