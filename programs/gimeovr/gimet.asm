; gimet.asm - GIMESCAN quick GIME detection by the timer period   (C) 2026 Luc Dion
; Same method as the PINBALL FANTASIES stereo loader (HWCHK, tools/loader_scr.asm) :
; timer N = 1 on HS (TINS=0), free-running reload ; count the expiries over 96 lines.
; A 1987 GIME reloads every N+1 = 2 lines (~48), a 1986 GIME every N+2 = 3 lines (~32).
; Does not depend on the start phase (V0.3-V0.4 timed one start : ~1 scan in 4 gave the other GIME).
; 8 measurements, counts at $3804..$380B (one byte each), RES = last one. GO.BAS takes the majority.
        org     $3800
        bra     start
RES     fdb     0               ; $3802 : count (last measurement)
TAB     rmb     8               ; $3804 : the 8 counts
start   pshs    cc,a,b,x,y
        orcc    #$50
        lda     $FF01           ; PIA0 CA1 = HS : no IRQ
        pshs    a
        anda    #$FE
        sta     $FF01
        ldy     #TAB
one     bsr     meas
        tfr     x,d
        stb     ,y+
        stx     RES
        cmpy    #TAB+8
        bne     one
        puls    a
        sta     $FF01
        puls    cc,a,b,x,y,pc
meas    lda     #$FC            ; BASIC $CC + IEN + FEN (flags readable in $FF92)
        sta     $FF90
        clr     $FF91           ; TINS = 0 : timer on HS
        lda     #$20
        sta     $FF92           ; TMR only
        ldb     #1
        stb     $FF95
        clr     $FF94           ; N = 1, timer running
        lda     $FF92
        lda     $FF00
        ldx     #0
        ldb     #96
hg1     lda     $FF01
        bpl     hg2
        lda     $FF00           ; one line : clear the HS flag
        decb
        beq     hg3
hg2     lda     $FF92           ; timer expiry (read = clear)
        bita    #$20
        beq     hg1
        leax    1,x
        bra     hg1
hg3     clr     $FF92
        clr     $FF95
        clr     $FF94
        lda     $FF92
        lda     #$CC
        sta     $FF90
        rts
