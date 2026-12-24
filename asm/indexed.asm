; Event directory grouped by the upper nine ID bits. The index points to
; the first row that could match. The final group clamps to the last row.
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
.ORG Origin
    sta.b $7b
    php
    pha
    phx
    cld
    lda.b $8d
    lsr a
    lsr a
    lsr a
    tax
    lda.l FirstRow,x
    and.w #$00ff
    pha
    asl a
    asl a
    asl a
    sec
    sbc $01,s
    tax
    pla
Search:
    lda.b $8d
    cmp.l Entries,x
    beq Match
    bcc Done
    txa
    clc
    adc.w #7
    tax
    cpx.w #Count*7
    bcc Search
    bra Done
Match:
    lda.l Entries+2,x
    sta.b $78
    lda.l Entries+5,x
    sta.b $7b
    sep #$20
    lda.l Entries+4,x
    sta.b $7a
    rep #$20
Done:
    plx
    pla
    plp
    sep #$20
    rtl
