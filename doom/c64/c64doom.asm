; c64doom.asm - C64 side of the Doom DMA cartridge link (64tass syntax)
;
; The C64 does not copy any data. The cartridge (or, in the emulator, the
; host process through the VICE binary monitor) writes straight into RAM.
; This program only:
;   - sets up multicolour bitmap mode
;   - once per frame (raster IRQ): flips the display buffer if a new frame
;     is ready, copies the SID shadow registers to the SID, scans keyboard
;     and joysticks into the input block
;   - on a CIA #2 timer NMI (~7.8 kHz): plays the next sample from the ring
;
; Keep the addresses below in sync with host/cart/c64mem.h

CTRL        = $c000
frame_ready = CTRL+0    ; cart: 1 = buffer in buf_select is complete
buf_select  = CTRL+1    ; cart: 0 = buffer A (bank 0), 1 = buffer B (bank 1)
frame_count = CTRL+2    ; c64 : incremented every raster IRQ
buf_shown   = CTRL+3    ; c64 : buffer currently displayed
smp_write   = CTRL+4    ; cart: sample ring write index
smp_read    = CTRL+5    ; c64 : sample ring read index (the cartridge moves it on too, while it holds the bus)
sid_shadow  = CTRL+$10  ; cart: 24 bytes -> $d400-$d417
joy2        = CTRL+$30  ; c64 : joystick port 2 (active low)
joy1        = CTRL+$31  ; c64 : joystick port 1 (active low)
keymatrix   = CTRL+$32  ; c64 : 8 bytes, one per keyboard column (active low)
smp_ring    = $c100     ; cart: 256 bytes, written straight to $d418

SYNC_ADDR   = $0a00     ; fixed address the emulator backend breaks on
            .weak
CART        = 0         ; 1 (64tass -D CART=1): built for the real cartridge, which
            .endweak    ; is told about the sync point by a write to $DE00
IRQ_LINE    = 251       ; first line of the bottom border
NMI_PERIOD  = 126       ; cycles = 2 PAL raster lines -> 7819 Hz

            * = $0801
            .word (+), 2026
            .null $9e, format("%d", start)
+           .word 0

start       sei
            lda #$35            ; RAM everywhere, I/O visible, no ROMs
            sta $01
            lda #$7f
            sta $dc0d           ; no CIA interrupts
            sta $dd0d
            lda $dc0d
            lda $dd0d

            ldx #0              ; clear control block and sample ring
            txa
-           sta CTRL,x
            sta smp_ring,x
            inx
            bne -
            lda #$ff
            sta joy2
            sta joy1

            ldx #$18            ; silence the SID, volume 15
            lda #0
-           sta $d400,x
            dex
            bpl -
            lda #$0f
            sta $d418

            lda #$ff            ; keyboard: port A out, port B in
            sta $dc02
            lda #$00
            sta $dc03

            lda #0
            sta $d020
            sta $d021
            lda #$2b            ; bitmap mode, 25 rows, screen off until
            sta $d011           ; the first frame has arrived
            lda #$18            ; multicolour, 40 columns
            sta $d016
            lda #$18            ; screen at +$0400, bitmap at +$2000
            sta $d018
            lda $dd00
            and #$fc
            ora #$03            ; VIC bank 0
            sta $dd00

            lda #<irq
            sta $fffe
            lda #>irq
            sta $ffff
            lda #<nmi
            sta $fffa
            lda #>nmi
            sta $fffb

            lda #IRQ_LINE
            sta $d012
            lda #$01
            sta $d01a           ; raster IRQ on
            sta $d019

            lda #<(NMI_PERIOD-1)
            sta $dd04
            lda #>(NMI_PERIOD-1)
            sta $dd05
            lda #$81
            sta $dd0d           ; timer A NMI on
            lda #$11
            sta $dd0e           ; start, continuous
            cli
-           jmp -

bankval     .byte $03, $02      ; $dd00 bits for bank 0 / bank 1

; ---------------------------------------------------------------- raster IRQ
irq         pha
            txa
            pha
            tya
            pha
            lda #$ff
            sta $d019

            lda frame_ready
            beq +
            lda buf_select
            and #1
            tax
            stx buf_shown
            lda $dd00
            and #$fc
            ora bankval,x
            sta $dd00
            lda #$3b            ; screen on
            sta $d011
            lda #0
            sta frame_ready
+
            ldx #23             ; SID shadow -> SID (not $d418, the NMI owns it)
-           lda sid_shadow,x
            sta $d400,x
            dex
            bpl -

            ldx #7              ; keyboard matrix, one column at a time
            lda #$7f
-           sta $dc00
            pha
            lda $dc01
            sta keymatrix,x
            pla
            sec
            ror a
            dex
            bpl -
            lda #$ff            ; all columns released: read joysticks
            sta $dc00
            lda $dc00
            sta joy2
            lda $dc01
            sta joy1

            inc frame_count
            jmp sync

; ----------------------------------------------------------------- sample NMI
nmi         pha
            txa
            pha
            lda $dd0d
            ldx smp_read
            cpx smp_write
            beq +               ; ring empty: hold the last level
            lda smp_ring,x
            sta $d418
            inc smp_read
+           pla
            tax
            pla
            rti

            .cerror * > SYNC_ADDR, "code overlaps the sync point"

; The frame's bookkeeping is done here and the border has just begun: this
; is the moment the cartridge takes the bus. The emulator backend puts its
; breakpoint on this address.
            * = SYNC_ADDR
sync
            .if CART
            sta $de00           ; trap: the cartridge has the bus until it lets go
            .endif
            pla
            tay
            pla
            tax
            pla
            rti
