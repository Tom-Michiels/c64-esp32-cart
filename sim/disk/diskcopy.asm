; Disk archiving proof (use case 10): copy every block of a 1541 disk to the
; cartridge. The drive stays on the C64's serial port; this program asks it
; for one block at a time with the drive's own block-read command (U1),
; collects the 256 bytes, and hands them over at the sync point.
;
; Hand-over block at $C000: state (1 = block ready, 2 = finished), track,
; sector, the drive's status number. Data at $C100.
;
; CART = 1: built for the real cartridge, which is told by a write to $DE00.
; Otherwise the emulator stand-in stops the program at SYNC_ADDR.
            .weak
CART        = 0
            .endweak
CTRL        = $c000
BUF         = $c100
SYNC_ADDR   = $0a00
track       = $fb
sector      = $fc
tmp         = $fd

SETLFS = $ffba
SETNAM = $ffbd
OPEN   = $ffc0
CLOSE  = $ffc3
CHKIN  = $ffc6
CHKOUT = $ffc9
CLRCHN = $ffcc
CHRIN  = $ffcf
CHROUT = $ffd2

            * = $0801
            .word (+), 2026
            .null $9e, format("%d", start)
+           .word 0

start
            .if !CART
            lda #0              ; emulator stand-in only: it attaches some time after the
            sta CTRL+4          ; program starts, so wait until it says it is there. (The
            lda #$a5            ; real cartridge cannot miss a sync: the write to $DE00
            sta CTRL+5          ; halts the processor.)
-           lda CTRL+4
            cmp #$5a
            bne -
            .endif
            lda #15             ; command channel: OPEN 15,8,15
            ldx #8
            ldy #15
            jsr SETLFS
            lda #0
            jsr SETNAM
            jsr OPEN
            lda #2              ; a buffer in the drive: OPEN 2,8,2,"#"
            ldx #8
            ldy #2
            jsr SETLFS
            lda #1
            ldx #<hash
            ldy #>hash
            jsr SETNAM
            jsr OPEN
            lda #1
            sta track
            lda #0
            sta sector

block       ldx #15             ; "U1 2 0 track sector": read that block into the buffer
            jsr CHKOUT
            ldy #0
-           lda cmd,y
            beq +
            jsr CHROUT
            iny
            bne -
+           lda track
            jsr dec2
            lda #$20
            jsr CHROUT
            lda sector
            jsr dec2
            lda #13
            jsr CHROUT
            jsr CLRCHN

            ldx #15             ; the drive's answer, "00, OK,00,00": keep the number
            jsr CHKIN
            jsr CHRIN
            and #$0f
            asl a
            sta tmp
            asl a
            asl a
            clc
            adc tmp
            sta tmp
            jsr CHRIN
            and #$0f
            clc
            adc tmp
            sta CTRL+3
-           jsr CHRIN
            cmp #13
            bne -
            jsr CLRCHN

            ldx #2              ; the 256 bytes of the block
            jsr CHKIN
            ldy #0
-           jsr CHRIN
            sta BUF,y
            iny
            bne -
            jsr CLRCHN

            lda track
            sta CTRL+1
            lda sector
            sta CTRL+2
            lda #1
            sta CTRL
            jsr sync            ; the cartridge takes the block

            inc sector
            lda track           ; sectors on this track: 21, 19, 18 or 17
            ldx #21
            cmp #18
            bcc +
            ldx #19
            cmp #25
            bcc +
            ldx #18
            cmp #31
            bcc +
            ldx #17
+           cpx sector
            beq +
            jmp block
+           lda #0
            sta sector
            inc track
            lda track
            cmp #36
            beq +
            jmp block
+

            lda #2
            jsr CLOSE
            lda #15
            jsr CLOSE
            lda #2
            sta CTRL
            jsr sync
            rts

dec2        ldx #$2f            ; print A as two decimal digits
            sec
-           inx
            sbc #10
            bcs -
            adc #$3a
            pha
            txa
            jsr CHROUT
            pla
            jmp CHROUT

cmd         .byte $55,$31,$20,$32,$20,$30,$20,0     ; "U1 2 0 "
hash        .byte $23                               ; "#"

            .cerror * > SYNC_ADDR, "code overlaps the sync point"
            * = SYNC_ADDR
sync
            .if CART
            sta $de00           ; trap: the cartridge reads the block while the processor is halted
            .endif
            rts
