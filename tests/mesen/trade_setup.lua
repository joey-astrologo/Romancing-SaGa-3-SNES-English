-- Assisted Pidona entrance. The game still handles all input and choices.
return function(root,hook,entry,read,word,fail,tick)
local mode=assert(os.getenv('RS_PANEL'))
local function put(p,b) emu.write(p,b,emu.memType.snesWorkRam) end
local function record(tag)
    entry(tag,string.format('%d %d %d %d %d %d %d %d',read(0xa20),word(0xf54e),
        read(0xfa94),read(0xfa95),read(0xfa96),read(0x1316),read(0xb01),read(0xb02)))
end
if mode=='raid' then
    local won=false
    hook(0xc468bb,function()
        if not won and read(0xaaa4)==0x60 then
            won=true
            put(0xa4a,1)
        end
    end)
    -- Assign an attack on the newly acquired property at the end of
    -- the quarter. The owner stored by C4:0F39 is a seven-bit index.
    hook(0xc4a83c,function()
        put(0xb01,89)
        put(0xb02,1)
        put(0xb03,emu.read(0xef0082+89*8,emu.memType.snesMemory))
        record('defense')
    end)
    hook(0xc4ade1,function()record('warning')end)
else
    hook(0xc4bbd9,function()
        put(0x1316,0)
        if mode=='wide' then
            for i=0,7 do put(0xf300+i,252) end
        end
    end)
    for address,tag in pairs({[0xc4bd24]='asked',[0xc4bd88]='suffix',[0xc4be24]='assistant',
                [0xc4bef4]='set',[0xc4c42f]='cancelled',[0xc4c04e]='board'}) do
        hook(address,function()record(tag)end)
    end
end
dofile(assert(os.getenv('RS_ACTION_SCRIPT')))(root,hook,entry,read,word,fail,tick)
end
