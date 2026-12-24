; Test-only reset program. Invoke the real renderer for every legal HP
; value, then 1000 to exercise the out-of-range guard. No game events.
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
.ORG $8000
    sei
    clc
    xce
    rep #$30
    ldx.w #$1fff
    txs
    lda.w #$0600
    tcd
    pea.w $7e7e
    plb
    plb
    ldx.w #0
Loop:
    lda.w #$a55a
    sta.w $2ca6
    sta.w $2d28
    sta.b $40
    ldy.w #126
    lda.w #0
Clear:
    sta.w $2ca8,y
    dey
    dey
    bpl Clear
    txa
    jsl $ea4bbb
    nop
    inx
    cpx.w #1001
    bcc Loop
    stp
