; GIMEPROBE M44 V0.2 (GIMEOVR) - horizontal overscan: 320 -> 256 -> 320 on every line   (C) 2026 Luc Dion
; Idea: John Kowalski (Sock Master). Recipe for the 1987 (256-byte rows, 28 bytes a line): gime-die project.
; Timing: our own GIMERIB photos (M40). $FF99 goes narrow after the narrow end and back after the wide end,
; so the picture never ends; the next line gets no picture start and the byte counter runs on.
; POKE &H3803,screen (1-6) : EXEC &H3800    or EXEC &H380C = measure the frame length (table TAB)
; $3804 phase  $3805 first line  $3806 width (0 = 4 cycles, 1 = 8)  $3807 lines  $3808 picture (0-3)
; Write cycle, counted from the end of SYNC on FS, write included = first line x 114 + phase (as GIMERIB: 4597 + 115 i)
STACK   equ     $55F0
WIN     equ     $6000
NAR     equ     $1A             ; 192 lines, 128 bytes, 16 colours
WID     equ     $1E             ; 192 lines, 160 bytes, 16 colours
OVER    equ     94              ; fixed cycles between SYNC and the end of the first write (see fr)
        org     $3800
        lbra    main
SHO     fcb     0               ; $3803 measure: 0 = table and phase sweeps, 1 = table only
PHA     fcb     80              ; $3804
FST     fcb     43              ; $3805
WSE     fcb     0               ; $3806
NLI     fcb     0               ; $3807
PIC     fcb     0               ; $3808 0 card straight, 1 card turned, 2 bars, 3 row colours
        fcb     0,0,0
        lbra    meas            ; $380C
        fdb     TAB             ; $380F
        fcc     "GIMEPROBE M44 V0.2"

main    lbsr    enter
        lbsr    draw
        lbsr    video
        lda     #$FF
        sta     kpr             ; a key held at the start is ignored
f1      lbsr    delay
        lbsr    frame
        lbsr    keys
        tst     quit
        beq     f1
        lbra    leave

;---------------------------------------------------------- DLYV = first line x 114 + phase - OVER
delay   lda     FST
        ldb     #114
        mul
        addb    PHA
        adca    #0
        subd    #OVER
        std     dlyv
        rts
;---------------------------------------------------------- one frame with NLI open lines
frame   lda     NLI
        lbeq    fr0
        clra
        ldb     NLI
        std     nl2
        lda     >$FF02
        sync
        lda     >$FF02          ; 5
        ldd     dlyv            ; 6
        lsra                    ; 2     delay of D cycles: bits 0-2 with LBCS (5, or 6 if taken)
        rorb                    ; 2
        lbcs    d1              ; 5
d1      lsra                    ; 2
        rorb                    ; 2
        lbcs    d2              ; 5
d2      lbcs    d3              ; 5
d3      lsra                    ; 2
        rorb                    ; 2
        lbcs    d4              ; 5
d4      lbcs    d5              ; 5
d5      lbcs    d6              ; 5
d6      lbcs    d7              ; 5
d7      tfr     d,x             ; 6
d8      leax    -1,x            ; 5     8 cycles a turn
        bne     d8              ; 3
        ldu     #$FF99          ; 3
        ldy     nl2             ; 7
        ldd     #NAR*256+WID    ; 3
        tst     WSE             ; 7
        bne     l8              ; 3
        brn     l4              ; 3
l4      sta     ,u              ; 4   -> 94 cycles with the write
        stb     ,u              ; 4     wide again, 4 cycles later
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4
        lbrn    l4              ; 95
        brn     l4              ; 3
        leay    -1,y            ; 5
        bne     l4              ; 3   -> 114 cycles
        rts
l8      brn     l8              ; 3     same time as the BRN of the other way
l8a     sta     ,u              ; 4
        nop                     ; 2
        nop                     ; 2
        stb     ,u              ; 4     wide again, 8 cycles later
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8
        lbrn    l8              ; 85
        brn     l8              ; 3
        brn     l8              ; 3
        brn     l8              ; 3
        leay    -1,y            ; 5
        bne     l8a             ; 3   -> 114 cycles
        rts
fr0     lda     >$FF02
        sync
        lda     >$FF02
        rts
;---------------------------------------------------------- keys, once per press
; LEFT/RIGHT phase, UP/DOWN first line, W width, SPACE ENTER BREAK = menu
keys    ldx     #ktab
        clr     kno
k1      lda     ,x+             ; column mask
        beq     k3              ; end: nothing pressed
        sta     >$FF02
        inc     kno
        ldb     ,x+
        brn     k1
        lda     >$FF00
        coma
        pshs    b
        anda    ,s+
        beq     k1
        ldb     kno
        bra     k4
k3      clrb
k4      clr     >$FF02
        cmpb    kpr
        beq     k9
        stb     kpr
        decb
        bmi     k9
        beq     kle
        decb
        beq     kri
        decb
        beq     kup
        decb
        beq     kdo
        decb
        beq     kw
        inc     quit
k9      rts
kle     lda     PHA
        beq     k9
        dec     PHA
        rts
kri     lda     PHA
        cmpa    #113
        bhs     k9
        inc     PHA
        rts
kup     lda     FST
        cmpa    #26
        bls     k9
        dec     FST
        rts
kdo     lda     FST
        cmpa    #160
        bhs     k9
        inc     FST
        rts
kw      lda     WSE
        eora    #1
        sta     WSE
        rts
ktab    fcb     $DF,$08,$BF,$08,$F7,$08,$EF,$08,$7F,$04,$7F,$08,$FE,$40,$FB,$40,0
;---------------------------------------------------------- frame length, normal start, no photo
; TAB: 10 words, lines 0 1 2 4 8 16 32 64 128 191 with the given phase and width,
; then 114 words (phase 0-113, 8 lines, 4 cycles) and 114 words (same, 8 cycles). Word = turns of 20 cycles
meas    lbsr    enter
        lda     #3
        sta     PIC
        lbsr    draw
        lbsr    video
        lda     #43
        sta     FST
        ldx     #TAB
        stx     tp
        ldx     #mtab
        stx     mp
m1      ldx     mp
        lda     ,x+
        stx     mp
        cmpa    #$FF
        beq     m2
        sta     NLI
        bsr     onem
        bra     m1
m2      tst     SHO
        lbne    leave
        lda     PHA
        ldb     WSE
        std     svp
        lda     #8
        sta     NLI
        clr     WSE
m3      clr     PHA
m4      bsr     onem
        inc     PHA
        lda     PHA
        cmpa    #114
        blo     m4
        inc     WSE
        lda     WSE
        cmpa    #2
        blo     m3
        ldd     svp
        sta     PHA
        stb     WSE
        lbra    leave
mtab    fcb     0,1,2,4,8,16,32,64,128,191,$FF
onem    lbsr    delay
        lbsr    frame
        ldx     #0              ; 3
o1      lda     >$FF03          ; 5     next FS
        bmi     o2              ; 3
        leax    1,x             ; 5
        cmpx    #$4000          ; 4
        blo     o1              ; 3   -> 20 cycles
o2      ldu     tp
        stx     ,u++
        stu     tp
        rts
;---------------------------------------------------------- machine state
enter   puls    x
        pshs    cc,dp,y,u
        sts     savsp
        orcc    #$50
        lds     #STACK
        pshs    x
        clra
        tfr     a,dp
        lda     >$FF01
        sta     s01
        anda    #$FE
        sta     >$FF01
        lda     >$FF03
        sta     s03
        ora     #$01
        sta     >$FF03
        lda     >$FF21
        sta     s21
        anda    #$FE
        sta     >$FF21
        lda     >$FF23
        sta     s23
        anda    #$FE
        sta     >$FF23
        lda     >$FFA3
        anda    #$3F
        sta     sa3
        clr     quit
        sta     >$FFD9          ; 1.79 MHz
        rts
video   ldx     #pal
        ldy     #$FFB0
v1      lda     ,x+
        sta     ,y+
        cmpy    #$FFC0
        bne     v1
        clr     >$FF9A          ; black border
        lda     #$6C
        sta     >$FF90
        ldd     #$8000+WID      ; graphics, 1 line per row
        std     >$FF98
        clr     >$FF9C
        lda     #$C0            ; $60000
        sta     >$FF9D
        clr     >$FF9E
        lda     #$80            ; 256-byte rows
        sta     >$FF9F
        lbra    fr0
leave   clr     >$FF02
        lda     sa3             ; back to BASIC (SECB WIDTH 32)
        sta     >$FFA3
        lda     #$CC
        sta     >$FF90
        clr     >$FF92
        clr     >$FF93
        clr     >$FF98
        clr     >$FF99
        clr     >$FF9A
        clr     >$FF9B
        lda     #$0F
        sta     >$FF9C
        lda     #$E0
        sta     >$FF9D
        clr     >$FF9E
        clr     >$FF9F
        lda     s01
        sta     >$FF01
        lda     s03
        sta     >$FF03
        lda     s21
        sta     >$FF21
        lda     s23
        sta     >$FF23
        lda     >$FF00
        lda     >$FF02
        sta     >$FFD8
        lds     savsp
        puls    cc,dp,y,u,pc
;---------------------------------------------------------- picture: 192 rows of 256 bytes at $60000
draw    clr     row
        ldu     #CARD
dr1     lda     row
        lsra
        lsra
        lsra
        lsra
        lsra
        adda    #$30
        sta     >$FFA3
        lda     row
        anda    #31
        adda    #WIN/256
        clrb
        tfr     d,y             ; Y = this row
        lda     PIC
        cmpa    #2
        beq     bars
        bhi     rows
        lbsr    unpack
        ldx     #ROWB
        lda     PIC             ; first byte: 250, or 250 - 28 x row
        beq     dr3
        lda     row
        ldb     #28
        mul
        negb
        addb    #250
        bra     dr4
dr3     ldb     #250
dr4     stb     low
        tfr     y,d
        ldb     low
        tfr     d,y
        ldb     #181
        stb     cnt
dr5     lda     ,x+
        sta     ,y
        tfr     y,d             ; next byte, same page
        incb
        tfr     d,y
        dec     cnt
        bne     dr5
        ldb     #75             ; the rest is black
        stb     cnt
dr6     clr     ,y
        tfr     y,d
        incb
        tfr     d,y
        dec     cnt
        bne     dr6
        bra     drn
bars    clrb                    ; 8 bars of 32 bytes, the same in every row
ba1     tfr     b,a
        lsra
        lsra
        lsra
        lsra
        lsra
        pshs    b
        ldb     #$11
        mul
        stb     ,y+
        puls    b
        incb
        bne     ba1
        bra     drn
rows    lda     row             ; one colour per row
        anda    #7
        ldb     #$11
        mul
        clra
ro1     stb     ,y+
        deca
        bne     ro1
drn     inc     row
        lda     row
        cmpa    #192
        lblo    dr1
        lda     sa3
        sta     >$FFA3
        rts
; one row of the card into ROWB: template 0/1, then (offset, length, bytes) or (offset, length+128... run, byte), $FF = end
unpack  pshs    y
        ldy     #TPL0
        lda     ,u+
        beq     u1
        ldy     #TPL1
u1      ldx     #ROWB
        ldb     #181
u2      lda     ,y+
        sta     ,x+
        decb
        bne     u2
u3      ldb     ,u+
        cmpb    #$FF
        beq     u9
        ldx     #ROWB
        abx
        ldb     ,u+             ; length; 0 = run: length and byte follow
        beq     u5
u4      lda     ,u+
        sta     ,x+
        decb
        bne     u4
        bra     u3
u5      ldb     ,u+
        lda     ,u+
u6      sta     ,x+
        decb
        bne     u6
        bra     u3
u9      puls    y,pc
pal     fcb     0,9,18,27,36,45,54,63,7,56,14,21,28,35,42,49
dlyv    rmb     2
nl2     rmb     2
savsp   rmb     2
svp     rmb     2
tp      rmb     2
mp      rmb     2
s01     rmb     1
s03     rmb     1
s21     rmb     1
s23     rmb     1
sa3     rmb     1
quit    rmb     1
kpr     rmb     1
kno     rmb     1
row     rmb     1
cnt     rmb     1
low     rmb     1
ROWB    rmb     181
TAB     rmb     476
        include "card.inc"
        if      *>STACK-$80
        error   "program too long"
        endif
        end
