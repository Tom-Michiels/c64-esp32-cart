; A program that minds its own business: sums a table over and over while
; interrupts and the screen (bad lines) run. Any disturbance by the
; cartridge shows as a wrong sum or a wrong pass count.
        * = $c000
        lda #0
        sta $c1f0               ; passes done
        sta $c1f1
loop    lda #0
        sta $fb
        sta $fc
        ldx #0
-       txa
        eor #$5a
        sta $c200,x             ; a write in every round
        clc
        adc $fb
        sta $fb
        bcc +
        inc $fc
+       inx
        bne -
        lda $fb
        cmp #$80                ; the sum of (x eor $5a) for x = 0..255 is $7F80
        bne bad
        lda $fc
        cmp #$7f
        bne bad
        inc $c1f0
        bne loop
        inc $c1f1
        jmp loop
bad     lda #$ee
        sta $c1ff
        jmp bad
