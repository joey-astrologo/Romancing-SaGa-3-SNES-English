; Private two-row menu paging. M8/X16/DB=7E.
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
; Six records at $45:6600. See tools/help_multi.py.
.ORG $6000
Draw:
    php
    rep #$30
    pha
    phx
    phy
    phb
    sep #$20
    lda.b $77
    cmp.b #$fd
    bne Delegate
    jsr Active
    bcc Delegate
    rep #$20
    lda.b $0a
    bne SecondRow
    lda.b $75
    cmp.l $456604,x
    bne Delegate
    sep #$20
    lda.b $06
    cmp.l $456601,x
    bne Delegate
    rep #$20
    lda.l $456608,x
    bra Matched
SecondRow:
    cmp.l $456608,x
    bne Delegate
    lda.b $75
    cmp.l $456606,x
    bne Delegate
    sep #$20
    lda.b $06
    cmp.l $456602,x
    bne Delegate
    rep #$20
    lda.l $45660a,x
Matched:
    sta.b $06
    jsr Page
    clc
    adc.b $0a
    tax
    lda.b $0a
    clc
    adc.w #$2b28
    tay
    lda.b $06
    dec a
    .db $54,$7e,$46
    plb
    ply
    plx
    pla
    plp
    sec
    rtl
Delegate:
    rep #$20
    plb
    ply
    plx
    pla
    plp
    jml $ebf300

; Clobbers only X and A, returning M8. Match active actor and menu.
Active:
    lda.w $3d7f
    cmp.b #3
    beq InMenu
    cmp.b #4
    bne Inactive
InMenu:
    lda.w $3d97
    cmp.b #$d3
    bne Inactive
    lda.w $3d98
    and.b #$0f
    cmp.w $0906
    bne Inactive
    lda.w $3d98
    cmp.b #$60
    bcs Inactive
    rep #$20
    and.w #$00f0
    tax
    sep #$20
    sec
    rts
Inactive:
    clc
    rts

Page:
    sep #$20
    lda.w $3d99
    rep #$20
    bmi Two
    lda.l $45660c,x
    rts
Two:
    lda.l $45660e,x
    rts

.ORG $6100
; Called after normal cursor and cancel handling from Skills and Spells.
Tick:
    cmp.b #$01
    bne Idle
    rtl
Idle:
    php
    rep #$20
    pha
    phx
    sep #$20
    jsr Active
    bcc Wait
    lda.l $456603,x
    beq Wait
    lda.w $3728
    cmp.b #$ff
    bne Wait
    lda.w $3d99
    inc a
    sta.w $3d99
    and.b #$7f
    cmp.b #120
    bcc Wait
    phy
    phb
    lda.w $3d99
    eor.b #$80
    and.b #$80
    sta.w $3d99
    rep #$20
    lda.l $456608,x
    clc
    adc.l $45660a,x
    pha
    jsr Page
    tax
    ldy.w #$372c
    pla
    sta.w $372a
    dec a
    .db $54,$7e,$46
    lda.w #$3bb0
    sta.w $3728
    plb
    ply
Wait:
    rep #$20
    plx
    lda.b $04,s
    cmp.w #$411c
    bne Spells
    lda.w #$40e4
    bra Return
Spells:
    lda.w #$562e
Return:
    sta.b $04,s
    pla
    plp
    rtl

.ORG $6200
; C5:42A1. A different actor or another ability starts from page one.
Lookup:
    php
    phx
    phy
    lda.w $3d7f
    cmp.b #3
    beq Search
    cmp.b #4
    bne Native
Search:
    txa
    ldx.w #0
Find:
    cmp.l $456600,x
    beq Found
    pha
    txa
    clc
    adc.b #16
    rep #$20
    and.w #255
    tax
    sep #$20
    pla
    cpx.w #96
    bne Find
    jsr Clear
    bra Native
Found:
    lda.w $3d97
    cmp.b #$d3
    beq Owner
    cmp.b #0
    bne Native
    cmp.w $3d98
    bne Native
    cmp.w $3d99
    bne Native
    bra Reset
Owner:
    txa
    ora.w $0906
    cmp.w $3d98
    bne Reset
    lda.w $3d99
    clc
    adc.b #3
    sta.w $3d99
    bra Native
Reset:
    lda.b #$d3
    sta.w $3d97
    txa
    ora.w $0906
    sta.w $3d98
    lda.b #2
    sta.w $3d99
Native:
    ply
    plx
    plp
    lda.l $fe94c3,x
    rtl
Clear:
    lda.w $3d97
    cmp.b #$d3
    bne Cleared
    lda.b #0
    sta.w $3d97
    sta.w $3d98
    sta.w $3d99
Cleared:
    rts

.ORG $6300
; A new button press invalidates a prepared page before VRAM upload.
Transfer:
    lda.w $3d7f
    cmp.b #3
    beq Candidate
    cmp.b #4
    bne Upload
Candidate:
    lda.w $3d97
    cmp.b #$d3
    bne Upload
    rep #$20
    lda.w $3728
    cmp.w #$3bb0
    bne Normal
    lda.w $372a
    cmp.w #1280
    beq Ours
    cmp.w #1408
    bne Normal
Ours:
    lda.l $004218
    and.w #$8fb0
    beq Normal
    sep #$20
    lda.b #$ff
    sta.w $3728
    lda.w $3d99
    eor.b #$80
    ora.b #119
    sta.w $3d99
    sec
    rtl
Normal:
    sep #$20
Upload:
    lda.b #1
    sta.l $004300
    clc
    rtl

.ORG $6380
; C5:3CA7. Returning to the main menu with B relinquishes the clock.
Leave:
    sta.w $3fde
    sta.w $3dde
    php
    pha
    lda.b $06,s
    cmp.b #2
    bne Exit
    jsr Clear
Exit:
    pla
    plp
    rtl

.ORG $63c0
; C5:3AE7. These bytes have no defined initial value at cold boot.
Enter:
    stz.w $3d97
    stz.w $3d98
    stz.w $3d99
    lda.b #1
    sta.w $3d7f
    rtl
