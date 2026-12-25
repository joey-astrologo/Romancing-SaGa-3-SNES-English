; Keep the 26-cell reader and all original wait calls. Replace only the
; glyph staging bytes for the first ten occupied cells of objective zero.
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
.ORG $E000
    lda.b #$fd
    sta.b $77
    phk
    pea.w After-1
    pea.w $2e7e
    jml $c5de2d
After:
    php
    rep #$20
    pha
    lda.b $75
    cmp.w #$4c40
    bne Native
    lda.b $0e
    beq Native
    phx
    phy
    phb
    ldx.w #$e100
    ldy.w #$2b28
    lda.w #639
    .db $54,$7e,$5d
    plb
    ply
    plx
Native:
    pla
    plp
    rtl
