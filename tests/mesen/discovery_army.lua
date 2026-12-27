-- Queue the native army screen in Sinon. A separate temporary image takes
-- the otherwise skipped diagnostic branch. No SRAM or debug commands are edited.
return function(root,hook,entry,read,word,fail,tick)
local n,warp,observed=0,false,nil
local forced=os.getenv('RS_FORCE_ARMY')=='1'
local function put(a,v) emu.write(a,v&255,emu.memType.snesWorkRam) end
hook(0xc03c6c,function()
    assert(not warp and word(0xd0a7)==0x24b)
    put(0xd0a7,0x68) put(0xd0a8,0)
end)
hook(0xc01bc6,function()
    if not warp and word(0x78)==(os.getenv('RS_ARMY_JP')=='1' and 0x142e or 0xe0f5) and read(0x7a)==0xfc then
        put(0x78,word(0x7b)) put(0x79,read(0x7c))
        warp=true
    end
end)
for _,pc in ipairs({0xc0b9b5,0xc30000,0xc3336c,0xc333f9,0xc33401,0xc33f3e,0xc33433,0xc34110}) do
    hook(pc,function()
        if not observed then entry('path',string.format('%06X',pc)) end
        if pc==0xc34110 or pc==0xc33433 then
            assert(forced==(pc==0xc34110))
            observed=observed or n
        end
    end)
end
hook(0xc30677,function()
    if n>1500 and not observed then entry('draw',string.format('%02X%04X',read(0x3d8),word(0x3d6))) end
end)
emu.addEventCallback(function()
    local key
    if not warp then
        if n>=120 and n<300 and n%30<4 then key='start'
        elseif n>=330 and n<334 then key='a'
        elseif n>=540 and n<820 and n%30<4 then key=n>=600 and n<690 and 'start' or 'a' end
    end
    if n>=1440 and n<1443 then key='a' end
    if key then emu.setInput({[key]=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if n==1440 then
        put(0xd6bd,read(0xda92)) put(0xd6be,read(0xda93))
        put(0xd6bf,255) put(0xd6bb,2) put(0xd6cd,3) put(0xd6ce,0)
    elseif n==1500 then
        assert(warp and word(0xd6bb)==0)
        put(0xd6bd,0x16) put(0xd6be,0)
        put(0xd6bf,255) put(0xd6bb,2) put(0xd6cd,255) put(0xd6ce,255)
    end
    if observed and n>=observed+60 then
        local out=assert(io.open(root..'screen.png','wb'))
        out:write(emu.takeScreenshot()) out:close()
        entry('done',observed) emu.stop(0)
    end
    if n>2800 then fail('No army panel') end
end,emu.eventType.endFrame)
end
