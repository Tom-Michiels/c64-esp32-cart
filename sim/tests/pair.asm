; Two register writes right after each other, then one behind a few
; instructions, repeated. Counts in $C1F0. The firmware must see them all.
        * = $c000
        sei
        ldy #0
-       tya
        sta $de00
        sta $de01               ; four cycles after the first
        nop
        nop
        sta $de02
        iny
        cpy #50
        bne -
        lda #$ee
        sta $de3f
        lda #$a5
        sta $c1ff
        cli
        rts
