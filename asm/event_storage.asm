; Test cartridge only. Decode successive events from C3 into a scratch
; buffer at 7F:2000. Absolute matches permit overlapping copies.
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
.ORG $1C00
    sei
    clc
    xce
    lda.b #$7f
    pha
    plb
    rep #$10
    ldx.w #$1fff
    txs
    ldx.w #0
    jmp.w Begin
.ORG $1C20
Done:
    cpx.w #$ffff      ; patched with the end of the test stream
    beq Halt
Begin:
    ldy.w #0
Token:
    lda.l $c30000,x
    inx
    cmp.b #0
    beq Done
    bmi Match
    sta.b $00
Literal:
    lda.l $c30000,x
    sta.w $2000,y
    inx
    iny
    dec.b $00
    bne Literal
    bra Token
Match:
    and.b #$7f
    clc
    adc.b #3
    sta.b $00
    rep #$20
    lda.l $c30000,x
    inx
    inx
    phx
    tax
    sep #$20
Copy:
    lda.w $2000,x
    sta.w $2000,y
    inx
    iny
    dec.b $00
    bne Copy
    plx
    bra Token
Halt:
    bra Halt
