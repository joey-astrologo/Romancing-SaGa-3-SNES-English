; Second-depth expansion only. The caller checked the WRAM bank and depth.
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
.ORG $CE80
    lda.w $d524
    cmp.b #$ef
    beq Camp
    cmp.b #$fc
    jml $fa5b41
Camp:
    rep #$20
    lda.w $d51b
    cmp.w #$0853
    bne Native
    lda.w $d522
    cmp.w #Resume
    bne Native
    lda.w $d525
    cmp.w #Limit
    bne Native
    ; Only replace the complete three-byte default name. A custom name
    ; including a matching prefix continues through the stock renderer.
    lda.b $7b
    cmp.w #$d570
    bne Native
    lda.w $d56d
    cmp.w #$97a4
    bne Native
    lda.w $d56e
    cmp.w #$8797
    bne Native
    lda.b $78
    sec
    sbc.w #$d56e
    cmp.w #3
    bcs Native
    asl a
    asl a
    asl a
    asl a
    asl a
    asl a
    tax
    ldy.w #0
Copy:
    lda.l $edcf40,x
    sta.w $d33f,y
    inx
    inx
    iny
    iny
    cpy.w #64
    bne Copy
    jml $fa5cac
Native:
    sep #$20
    jml $fa5b90
