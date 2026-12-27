-- Assisted entrance events, using the native tank flag. Observe until the map jump.
return function(root,hook,entry,read,word,fail,tick)
local id=tonumber(os.getenv('RS_ENTRY'))
local n,start,warp=0,nil,false
local function put(a,v) emu.write(a,v,emu.memType.snesWorkRam)end
hook(0xc01b4c,function()
    local k=word(0x8d)
    entry('request',string.format('%03X',k))
end)
hook(0xc01bc6,function()
    if not warp and (word(0x78)==0xe0f5 or word(0x78)==0x142e) and read(0x7a)==0xfc then
        -- Julian's first room has an initialized party and field.
        put(0x78,id==0x5b4 and 0x38 or 0x55) put(0x79,0x8f) put(0x7a,0xfb)
        put(0x7b,id==0x5b4 and 0x55 or 0x70) put(0x7c,0x8f)
        put(0xd51b,id%256) put(0xd51c,5)
        put(0xf4ac,0x13)
        warp=true
    end
    if not warp then return end
    local pc=read(0x7a)*65536+word(0x78)
    local function peek(i) return emu.read(pc+i,emu.memType.snesMemory,false) end
    entry('op',string.format('%06X %02X %02X',pc,peek(0),peek(1)))
    if peek(0)==0x19 then start=n end
    if peek(0)==0x11 then entry('map',peek(1)) emu.stop(0) end
end)
emu.addEventCallback(function()
    local key
    if n>=120 and n<300 and n%30<4 then key='start'
    elseif n>=330 and n<334 then key='a'
    elseif n>=540 and n<820 and n%30<4 then key=n>=600 and n<690 and 'start' or 'a' end
    if start and n-start>=360 and n%45<3 then key='a' end
    if key then emu.setInput({[key]=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if start and (n-start)%60==0 then
        local st=emu.getState()
        entry('sample',string.format('%04X %02X%04X %02X %04X %02X',n-start,st['cpu.k'] or 0,st['cpu.pc'] or 0,read(0x77),word(0x78),read(0x7a)))
        local out=assert(io.open(root..(n-start)..'.png','wb'))
        out:write(emu.takeScreenshot()) out:close()
    end
    if n>=3100 then fail('Tank scene timeout') end
end,emu.eventType.endFrame)
end
