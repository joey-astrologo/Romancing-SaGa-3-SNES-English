; Japanese Rev 1, JSL from C0:1B86. A and indexes are 16-bit.
; Use the native stack for both search bounds. No extra direct-page storage.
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
    lda.w #Count
    pha
    lda.w #0
    pha
Search:
    lda $01,s
    cmp $03,s
    bcs Done
    clc
    adc $03,s
    lsr a
    pha
    ; X = 7 * midpoint. Each row is ID, start, bank, exclusive end.
    asl a
    asl a
    asl a
    sec
    sbc $01,s
    tax
    lda.b $8d
    cmp.l Entries,x
    beq Match
    bcc Lower
    pla
    inc a
    sta $01,s
    bra Search
Lower:
    pla
    sta $03,s
    bra Search
Match:
    pla
    lda.l Entries+2,x
    sta.b $78
    lda.l Entries+5,x
    sta.b $7b
    sep #$20
    lda.l Entries+4,x
    sta.b $7a
    rep #$20
Done:
    pla
    pla
    plx
    pla
    plp
    sep #$20
    rtl
