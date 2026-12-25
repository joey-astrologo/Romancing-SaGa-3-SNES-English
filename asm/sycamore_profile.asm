; The C04 reader runs in its own bank with the native local call
; addresses preserved. No code in the field or Inventory reader is edited.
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
.ORG $fa00
Pair:
    jsr $f8ec
    php
    rep #$20
    lda.w $3fd6,y
    cmp.w #$2000
    beq Blank
    clc
    adc.w #$0296
    sta.w $3fd6,y
    inc a
    inc a
    sta.w $3fd8,y
Blank:
    lda.w $3fda,y
    clc
    adc.w #$02be
    sta.w $3fda,y
    inc a
    inc a
    sta.w $3fdc,y
    plp
    rts

.ORG $fa40
HP:
    jsr $f8ec
    php
    rep #$20
    lda.w #$2000
    sta.w $3fd2,y
    sta.w $3fd4,y
    lda.w #$22e8
    bra Two
Life:
    jsr $f8ec
    php
    rep #$20
    lda.w #$22f0
    bra Two
LifeMax:
    jsr $f8ec
    php
    rep #$20
    lda.w #$22f8
    bra Two
Weapon:
    jsr $f8ec
    php
    rep #$20
    lda.w #$2000
    sta.w $3fd2,y
    sta.w $3fd4,y
    lda.w #$2300
    bra Two
WeaponMax:
    jsr $f8ec
    php
    rep #$20
    lda.w #$2000
    sta.w $3fda,y
    sta.w $3fdc,y
    dey
    dey
    dey
    dey
    lda.w #$2308
    jsr WritePair
    iny
    iny
    iny
    iny
    plp
    rts
Two:
    jsr WritePair
    plp
    rts
WritePair:
    sta.w $3fd6,y
    inc a
    inc a
    sta.w $3fd8,y
    inc a
    inc a
    sta.w $3fda,y
    inc a
    inc a
    sta.w $3fdc,y
    rts
.ORG $fac0
Spell:
    jsr $f8ec
    php
    rep #$20
    lda.w #$2310
    sta.w $3fda,y
    inc a
    inc a
    sta.w $3fdc,y
    plp
    rts
.ORG $fae0
SpellMax:
    jsr $f8ec
    php
    rep #$20
    lda.w #$2314
    sta.w $3fd2,y
    inc a
    inc a
    sta.w $3fd4,y
    lda.w #$2000
    sta.w $3fda,y
    sta.w $3fdc,y
    plp
    rts

.ORG $fb00
Atlas:
    php
    phx
    phy
    phb
    rep #$20
    ; Clear temporary HP masks and render both weapon point values
    ; using the existing Equipment routines.
    ldx.w #126
Clear:
    stz.w $2ca8,x
    dex
    dex
    bpl Clear
    lda.w $f016
    ldx.w #0
    jsl $e15dc1
    jsl $ea4bbb
    ; Preserve the masks at the end of the extended question packet.
    ldx.w #$2ca8
    ldy.w #$3428
    lda.w #127
    .db $54,$7e,$7e
    ldx.w #$2ea8
    ldy.w #$35a8
    lda.w #255
    .db $54,$7e,$7e
    ; HP and LP beside the portrait, then the shared 19-cell figure set.
    jsl $5c3180
    ldx.w #$b6c0
    ldy.w #$2f68
    lda.w #1215
    .db $54,$7e,$5d
    ldx.w #$3840
    ldy.w #$34a8
    lda.w #255
    .db $54,$7e,$5c
    ldx.w #$3940
    lda.w $f01c
    beq ZeroMP
    ldx.w #$39c0
ZeroMP:
    ldy.w #$36a8
    lda.w #127
    .db $54,$7e,$5c
    lda.w #$0c00
    sta.w $2b26
    plb
    ply
    plx
    plp
    rtl
