; Tastatur (CIA), Joystick Port 2, Zufall
Keyboard:	tst.b	KeyAck
		beq.s	.n
		clr.b	KeyAck
		and.b	#$bf,$bfee01		; Handshake beenden
.n		btst	#3,$bfed01
		beq.s	.no
		moveq	#0,d0
		move.b	$bfec01,d0
		or.b	#$40,$bfee01
		move.b	#1,KeyAck
		not.b	d0
		ror.b	#1,d0
		lea	Keys,a0
		moveq	#0,d1
		move.b	d0,d1
		and.w	#$7f,d1
		tst.b	d0
		smi	d2			; losgelassen?
		not.b	d2
		move.b	d2,0(a0,d1.w)
		beq.s	.no
		move.b	d1,LastKey
		cmp.b	#$13,d1
		bne.s	.no
		eor.w	#1,PerfMode
.no		rts

ReadInput:	move.w	Joy,JoyOld
		move.w	$c(a6),d0
		bsr	JoyDir
		btst	#7,$bfe001
		bne.s	.nf
		bset	#B_A,d1
.nf		lea	Keys,a0
		lea	KeyMap0,a1
		bsr	KeyBits
		lea	KeyMap1,a1
		bsr	KeyBits
		move.w	d1,Joy
		rts
JoyDir:		moveq	#0,d1
		btst	#1,d0
		beq.s	.nr
		bset	#B_RIGHT,d1
.nr		btst	#9,d0
		beq.s	.nl
		bset	#B_LEFT,d1
.nl		move.w	d0,d3
		add.w	d3,d3
		eor.w	d0,d3
		btst	#1,d3
		beq.s	.nd
		bset	#B_DOWN,d1
.nd		btst	#9,d3
		beq.s	.nu
		bset	#B_UP,d1
.nu		rts
KeyBits:	moveq	#0,d3
.k		moveq	#0,d0
		move.b	(a1)+,d0
		bmi.s	.e
		tst.b	0(a0,d0.w)
		beq.s	.n
		bset	d3,d1
.n		addq.w	#1,d3
		bra.s	.k
.e		rts
KeyMap0:	dc.b	$11,$21,$20,$22,$23,-1		; W S A D  F
KeyMap1:	dc.b	$4c,$4d,$4f,$4e,$40,-1		; Cursortasten, Leertaste
		even
Rnd:		move.l	Seed,d0			; -> d0.w Zufall
		move.l	d0,d1
		lsl.l	#5,d0
		eor.l	d0,d1
		move.l	d1,d0
		swap	d0
		lsr.w	#1,d0
		eor.w	d0,d1
		move.l	d1,d0
		lsl.l	#7,d0
		add.l	#$3c6ef35f,d0
		eor.l	d1,d0
		move.l	d0,Seed
		swap	d0
		rts

