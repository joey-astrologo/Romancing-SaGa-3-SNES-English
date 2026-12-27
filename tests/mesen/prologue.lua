-- No controls until the optional skip. Capture the BG3 map and tile pool
-- with each panel at full brightness, then follow the next event request.
return function(root,hook,entry,read,word,fail,tick)
local n,id,at=0,0,0
local skip=tonumber(os.getenv('RS_SKIP') or '0')
local function shot(key)
    local f=assert(io.open(root..key..'.png','wb'))
    f:write(emu.takeScreenshot())
    f:close()
end
hook(0xc01b4c,function()
    id,at=word(0x8d),n
    entry('request',string.format('%03X',id))
end)
hook(0xff3935,function()entry('draw',string.format('%02X%04X %04X',read(0x7a),word(0x78),word(0x7b)))end)
hook(0xff3970,function()entry('return',string.format('%04X',word(0x78)))end)
emu.addEventCallback(function()
    if skip>0 and n>=skip and n<skip+4 then emu.setInput({start=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if n==480 then shot('coast') end
    if id>=0x805 and id<=0x808 and n==at+480 then
        local key=string.format('%03X',id)
        shot(key)
        local t={}
        for a=0x5000,0x87ff do t[a-0x4fff]=string.char(emu.read(a,emu.memType.snesVideoRam))end
        local f=assert(io.open(root..key..'.bin','wb'))
        f:write(table.concat(t))
        f:close()
        entry('panel',key)
    end
    if id==0x809 and n==at+420 then shot('next') end
    if skip>0 and n==skip+480 then shot('skip') end
    if n>=(skip>0 and skip+540 or 8500)then entry('done',id) emu.stop(0)end
end,emu.eventType.endFrame)
end
