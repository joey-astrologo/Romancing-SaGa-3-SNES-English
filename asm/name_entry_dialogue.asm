; Enter with A8 and X/Y16 during stock glyph preparation.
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
.ORG $9900
    lda.b $7a
    cmp.b #$7e
    bne Normal
    rep #$20
    lda.b $78
    cmp.w #$d56e
    bcc Other
    cmp.w #$d576
    bcs Other
    ; Match only the active name prefix, including the edited glyph.
    ldx.w #0
    sep #$20
    ldy.w #0
Compare:
    lda.w $d56d,x
    cmp.w $f300,x
    bne Normal
    cmp.b #$e6
    bcc Next
    iny
Next:
    inx
    rep #$20
    txa
    clc
    adc.w #$d56d
    cmp.b $78
    sep #$20
    bcc Compare
    cpy.w #0
    beq Normal
    rep #$20
    lda.b $8d
    clc
    adc.w #$0050
    cmp.w #$0100
    bcs Other
    asl a
    tax
    lda.l $c52b00,x
    beq Other
    sec
    sbc.w #$0900
    tax
    ldy.w #0
    sep #$20
    jmp Custom
Other:
    sep #$20
Normal:
    ldx.b $90
    ldy.w #0
    jml $ff2006
Custom:
