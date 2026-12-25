; The existing inn reader has checked bank, depth, event, limit and buffer size.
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
.ORG $ec00
    lda.w $d51d
    cmp.w #$307a
    beq Price
    cmp.w #PluralCount
    beq Count
    cmp.w #SingularCount
    beq Count
.ifdef Personal
    cmp.w #SoloCount
    beq PersonalCount
    cmp.w #SoloPluralCount
    beq PersonalCount
.endif
Fallback:
    jml $5de675

Count:
    lda.w #PluralCount
    sta.w $d51d
    ldx.w #$e900
    jml $5de62f

Price:
    ; Wait until the last digit before choosing a continuation. A price of
    ; one means an exact, single $23 $01 glyph in the original buffer.
    lda.b $78
    cmp.b $7b
    bne Continue
    lda.b $7b
    cmp.w #$d56f
    bne ManyDigits
    lda.w $d56d
    cmp.w #$0123
    bne ManyDigits
.ifdef Personal
    lda.w $ef11
    cmp.w #$0123
    bne One
    lda.w #Solo
    bra Use
One:
.endif
    lda.w #Singular
    bra Use
ManyDigits:
.ifdef Personal
    lda.w $ef11
    cmp.w #$0123
    bne Many
    lda.w #SoloPlural
    bra Use
Many:
.endif
    lda.w #Plural
Use:
    sta.w $d51d
Continue:
    jml $5de62f

.ifdef Personal
PersonalCount:
    lda.b $7b
    cmp.w #$d56f
    bne Fallback
    lda.w $d56d
    cmp.w #$0123
    bne Fallback
    lda.w #SoloTail
    sta.w $d51d
    ldy.w #0
Copy:
    tyx
    lda.l $5aed00,x
    sta.w $d33f,y
    iny
    iny
    cpy.w #64
    bne Copy
    jml $fa5cac
.endif
