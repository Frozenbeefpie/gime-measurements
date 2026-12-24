;================================================================ end of the picture
        lda     #@DEF8@
        sta     >$FFB8
        lda     #@BRD@
        sta     >$FF9A
        clr     >$FF9F
        clr     >$FF92
        clr     >$FF94
        clr     >$FF95
        lda     >$FF92
        sta     >$FFD9
        lda     #$1E
        sta     >$FF99
; keyboard : released, pressed, released (no echo to BASIC)
        clr     >$FF02
        lda     >$FF00
        anda    #$7F
        ldb     kph
        beq     k1
        cmpb    #1
        beq     k2
        cmpa    #$7F
        lbne    fr
        bra     fin
k1      cmpa    #$7F
        lbne    fr
        inc     kph
        lbra    fr
k2      cmpa    #$7F
        lbeq    fr
        inc     kph
        lbra    fr
;---------------------------------------------------------------- back to BASIC (WIDTH 32)
fin     lda     sa3
        sta     >$FFA3
        ldx     #spal
        ldy     #$FFB0
fp1     lda     ,x+
        sta     ,y+
        cmpy    #$FFC0
        blo     fp1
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
        puls    cc,a,b,dp,x,y,u,pc
;---------------------------------------------------------------- picture : U = data, A = 1st block
; per row : $FD k = previous row k more times ; else RLE tokens making 160 bytes
; (n < $80 : n+1 literals ; $80..$FC : n-$80+3 x next byte) ; $FF = end
unrle   ldx     #WIN
unrlx   sta     blk
        sta     >$FFA3
ur0     lda     ,u
        cmpa    #$FF
        beq     urx
        cmpa    #$FD
        bne     ur1
        leau    1,u
        ldb     ,u+
urr     pshs    b
        bsr     cprow
        puls    b
        decb
        bne     urr
        bra     ur0
ur1     ldy     #rowbuf
ur2     ldb     ,u+
        bitb    #$80
        bne     urp
        incb
url     lda     ,u+
        sta     ,y+
        decb
        bne     url
        bra     ur3
urp     andb    #$7F
        addb    #3
        lda     ,u+
urq     sta     ,y+
        decb
        bne     urq
ur3     cmpy    #rowbuf+160
        blo     ur2
        bsr     cprow
        bra     ur0
urx     rts
cprow   ldy     #rowbuf
cp1     lda     ,y+
        sta     ,x+
        cmpx    #WIN+$2000
        bne     cp2
        inc     blk
        lda     blk
        sta     >$FFA3
        ldx     #WIN
cp2     cmpy    #rowbuf+160
        blo     cp1
        rts
rowbuf  rmb     160
savsp   rmb     2
s01     rmb     1
s03     rmb     1
s21     rmb     1
s23     rmb     1
sa3     rmb     1
kph     rmb     1
blk     rmb     1
spal    rmb     16
