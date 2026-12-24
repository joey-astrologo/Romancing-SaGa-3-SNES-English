; Experimental bank 42 only. All other fallback traffic goes to the original reader.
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
.ORG $5700
    lda.w $d51b
    cmp.b #$4a
    bne Original
    lda.w $d51c
    cmp.b #8
    bne Original
    lda.b $7a
    cmp.b #$42
    beq Script
    cmp.b #$7e
    bne Original
    lda.b $77
    cmp.b #1
    bne Original
    lda.w $d51f
    cmp.b #$42
    bne Original
    lda.w $d51e
    bra Check
Script:
    lda.b $79
Check:
    cmp.b #$50
    bcc Original
    cmp.b #$57
    bcs Original
    jml $425b10
Original:
    jml $fa5b10
