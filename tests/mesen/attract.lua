-- Uninterrupted power-on through the second eclipse. Observe the four fights,
-- mass combat and the return to title without modifying any game state.
return function(root,hook,entry,read,word,fail,tick)
local n,passes,id,at=0,0,0,0
local function shot(key)
    local out=assert(io.open(root..key..'.png','wb'))
    out:write(emu.takeScreenshot()) out:close()
end
hook(0xc01b4c,function()
    id,at=word(0x8d),n
    entry('request',string.format('%03X',id))
    if id==0x805 then passes=passes+1 end
end)
hook(0xc01bc6,function()
    local pc=read(0x7a)*65536+word(0x78)
    if pc>=0xfc0bd7 and pc<0xfc0ce1 then
        local code=emu.read(pc,emu.memType.snesMemory,false)
        if code==0x19 or code==0x15 or code==0x11 then
            entry('scene',string.format('%06X %02X %02X',pc,code,emu.read(pc+1,emu.memType.snesMemory,false)))
        end
    end
end)
emu.addEventCallback(function()
    n=tick()
    if id>=0x805 and id<=0x808 and n==at+480 then
        local key=string.format('%03X',id)..'-'..passes
        shot(key)
        local data={}
        for a=0x5000,0x87ff do data[#data+1]=string.char(emu.read(a,emu.memType.snesVideoRam)) end
        local f=assert(io.open(root..key..'.bin','wb'))
        f:write(table.concat(data)) f:close()
        entry('panel',key)
        if passes==2 then entry('done',passes) emu.stop(0) end
    end
    if n>=6900 and passes==1 and n%90==0 then shot(n) end
    if n>=18000 then fail('Title loop did not return') end
end,emu.eventType.endFrame)
end
