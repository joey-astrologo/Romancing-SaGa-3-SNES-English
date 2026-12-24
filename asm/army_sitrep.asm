; Report transfer only. Return to the stock advance instruction without
; touching the registers, random generator, input state or condition flags.
.MEMORYMAP
    DEFAULTSLOT 0
    SLOTSIZE $10000
    SLOT 0 $0000
.ENDME
.ROMBANKMAP
    BANKSTOTAL 1
    BANKSIZE $10000
    BANKS 1
.ENDRO
.BANK 0 SLOT 0
.ORG $3880
.IFDEF Manual
.REPT 11
    nop
.ENDR
.ENDIF
.REPT 2
    nop
.ENDR
    jml $c01c7a
