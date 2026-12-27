-- Load the secondary Sinon tavern on the first map transition. Supply the
-- loaded conversation words to the game queue after ending the opening.
return function(root,hook,entry,read,word,fail,tick)
local n,warp,exited=0,false,false
local function put(i,v) emu.write(i,v%256,emu.memType.snesWorkRam) end
hook(0xc03c6c,function()
    assert(not warp and word(0xd0a7)==0x24b)
    put(0xd0a7,0x68) put(0xd0a8,0)
    warp=true
end)
hook(0xc04aad,function()
    if warp then entry('actor',string.format('%04X %04X',word(0xb914),emu.getState()['cpu.x'])) end
end)
hook(0xc01bc6,function()
    if warp and not exited and word(0x78)==0xe0f5 then
        assert(read(0x7a)==0xfc and word(0xd51b)==0x846)
        put(0x78,word(0x7b)) put(0x79,read(0x7c))
        exited=true
    elseif exited then
        entry('op',string.format('%03X %02X%04X',word(0xd51b),read(0x7a),word(0x78)))
    end
end)
hook(0xc01b4c,function()
    if exited then entry('event',string.format('%03X',word(0x8d))) end
end)
emu.addEventCallback(function()
    local button
    if not warp then
        if n>=120 and n<300 and n%30<4 then button='start'
        elseif n>=330 and n<334 then button='a'
        elseif n>=540 and n<820 and n%30<4 then button=n>=600 and n<690 and 'start' or 'a' end
    end
    if n>=1440 and n<1443 or n>=1500 and n%50>=18 and n%50<21 then button='a' end
    if button then emu.setInput({[button]=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if n==1440 then
        -- Release the interrupted scene with the local silent actor.
        entry('release',string.format('%04X %02X',word(0xda92),read(0x76)))
        put(0xd6bd,read(0xda92)) put(0xd6be,read(0xda93))
        put(0xd6bf,255) put(0xd6bb,2) put(0xd6cd,3) put(0xd6ce,0)
    end
    if n>=1500 and n<1700 then
        local slot=4+(n-1500)//50
        local t=n%50
        if t==0 then
            assert(exited and word(0xd0a7)==0x68 and read(0x76)==0 and word(0xd6bb)==0)
            local a=0xd9d2+64*slot
            entry('queue',string.format('%d %02X%02X',slot,read(a),read(a+1)))
            put(0xd6bd,read(a)) put(0xd6be,read(a+1))
            put(0xd6bf,255) put(0xd6bb,2) put(0xd6cd,slot) put(0xd6ce,0)
        end
        if t<=14 or t==40 then
            local f=assert(io.open(root..n..'.png','wb'))
            f:write(emu.takeScreenshot()) f:close()
        end
    end
    if n==1700 then entry('done',read(0x76)) emu.stop(0) end
end,emu.eventType.endFrame)
end
