; Boot menu proof: an 8 KB cartridge image the ESP32 puts into the ROM memory.
; The KERNAL finds "CBM80" and starts it. It moves a stub into RAM, because
; the cartridge is switched off underneath it.
        * = $8000
        .word cold              ; cold start
        .word cold              ; warm start
        .byte $c3,$c2,$cd,$38,$30       ; "CBM80"
cold    sei
        ldx #stubend-stub-1
-       lda stub,x
        sta $c000,x
        dex
        bpl -
        jmp $c000
stub    .logical $c000
        lda #$01                ; "switch the cartridge off"
        sta $de00               ; trap: the ESP32 releases /EXROM while the CPU is halted
        jsr $fda3               ; the normal start-up, now with BASIC back in place
        jsr $fd50
        jsr $fd15
        jsr $ff5b
        cli
        jsr $e453
        jsr $e3bf
        jsr $e422               ; banner, NEW
        ldx #$fb
        txs
        lda #$02                ; "load the chosen program"
        sta $de00               ; trap: the ESP32 writes it to $0801 and sets the end pointer
        jsr $a659               ; CLR, text pointer to the start
        jmp $a7ae               ; RUN
        .here
stubend
