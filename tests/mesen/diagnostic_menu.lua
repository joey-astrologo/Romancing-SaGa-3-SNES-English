-- Enter BFB through the real event selector. No changes to the debug input path.
return function(root,hook,entry,read,word,fail,tick)
local choices=assert(os.getenv('RS_DIAGNOSTIC'))
assert(choices:match('^[01][01]$'))
local n,warp,menus,stop=0,false,0,nil
local shots,keys={},{}
local function put(a,v) emu.write(a,v&255,emu.memType.snesWorkRam) end
local function tap(t,button)
    for i=t,t+2 do keys[i]=button end
end
hook(0xc03c6c,function()
    assert(not warp and word(0xd0a7)==0x24b)
    put(0xd0a7,0x68) put(0xd0a8,0)
end)
hook(0xc01b4c,function()
    if warp then entry('request',string.format('%03X',word(0x8d))) end
end)
hook(0xc01bc6,function()
    if not warp and word(0x78)==0xe0f5 and read(0x7a)==0xfc then
        assert(word(0xd51b)==0x846)
        put(0x78,word(0x7b)) put(0x79,read(0x7c))
        warp=true
        return
    end
    if not warp or stop then return end
    local pc=read(0x7a)*65536+word(0x78)
    local op=emu.read(pc,emu.memType.snesMemory,false)
    if n>=1500 then entry('op',string.format('%06X %02X',pc,op)) end
    if op==0x27 then
        menus=menus+1
        local pick=tonumber(choices:sub(menus,menus))
        entry('choice',read(0xd3c1))
        if pick==1 then tap(n+22,'down') end
        shots[n+44]='menu'..menus
        tap(n+58,'a')
    elseif op==0x2e and menus==2 then
        entry('result',read(0xd0a4)..' '..read(0xd0a2))
        shots[n+4]='values'
        stop=n+12
    end
end)
emu.addEventCallback(function()
    local key=keys[n]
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
        -- Release the interrupted opening as in the Sinon actor fixture.
        entry('release',string.format('%04X %02X',word(0xda92),read(0x76)))
        put(0xd6bd,read(0xda92)) put(0xd6be,read(0xda93))
        put(0xd6bf,255) put(0xd6bb,2) put(0xd6cd,3) put(0xd6ce,0)
    end
    if n==1500 then
        assert(warp and word(0xd6bb)==0)
        entry('queue',string.format('%04X %02X',word(0xd0a7),read(0x76)))
        -- Supply just the diagnostic command to the original queue. The game
        -- resolves all seven data pointers, map number and tile properties.
        put(0xd6bd,0x17) put(0xd6be,0x11)
        put(0xd6bf,255) put(0xd6bb,2) put(0xd6cd,255) put(0xd6ce,255)
    end
    if shots[n] then
        local out=assert(io.open(root..shots[n]..'.png','wb'))
        out:write(emu.takeScreenshot()) out:close()
    end
    if n==stop then entry('done',menus) emu.stop(0) return end
    if n>2400 then fail('Diagnostic menu did not return') end
end,emu.eventType.endFrame)
end
