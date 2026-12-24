; Isolated Grand Slam trial on the aligned expanded image. M8/X16/DB=7E.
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
.ORG $0000
; C5:2993 already JSLs the packed name reader. Only intervene for
; the two native 11-cell fields at offsets 0 and $02C0.
Draw:
    php
    rep #$30
    pha
    lda.b $75
    cmp.w #$66ef
    beq First
    cmp.w #$6700
    bne Delegate
    lda.b $0a
    cmp.w #$02c0
    bne Delegate
    bra Check
First:
    lda.b $0a
    bne Delegate
Check:
    lda.b $77
    and.w #$ff
    cmp.w #$fd
    bne Delegate
    lda.b $06
    and.w #$ff
    cmp.w #11
    bne Delegate
    sep #$20
    lda.w $3d8c
    cmp.b #$d3
    bne CheckFree
    lda.b $0a
    bne Ready
    lda.b $0b
    bne Ready
    lda.w $3d8d
    clc
    adc.b #3
    sta.w $3d8d
    bra Ready
CheckFree:
    ora.w $3d8d
    bne Delegate
    lda.b #$d3
    sta.w $3d8c
    lda.b #2
    sta.w $3d8d
Ready:
    phx
    phy
    phb
    lda.w $3d8d
    rep #$20
    bmi Second
    lda.w #$6400
    bra Copy
Second:
    lda.w #$6980
Copy:
    clc
    adc.b $0a
    tax
    lda.b $0a
    clc
    adc.w #$2b28
    tay
    lda.w #703
    .db $54,$7e,$45
    plb
    ply
    plx
    lda.b $0a
    clc
    adc.w #704
    sta.b $06
    pla
    plp
    sec
    rtl
Delegate:
    rep #$20
    pla
    plp
    jml $ebf300

.ORG $0100
; C5:4119. The cursor and cancel handlers have priority. Reproduce
; CMP #1 and the branch to C5:40E5 when there is no confirmation.
Tick:
    cmp.b #$01
    beq Confirm
    php
    rep #$20
    pha
    sep #$20
    lda.w $3d8c
    cmp.b #$d3
    bne Wait
    lda.w $3728
    cmp.b #$ff
    bne Wait
    lda.w $3d8d
    inc a
    sta.w $3d8d
    and.b #$7f
    cmp.b #120
    bcc Wait
    phx
    phy
    phb
    lda.w $3d8d
    eor.b #$80
    and.b #$80
    sta.w $3d8d
    bmi Turn
    ldx.w #$6400
    bra Stage
Turn:
    ldx.w #$6980
Stage:
    rep #$20
    ldy.w #$372c
    lda.w #1407
    .db $54,$7e,$45
    lda.w #1408
    sta.w $372a
    lda.w #$3bb0
    sta.w $3728
    plb
    ply
    plx
Wait:
    rep #$20
    lda.w #$40e4
    sta.b $04,s
    pla
    plp
Confirm:
    rtl

.ORG $0180
; C5:42A1. Cancel timer when the help selection changes.
Lookup:
    cpx.w #82
    beq Native
    lda.w $3d8c
    cmp.b #$d3
    bne Native
    stz.w $3d8c
    stz.w $3d8d
Native:
    lda.l $fe94c3,x
    rtl

.ORG $0200
; Called only for nonempty secondary transfers. Sample the controller
; already latched by hardware before committing a prepared page.
Transfer:
    lda.w $3d8c
    cmp.b #$d3
    bne Upload
    rep #$20
    lda.w $3728
    cmp.w #$3bb0
    bne Normal
    lda.w $372a
    cmp.w #1408
    bne Normal
    lda.l $004218
    and.w #$8f80
    beq Normal
    sep #$20
    lda.b #$ff
    sta.w $3728
    lda.w $3d8d
    eor.b #$80
    ora.b #119
    sta.w $3d8d
    sec
    rtl
Normal:
    sep #$20
Upload:
    lda.b #1
    sta.l $004300
    clc
    rtl

.ORG $0260
Leave:
    lda.w $3d8c
    cmp.b #$d3
    bne LeaveDone
    stz.w $3d8c
    stz.w $3d8d
LeaveDone:
    rtl
