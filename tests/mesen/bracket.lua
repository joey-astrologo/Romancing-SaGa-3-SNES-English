-- Launch the existing tournament entry with Julian from 846. The ordinary
-- draw uses the unmodified video counter sampler and roster throughout.
return function(root,hook,entry,read,word,fail,tick)
local mode=assert(os.getenv('RS_BRACKET'))
local n,warp,jump,opened,polls=0,false,false,false,0
local function put(a,v) emu.write(a,v,emu.memType.snesWorkRam)end
local function bytes(a,len)
    local t={}
    for i=1,len do t[i]=string.char(read(a+i-1))end
    return table.concat(t)
end
local function roster()
    return (bytes(0x700,16):gsub('.',function(b)return string.format('%02x',b:byte())end))
end
local function save(name,raw)
    local f=assert(io.open(root..name,'wb'))
    f:write(raw)
    f:close()
end
hook(0xc01b4c,function()
    local k=word(0x8d)
    entry('request',string.format('%03X',k))
    if k==0x846 and not warp then put(0x8d,0xcc) put(0x8e,5) warp=true end
end)
hook(0xc01bc6,function()
    if warp and not jump and word(0x78)==0x9756 then
        put(0x78,0xa7) jump=true
        entry('start','5CC')
    end
end)
hook(0xc5ca21,function()
    entry('draw',roster())
    if mode=='left' then
        for i,v in ipairs({2,6,15,13,14,1,3,4,5,7,8,9})do put(0x6ff+i,v)end
    end
    entry('shown',roster())
end)
hook(0xc5ca65,function()
    local s=emu.getState()
    if s['cpu.d']~=0x600 or s['cpu.dbr']~=0x7e then return fail('team buffer bank')end
    entry('team',string.format('%d %d %04x',s['cpu.x'],read(0x606),word(0x60a)))
end)
hook(0xc5ca3a,function()
    local x=emu.getState()['cpu.x']
    save(x..'.bin',bytes(0x2b28+512*(x%4),512))
end)
hook(0xc5c150,function() entry('painted',roster())end)
hook(0xc5c197,function()
    if not opened then
        opened=true
        if mode=='final' then put(0x70e,4) end
        if mode=='win' then
            -- Set only the player team's winner bit for the center display.
            put(0x70c,0) put(0x70d,0x40) put(0x70e,4) put(0xf4a3,1)
        end
        entry('open',roster())
    end
end)
hook(0xc5c1ad,function()polls=polls+1 end)
hook(0xc5c1b7,function()entry('accept',roster()..' '..polls)end)
hook(0xc20000,function()entry('battle',roster()..' '..word(0x1300)..' '..read(0x1302))end)
local play=mode=='draw' or mode=='left'
local extended=mode=='draw' and os.getenv('RS_BRACKET_PLAY')=='1'
local redraw=0
hook(0xc2e66e,function()
    if n<1650 then return end
    entry('formation',string.format('%02X%04X %04X %d',read(0x9ac),word(0x9aa),word(0x97e),read(0x980)))
end)
hook(0xc2e681,function()
    if n<1650 then return end
    redraw=redraw+1
    save('row'..redraw..'.bin',bytes(0x8a40,1024))
    entry('redraw',string.format('%02X%04X %04X %d',read(0x9ac),word(0x9aa),word(0x97e),read(0x980)))
end)
emu.addEventCallback(function()
    local key
    if n>=120 and n<300 and n%30<4 then key='start'
    elseif n>=330 and n<334 then key='a'
    elseif n>=540 and n<820 and n%30<4 then key=n>=600 and n<690 and 'start' or 'a'
    elseif n>=1650 and n<1654 then key='a'
    elseif play and n>=2340 and n<2344 then key='a'
    elseif play and n>=2590 and n<2594 then key='start'
    elseif extended and n>=3320 and n<3324 then key='b'
    elseif extended and n>=3700 and n%60<4 then key='a' end
    if key then emu.setInput({[key]=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if (extended and n>=3300 and n%300==0) or n==1200 or n==1350 or n==1510 or n==1645 or n==1850 or n==2250 or (play and (n==2520 or n==3000)) then
        save(n..'.png',emu.takeScreenshot())
    end
    if n>=(extended and 9000 or play and 3000 or 2250) then entry('done',roster())emu.stop(0)end
end,emu.eventType.endFrame)
end
