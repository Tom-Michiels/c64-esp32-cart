; Cartridge image proof: a bank-switched cartridge of the "Magic Desk" kind.
; Bank register at $DE00: bits 0-5 = bank, bit 7 = cartridge off.
; The same code is in every bank; it runs from RAM.
        * = $8000
        .word cold
        .word cold
        .byte $c3,$c2,$cd,$38,$30       ; "CBM80"
cold    sei
        ldx #0
-       lda code,x
        sta $c000,x
        inx
        bne -
        jmp $c000
code    .logical $c000
        ldy #0
bank    tya
        sta $de00               ; select bank Y
        lda $9000               ; each bank has its own byte here ...
        sta $c100,y
        ldx #0
        txa
sum     clc
        adc $9100,x             ; ... and its own 256 bytes here
        inx
        bne sum
        sta $c110,y
        iny
        cpy #4
        bne bank
        ldx #0                  ; indexed store: the form rev C lost
        lda #1
        sta $de00,x
        lda $9000
        sta $c120
        lda #$00                ; indirect indexed store
        sta $fb
        lda #$de
        sta $fc
        ldy #0
        lda #2
        sta ($fb),y
        lda $9000
        sta $c121
        lda $de00               ; reading the register must not switch banks
        lda $9000
        sta $c122
        lda #$80                ; cartridge off: RAM shows through
        sta $de00
        lda $9000
        sta $c123
        lda #$a5
        sta $c1ff
done    jmp done
        .here
