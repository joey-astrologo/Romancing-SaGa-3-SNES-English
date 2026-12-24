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
.ORG $a88c
; C2:CD9E. Draw the native second half first. Limit the replacement to
; the measured eight-cell HP bubble at the solo victory position.
    jsl $feaada
    php
    rep #$20
    pha
    lda.b $aa
    cmp.w #$9a5e
    bne Done
    lda.b $7e
    cmp.w #$0d15
    bne Done
    lda.b $80
    cmp.w #8
    bne Done
    lda.b $ac
    and.w #$00ff
    cmp.w #$fd
    bne Done
    phx
    ldx.w #206
Common:
    lda.l $ef5f10,x
    sta.l $7e9ce0,x
    lda.l $ef5c1a,x
    sta.l $7e9ee0,x
    dex
    dex
    bpl Common
    ldx.w #30
Initial:
    lda.l $efdfc0,x
    sta.l $7e9cf0,x
    lda.l $efdfe0,x
    sta.l $7e9ef0,x
    dex
    dex
    bpl Initial
    plx
Done:
    pla
    plp
    rtl
