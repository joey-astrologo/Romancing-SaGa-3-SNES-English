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

.ORG $db70
; C2:CDDE. The MP message shares the ending at FD:9A5E. Require
; selector zero (WP) and the measured nine-cell solo bubble.
Gain:
    jsl $feaada
    php
    rep #$20
    pha
    lda.b $aa
    cmp.w #$9a5e
    bne EndGain
    lda.b $7e
    cmp.w #$0d16
    bne EndGain
    lda.b $80
    cmp.w #9
    bne EndGain
    sep #$20
    lda.b $ac
    cmp.b #$fd
    bne EndGain
    lda.b $3d
    bne EndGain
    rep #$20
    phx
    ldx.w #238
GainLoop:
    lda.l $ef5f00,x
    sta.l $7e9ce0,x
    lda.l $ef5c0a,x
    sta.l $7e9ee0,x
    dex
    dex
    bpl GainLoop
    plx
EndGain:
    rep #$20
    pla
    plp
    rtl

.ORG $dc20
; Linked at DC20, copied to EF:DE20. All branches are relative.
; The formatter at C2:CF11 already rendered the amount. Guard its
; digit count, resulting width, coordinates and regular award text.
Gold:
    php
    rep #$20
    pha
    lda.b $aa
    cmp.w #$9aa4
    bne Original
    sep #$20
    lda.b $ac
    cmp.b #$fd
    bne Original
    lda.b $1a
    beq Original
    cmp.b #6
    bcs Original
    clc
    adc.b #10
    cmp.b $80
    bne Original
    lda.b $1a
    asl a
    clc
    adc.b #5
    cmp.b $7e
    bne Original
    lda.b $7f
    cmp.b #4
    beq Digits
Original:
    rep #$20
    pla
    plp
    jml $feaada
; Table locations are offsets from $8A00. The Japanese suffix and the
; last digit can share a tile. Keep its top and bottom halves on the stack.
Digits:
    rep #$20
    phx
    phy
    lda.b $1a
    and.w #$ff
    tax
    lda.l $efdef7,x
    and.w #$ff
    tax
    ldy.w #8
Keep:
    lda.l $7e8a00,x
    pha
    lda.l $7e8c00,x
    pha
    inx
    inx
    dey
    bne Keep
    phx
    sep #$20
    lda.b $1e
    pha
    ; Limit temporary drawing to the first 11 bytes, or nine complete
    ; glyphs. Drawing all ten pushes the four-digit case into another
    ; frame. Restore both the mode and original count immediately.
    and.b #$ef
    sta.b $1e
    lda.b $4b
    pha
    lda.b #11
    sta.b $4b
    jsl $feaada
    pla
    sta.b $4b
    pla
    sta.b $1e
    rep #$20
    plx
    ldy.w #8
Recover:
    dex
    dex
    pla
    sta.l $7e8c00,x
    pla
    sta.l $7e8a00,x
    dey
    bne Recover
    txa
    clc
    ; Place the 80-pixel label on the tile following the saved digit.
    ; MVN advances Y by 160. The lower strip begins 512 bytes below.
    adc.w #$8a10
    tay
    phb
    ldx.w #$a660
    lda.w #159
    .db $54,$7e,$d6
    tya
    clc
    adc.w #$0160
    tay
    ldx.w #$ef5f
    lda.w #159
    .db $54,$7e,$fe
    plb
    tya
    tax
    lda.w #$5500
    ldy.w #64
; Restore 64 pixels of checkerboard on each half of the row.
Clear:
    sta.l $7e0000,x
    sta.l $7dfe00,x
    inx
    inx
    eor.w #$ff00
    dey
    bne Clear
    ply
    plx
    pla
    plp
    rtl
.ORG $dcf8
    .db $50,$60,$80,$a0,$c0

.ORG $de70
; C2:CEE6. Match the ordinary item message, Dragon Scale slot DC,
; and observed five-cell panel. Each strip includes the left border.
Item:
    jsl $feaada
    php
    rep #$20
    pha
    lda.b $aa
    cmp.w #$9a72
    bne EndItem
    lda.b $7e
    cmp.w #$0604
    bne EndItem
    lda.b $80
    cmp.w #5
    bne EndItem
    sep #$20
    lda.b $ac
    cmp.b #$fd
    bne EndItem
    lda.b $46
    cmp.b #$dc
    bne EndItem
    rep #$20
    phx
    ldx.w #174
ItemLoop:
    lda.l $e3f94c,x
    sta.l $7e8a30,x
    lda.l $eff84b,x
    sta.l $7e8c30,x
    lda.l $fafccd,x
    sta.l $7e8e30,x
    lda.l $d9ef40,x
    sta.l $7e9030,x
    dex
    dex
    bpl ItemLoop
    plx
EndItem:
    rep #$20
    pla
    plp
    rtl
