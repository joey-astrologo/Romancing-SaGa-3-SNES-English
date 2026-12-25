; Add the bow and sword rows seen in the Loanne controller runs.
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
.ORG $9a00
Measure:
    jsl $d9faa2
    pha
    lda.b $2a
    bne Skill
    jmp First
Skill:
    ; Keep the high accumulator byte from the measurement.
    lda.b $aa
    cmp.b #$74
    beq ShortSword
    cmp.b #$d4
    beq ShortBow
    .REPT 7
        nop
    .ENDR
    .REPT 4
        .db $80,$00
    .ENDR
Return:
    pla
    rtl
ShortSword:
    lda.b $ab
    cmp.b #$28
    bne Return
    bra Widen
ShortBow:
    lda.b $ab
    cmp.b #$2c
    bne Return
Widen:
    lda.b $ac
    cmp.b #$fd
    bne Return
    lda.b $4b
    cmp.b #10
    bne Return
    pla
    cmp.b #5
    bcs Enough
    lda.b #5
Enough:
    rtl

.ORG $9a65
; D9:E503 has already handled Knee Split, Tomahawk and the items.
More:
    cmp.w #$2874
    beq Slice
    cmp.w #$286a
    beq Art
    cmp.w #$28ec
    beq Moon
    cmp.w #$2cd4
    beq Weave
    cmp.w #$2cde
    beq Volley
    jml $ffe146
Slice:
    phx
    jmp SliceDelay
Art:
    phx
    ldx.w #$97a0
    jmp $9044
Moon:
    phx
    ldx.w #$97b0
    jmp $9044
Weave:
    phx
    ldx.w #$98a0
    lda.b $2a
    and.w #255
    cmp.w #1
    beq CheckBow
    ldx.w #$98b0
Draw:
    jmp $9044
CheckBow:
    jmp BowDelay
Volley:
    phx
    ldx.w #$97c0
    lda.b $80
    cmp.w #7
    beq Seven
    lda.b $2a
    and.w #255
    cmp.w #1
    beq Draw
    ldx.w #$97d0
    bra Draw
Seven:
    ldx.w #$97e0
    bra Draw

.ORG $9ae0
; Enter when the second Id Break record also missed its origin.
LastId:
    cpx.w #$9820
    bne Reject
    ldx.w #$97f0
    bra Draw
Reject:
    jmp $9076

.ORG $9b00
Wide:
    cmp.w #$2cde
    beq Volley
    jml $ffe146

.ORG $9b20
Cancel:
    cmp.w #$2cd4
    bne Others
    lda.b $80
    cmp.w #5
    beq WeaveAgain
    jmp $9028
WeaveAgain:
    jmp Weave
Others:
    cmp.w #$2860
    beq Knee
    cmp.w #$2874
    beq Restore
    cmp.w #$286a
    beq Restore
    cmp.w #$28ec
    beq Restore
    cmp.w #$2cde
    bne Native
Restore:
    jmp More
Knee:
    jmp $903b
Native:
    jmp $915a

.ORG $9b60
; On short lists only, the new label sets the panel width. A longer
; list already had five cells before drawing the skill.
SliceDelay:
    lda.l $7e14a5
    and.w #255
    cmp.w #3
    bne NormalSword
    lda.b $80
    cmp.w #5
    bne NormalSword
    lda.b $7e
    cmp.w #$0804
    bne NormalSword
    sep #$20
    lda.b $ac
    cmp.b #$fd
    bne Other
    lda.b $4b
    cmp.b #10
    bne Other
    lda.b $2a
    cmp.b #2
    bne Other
    rep #$20
    ldx.w #$98c0
    jmp ShortCopy
Other:
    rep #$20
NormalSword:
    ldx.w #$9890
    jmp $9044
BowDelay:
    lda.l $7e14a5
    and.w #255
    cmp.w #2
    bne LongList
    jmp QuickBow
LongList:
    jmp $9044

ShortCopy:
    ; The three-row panel gains a cell. Skip the first two complete
    ; two-byte kanji and leave the last at its native origin.
    phx
    lda.l $6a000e,x
    tax
Hold:
    dex
    bne Hold
    sep #$20
    .REPT 4
        inc.b $aa
        inc.b $7e
    .ENDR
    jsl $feaada
    .REPT 4
        dec.b $aa
        dec.b $7e
    .ENDR
    inc.b $64
    inc.b $64
    plx
    jmp $90ea

.ORG $a180
; Match the potion-width adjustment before the stone checks.
First:
    lda.b $ac
    cmp.b #$fd
    bne Unchanged
    lda.b $4b
    cmp.b #8
    bne Unchanged
    rep #$20
    lda.b $aa
    cmp.w #$0288
    beq Potion
    cmp.w #$0290
    beq Potion
    sep #$20
Unchanged:
    pla
    nop
    .REPT 3
        .db $80,$00
    .ENDR
    bra Finish
Potion:
    sep #$20
    pla
    cmp.b #4
    bne AfterPotion
    lda.b #5
AfterPotion:
    nop
    .REPT 4
        .db $80,$00
    .ENDR
Finish:
    rep #$20
    pha
    sep #$20
    jml $5d4019

.ORG $a1d0
QuickBow:
    lda.b $80
    cmp.w #5
    bne Failed
    lda.b $7e
    cmp.w #$0604
    bne Failed
    sep #$20
    lda.b $ac
    cmp.b #$fd
    bne Wrong
    lda.b $4b
    cmp.b #10
    bne Wrong
    rep #$20
    ldx.w #$98d0
    phx
    lda.l $6a000e,x
    tax
Pause:
    dex
    bne Pause
    sep #$20
    .REPT 3
        inc.b $aa
        inc.b $7e
    .ENDR
    inc.b $7e
    jsl $feaada
    .REPT 3
        dec.b $aa
        dec.b $7e
    .ENDR
    dec.b $7e
    inc.b $64
    inc.b $64
    plx
    jmp $90ea
Wrong:
    rep #$20
Failed:
    jmp $9076
