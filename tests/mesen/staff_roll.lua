return function(root,hook,entry,read,word,fail,tick)
local n,warp,jump=0,false,false
local function put(a,v) emu.write(a,v,emu.memType.snesWorkRam)end
hook(0xc01b4c,function()
    local k=word(0x8d)
    entry('request',string.format('%03X',k))
    if k==0x846 and not warp then put(0x8d,0xf1) put(0x8e,0xa) warp=true end
end)
hook(0xc01bc6,function()
    if warp and not jump and word(0xd51b)==0xaf1 then
        -- AF1 moved with the end cards. Confirm the unchanged final fade.
        local pos=word(0x7b)-8
        local addr=read(0x7a)*65536+pos
        for j,v in ipairs({0x2b,0x20,0x4f,0x0d,0x2b,0x20,0x17,0x1b}) do
            assert(emu.read(addr+j-1,emu.memType.snesMemory,false)==v)
        end
        put(0x78,pos&255) put(0x79,pos>>8) jump=true
        entry('start','AF1')
    end
end)
local page,show,done,battle=0,0,0,0
local function save(name)
    local out=assert(io.open(root..name..'.png','wb'))
    out:write(emu.takeScreenshot())
    out:close()
end
hook(0xc2fe61,function()
    page=read(0x149c)+1
    entry('page',page..' '..read(0x149d))
end)
hook(0xebed47,function()
    entry('line',string.format('%d %d %d %d',read(0x149d),read(0x965),read(0x97e),read(0x97f)))
end)
hook(0xc2fed2,function() show=n+70 entry('hold',page) end)
hook(0xc2feda,function() entry('fade',page) end)
hook(0xc2fe09,function() battle=n+270 entry('battle',page) end)
hook(0xc2ff05,function() if done==0 then done=n+60 end end)
emu.addEventCallback(function()
    local key
    if n>=120 and n<300 and n%30<4 then key='start'
    elseif n>=330 and n<334 then key='a'
    elseif n>=540 and n<820 and n%30<4 then key=n>=600 and n<690 and 'start' or 'a' end
    if key then emu.setInput({[key]=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if n==show then
        save('page'..page)
        if os.getenv('RS_FIRST_CARD') then entry('done',page) emu.stop(0) return end
    end
    if n==battle then save('battle'..page) end
    if n==done then save('end') entry('done',page) emu.stop(0) end
    if n>=27000 then fail('No staff roll end') end
end,emu.eventType.endFrame)
end
