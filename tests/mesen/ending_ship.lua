return function(root,hook,entry,read,word,fail,tick)
local n,warp,jump=0,false,false
local function put(a,v) emu.write(a,v&255,emu.memType.snesWorkRam) end
local function bus(a) return emu.read(a,emu.memType.snesMemory,false) end
local shot,done,count=nil,nil,0
local function save(label)
    local out=assert(io.open(root..label..'.png','wb'))
    out:write(emu.takeScreenshot())
    out:close()
end
hook(0xc01b4c,function()
    local k=word(0x8d)
    if k==0x846 and not warp then put(0x8d,0xe4) put(0x8e,0xa) warp=true end
    if warp then entry('request',string.format('%03X',word(0x8d))) end
end)
hook(0xc067ae,function()
    if warp then entry('order',string.format('%04X %04X',word(0x8d),word(0xd9a6))) end
end)
hook(0xc01bc6,function()
    if not warp then return end
    if not jump and word(0xd51b)==0xae4 then
        assert(read(0x7a)==0xfc and word(0x78)==0xb01a)
        put(0x78,0x9a) put(0x79,0xb0)
        put(0xf319,6)
        for i,id in ipairs({17,30,14,34,24}) do
            local p=0xf000+i*128
            put(p,id) put(p+1,id==34 and 18 or id)
            put(p+0x16,80+i) put(p+0x17,0) put(p+0x1b,20+i)
        end
        jump=true
        entry('start','AE4')
    end
    local p=read(0x7a)*65536+word(0x78)
    if bus(p)==0x2b and bus(p+1)==255 then
        count=count+1
        entry('hold',string.format('%06X %04X %04X',p,word(0xef10),word(0xd51b)))
        shot=n+25
    end
    if bus(p)==0x17 then entry('cmd',string.format('%06X %02X',p,bus(p+1))) end
end)
hook(0xc2fed2,function() done=n+70 entry('staff',read(0x149c)) end)
emu.addEventCallback(function()
    local key
    if n>=120 and n<300 and n%30<4 then key='start'
    elseif n>=330 and n<334 then key='a'
    elseif n>=540 and n<820 and n%30<4 then key=n>=600 and n<690 and 'start' or 'a' end
    if key then emu.setInput({[key]=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if n==shot then save('panel'..count) end
    if n==done then save('staff') entry('done',count) emu.stop(0) return end
    if n>=14000 then fail('No staff handoff') end
end,emu.eventType.endFrame)
end
