; Every way a 6510 program can store to the cartridge's I/O area.
; Results are read back into $C100.. after the firmware has switched the
; traps off (it does so when it sees a write to $DE3F).
        * = $c000
        sei
        lda #$11
        sta $de00               ; 1  STA abs
        ldx #2
        lda #$22
        sta $de00,x             ; 2  STA abs,X      -> $DE02
        ldy #3
        lda #$33
        sta $de00,y             ; 3  STA abs,Y      -> $DE03
        lda #<$de00
        sta $fb
        lda #>$de00
        sta $fc
        ldy #4
        lda #$44
        sta ($fb),y             ; 4  STA (zp),Y     -> $DE04
        lda #$50
        sta $de05
        inc $de05               ; 5  INC abs        -> $51
        ldx #$66
        stx $de06               ; 6  STX abs
        ldy #$77
        sty $de07               ; 7  STY abs
        lda #$88
        sta $df08               ; 8  STA abs, other page
        ldx #1
        lda #$99
        sta $df08,x             ; 9  STA abs,X      -> $DF09
        ldx #$0a
        lda #$aa
        sta $deff,x             ; 10 STA abs,X across the page boundary -> $DF09+... = $DF09? no: $DEFF+$0A = $DF09
        lda #$bb
        sta $de0b
        asl $de0b               ; 11 ASL abs        -> $76
        ldx #0
        lda #$cc
        sta $de0c,x             ; 12 STA abs,X with X = 0
        lda #$ee
        sta $de3f               ; end marker: firmware switches traps off
        nop
        nop
        nop
        nop
        ldx #$0f
-       lda $de00,x
        sta $c100,x
        dex
        bpl -
        lda $df08
        sta $c110
        lda $df09
        sta $c111
        lda #$a5
        sta $c1ff
        cli
        rts
