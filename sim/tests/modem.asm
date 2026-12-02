; Modem proof: a terminal program's view of a SwiftLink-type serial chip at $DE00.
; Sends five bytes by polling, receives five through the interrupt (NMI).
        * = $c000
        lda #<nmi
        sta $0318
        lda #>nmi
        sta $0319
        lda #0
        sta $c1f0               ; bytes received
        lda #$09                ; command register: receiver on
        sta $de02
        ldx #0
send    lda $de01               ; status
        and #$10                ; transmit register empty?
        beq send
        lda text,x
        sta $de00
        inx
        cpx #5
        bne send
wait    lda $c1f0
        cmp #5
        bne wait
        lda #$a5
        sta $c1ff
        rts
nmi     pha
        txa
        pha
        lda $de01               ; reading the status clears the interrupt
        and #$08                ; a byte received?
        beq +
        lda $de00
        ldx $c1f0
        sta $c200,x
        inc $c1f0
+       pla
        tax
        pla
        rti
text    .byte $48,$45,$4c,$4c,$4f       ; "HELLO"
