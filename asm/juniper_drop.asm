; Reached from D8:DE9B after the native reward routine and panel guards.
; M=8, X=16. Keep the original Dragon Scale and Fish Scale loops.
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
.ORG $2000
    cmp.b #$db
    bne CheckStone
    jml $d8de9f
CheckStone:
    cmp.b #$05
    bne Finish
    rep #$20
    phx
    ldx.w #174
Copy:
    lda.l $e3f94c,x
    sta.l $7e8a30,x
    lda.l $eff84b,x
    sta.l $7e8c30,x
    lda.l $452040,x
    sta.l $7e8e30,x
    lda.l $4520f0,x
    sta.l $7e9030,x
    dex
    dex
    bpl Copy
    plx
Finish:
    jml $d8deeb
