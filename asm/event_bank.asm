; Extend the marker dispatcher in the temporary ExHiROM image only.
; The fallback is shared by unrecognized banks and misses from known banks.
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
.ORG $5800
    lda.b $7a
    cmp.b #$42
    bne Fallback
    rep #$20
    lda.b $8d
    cmp.w #16
    bcs Miss
    lda.b $78
    dec a
    bmi Miss
    phx
    lsr a
    lsr a
    lsr a
    tax
    sep #$20
    lda.l $414000,x
    ; The normal dispatcher's miss jumps back to our entry. Finish
    ; the bit test locally and route misses straight to the pilot.
    pha
    rep #$20
    lda.b $78
    dec a
    and.w #7
    tax
    sep #$20
    pla
    and.l $edfe6c,x
    plx
    ; PLX sets N/Z so refresh them for the accumulator.
    cmp.b #0
    beq Fallback
    rep #$20
    jml $fa5c1c
Miss:
    sep #$20
Fallback:
    jml $fa5b10
