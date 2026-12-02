; Memory expansion proof: the register block of a 17xx RAM expansion at $DF00.
; Stash three pages into the expansion, wipe them, fetch them back elsewhere.
        * = $c000
        ldx #0
-       txa
        eor #$a5
        sta $2000,x
        txa
        eor #$3c
        sta $2100,x
        txa
        eor #$c3
        sta $2200,x
        inx
        bne -
        ldx #6
-       lda stash,x
        sta $df02,x             ; indexed stores into the register block
        dex
        bpl -
        lda #$90                ; execute now: C64 -> expansion
        sta $df01
        ldx #0
        txa
-       sta $2000,x
        sta $2100,x
        sta $2200,x
        inx
        bne -
        ldx #6
-       lda fetch,x
        sta $df02,x
        dex
        bpl -
        lda #$91                ; execute now: expansion -> C64
        sta $df01
        lda $df00               ; status: bit 6 = block done
        sta $c1f8
        lda $df07               ; length register after the transfer: 1
        sta $c1f9
        ldx #0
-       txa
        eor #$a5
        cmp $3000,x
        bne bad
        txa
        eor #$3c
        cmp $3100,x
        bne bad
        txa
        eor #$c3
        cmp $3200,x
        bne bad
        inx
        bne -
        lda #$a5
        sta $c1ff
        rts
bad     lda #$ee
        sta $c1ff
        rts
stash   .byte $00,$20, $45,$23,$01, $00,$03     ; C64 $2000, expansion $012345, $0300 bytes
fetch   .byte $00,$30, $45,$23,$01, $00,$03     ; C64 $3000
