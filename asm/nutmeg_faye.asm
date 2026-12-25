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
.ORG $a5b0
    ; Only 1200 arrives from 5E:A547. Keep both arrival clocks intact.
    cmp.b #$fd
    bne Native
    ldy.b $7e
    cpy.w #$190b
    bne Third
    jmp Primary
Primary:
    jml $ffece0
Third:
    nop
    nop
    nop
    nop
    jmp $6c20
Native:
    jml $ffecc0
