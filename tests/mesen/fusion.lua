-- Enter Anna's help menu from Julian's opening field, then use only controller choices.
return function(root,hook,entry,read,word,fail,tick)
local case=os.getenv('RS_FUSION')
local key=tonumber(case) or 0
local warp,n,stage,page=false,0,0,0
local shots,press={},{}
local function put(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
local function tap(t,b) for j=t,t+2 do press[j]=b end end
local function spells()
    return string.format('%02X %04X %04X',read(0xf4cb),word(0xf52e),word(0xf530))
end
hook(0xc01b4c,function() entry('request',string.format('%03X',word(0x8d))) end)
hook(0xc01bc6,function()
    if not warp and word(0x78)==0xe0f5 and read(0x7a)==0xfc then
        local function slot(i) return emu.read(0x410000+5*0x984+i,emu.memType.snesMemory,false) end
        for i,v in ipairs({0xc3,0x73,0xfc,0x14,0x74}) do
            put(0x77+i,slot(2)==0 and v or slot(i-1))
        end
        put(0xd51b,0x84) put(0xd51c,9)
        put(0xf4c8,read(0xf4c8)&0xbf | (case=='short' and 0 or 0x40))
        put(0xf4cb,read(0xf4cb)&0xf0 | (case=='none' and 0 or case=='unknown' and 2 or 15))
        if case=='power' then put(0xf4b0,read(0xf4b0)&15) end
        warp=true
        entry('start',spells())
    end
    if not warp then return end
    local pc=read(0x7a)*65536+word(0x78)
    local cmd=emu.read(pc,emu.memType.snesMemory,false)
    entry('op',string.format('%06X %02X',pc,cmd))
    if cmd==0x27 or cmd==0x31 then
        stage=stage+1
        local target=stage==1 and ((case=='power' or case=='short') and 2 or 3) or key
        for i=1,target do tap(n+22*i,'down') end
        shots[n+22*target+16]='menu'..stage
        tap(n+22*target+30,'a')
    elseif cmd==0x2f then
        entry('choice',read(0xd3bf)..' '..read(0xd3c1))
    elseif cmd==0x2c then
        page=page+1
        shots[n+20]='page'..page
        tap(n+40,'a')
    elseif cmd==0x17 and emu.read(pc+1,emu.memType.snesMemory,false)==0x4e then
        entry('restore',spells())
    end
end)
emu.addEventCallback(function()
    local button=press[n]
    if not warp then
        if n>=120 and n<300 and n%30<4 then button='start'
        elseif n>=330 and n<334 then button='a'
        elseif n>=540 and n<820 and n%30<4 then button=n>=600 and n<690 and 'start' or 'a' end
    end
    if button then emu.setInput({[button]=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if n==2050 then shots[n]='end' end
    if shots[n] then
        local out=assert(io.open(root..shots[n]..'.png','wb'))
        out:write(emu.takeScreenshot()) out:close()
    end
    if n==2050 then entry('done',spells()) emu.stop(0) end
end,emu.eventType.endFrame)
end
