; Proportional Latin compositor for the room and opening pilots, Japanese Rev 1.
; Entry via JML from FF:1FF7, after the game has fetched a block marker.
; A is 8-bit, X/Y 16-bit. DBR points to WRAM. All branches are local.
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
 .IFDEF NameStart
 .IFDEF Combined
.ORG Combined
 .ELSE
.ORG $5880
 .ENDIF
    ; The game has already expanded 4A 02. Only replace the display of
    ; the complete default name under this particular saved script cursor.
    lda.b $7a
    cmp.b #$7e
    bne Main
    lda.b $77
    cmp.b #2
    bne Main
    lda.w $d524
    cmp.b #$fc
    bne Main
    rep #$20
    lda.w $d51b
    cmp.w #$0846
    bne Other
    lda.w $d522
    cmp.w #NameResume
    bne Other
    lda.b $7b
    cmp.w #$d56f
    bne Other
    lda.w $d56d
    cmp.w #$a88c
    bne Other
    lda.b $78
    cmp.w #$d56e
    beq FirstHalf
    cmp.w #$d56f
    bne Other
    ldx.w #64
    bra CopyName
FirstHalf:
    ldx.w #0
CopyName:
    ldy.w #0
NameRow:
    lda.l $fa5a00,x
    sta.w $d33f,y
    inx
    inx
    iny
    iny
    cpy.w #64
    bne NameRow
    jmp Done
Other:
    sep #$20
Main:
 .ELSE
.ORG $58E0
 .ENDIF
.IFNDEF Widths
    .DEFINE Widths $FA59E0
.ENDIF
.IFNDEF Letters
.IFDEF StormStart
    .DEFINE Letters $FCE400
.ELSE
    .DEFINE Letters $FA5A00
.ENDIF
.ENDIF

    lda.b $7a
 .IFDEF Combined
    cmp.b #$fa
    bne OpeningBank
    rep #$20
    lda.w $d51b
    cmp.w #$0401
    beq Latin
    bra Stock
OpeningBank:
 .ENDIF
 .IFDEF OpeningStart
    cmp.b #$fc
    bne Stock
    rep #$20
    lda.w $d51b
    cmp.w #$0846
    bne Stock
    ; The script cursor is one byte past the marker. Later text is Japanese.
    lda.b $78
    cmp.w #OpeningStart+1
    bcc Stock
    cmp.w #OpeningPause+1
    bcc Latin
 .IFDEF StormStart
    cmp.w #StormStart+1
    bcc Stock
    cmp.w #StormPause+1
    bcc Latin
 .IFDEF SarahStart
    cmp.w #SarahStart+1
    bcc Stock
    cmp.w #SarahPause+1
    bcc Latin
    cmp.w #ThomasStart+1
    bcc Stock
    cmp.w #ThomasPause+1
    bcc Latin
 .ENDIF
 .IFDEF NameStart
    cmp.w #NameStart+1
    bcc Stock
    cmp.w #NamePause+1
    bcc Latin
 .IFDEF LaughterStart
    cmp.w #LaughterStart+1
    bcc Stock
    cmp.w #LaughterPause+1
    bcc Latin
    cmp.w #RainStart+1
    bcc Stock
    cmp.w #RainPause+1
    bcc Latin
 .ENDIF
 .ENDIF
 .ENDIF
 .ELSE
    cmp.b #$fa
    bne Stock
    rep #$20
    lda.w $d51b
    cmp.w #$0401
    beq Latin
 .ENDIF
Stock:
    rep #$20
    stz.w $d33f
    jml $ff1ffc

Latin:
    ; $8D = marker minus $50. Start just off the left edge for split letters.
    lda.w #0
    sec
    sbc.b $8d
    sta.b $93
    ldx.w #62
Clear:
    stz.w $d33f,x
    dex
    dex
    bpl Clear
Next:
    lda.b [$78]
    and.w #$00ff
    cmp.w #$0080
    bcc Done
    inc.b $78
    and.w #$007f
    tax
    lda.l Widths,x
    and.w #$00ff
    sta.b $96
    txa
    asl a
    asl a
    asl a
    asl a
    asl a
    asl a
    tax
    ldy.w #0
Row:
    lda.l Letters,x
    sta.b $8d
    lda.l Letters+2,x
    phx
    ldx.b $93
    bmi Left
    beq Placed
Right:
    lsr a
    lsr.b $8d
    dex
    bne Right
    bra Placed
Left:
    asl a
    asl.b $8d
    inx
    bne Left
Placed:
    plx
    ; Upper byte of each source word goes to the left tile.
    sta.b $90
    sep #$20
    lda.b $8e
    ora.w $d33f,y
    sta.w $d33f,y
    lda.b $91
    ora.w $d340,y
    sta.w $d340,y
    lda.b $8d
    ora.w $d35f,y
    sta.w $d35f,y
    lda.b $90
    ora.w $d360,y
    sta.w $d360,y
    rep #$20
    inx
    inx
    inx
    inx
    iny
    iny
    cpy.w #32
    bne Row
    lda.b $93
    clc
    adc.b $96
    sta.b $93
    bra Next
Done:
    ; The first block of a line already has a tile pair. Roll forward
    ; before subsequent aligned draws, just as the shifted paths do.
    ldy.w $d5a5
    lda.w $d5c2,y
    and.w #$00ff
    beq Aligned
    lda.b $a5
    sta.b $a2
    sep #$20
    jsl $ff1f78
Aligned:
    ; Use the stock aligned block path for transfer and option lists.
    sep #$20
    lda.b #0
    sta.w $d5b1,y
    jml $ff2066
