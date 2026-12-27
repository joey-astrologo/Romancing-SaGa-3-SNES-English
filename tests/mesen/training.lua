-- Enter the soldier's branch, choose a row and follow the original dispatch.
return function(root,hook,entry,read,word,fail,tick)
local battle=os.getenv('RS_PICK')=='battle'
local pick=battle and 0 or tonumber(os.getenv('RS_PICK'))
local n,warp,chosen,stop,card,page=0,false,false,nil,0,0
local shots,press={},{}
local function put(a,v) emu.write(a,v,emu.memType.snesWorkRam)end
local function flag(i,v)
    local p=0xf46a+i//2
    local old=read(p)
    put(p,i%2==0 and v*16+old%16 or old-old%16+v)
end
local function tap(at,key)
    for i=at,at+2 do press[i]=key end
end
hook(0xc01b4c,function()
    local k=word(0x8d)
    entry('request',string.format('%03X',k))
    if chosen and k==0xab0 then stop=n+90 end
end)
local function slot(k,i)
    return emu.read(0x410000+5*k+i,emu.memType.snesMemory,false)
end
local function at(k)
    return slot(k,2)*65536+slot(k,4)*256+slot(k,3)
end
hook(0xc01bc6,function()
    if not warp and word(0x78)==0xe0f5 and read(0x7a)==0xfc then
        -- Substitute the soldier interaction at the visible first line in Julian's room.
        for i=0,4 do put(0x78+i,slot(0xaac,i)) end
        put(0xd51b,0xac) put(0xd51c,0xa)
        flag(0x88,0) flag(0xa5,0) flag(0x80,0) flag(0xb3,1)
        warp=true
    end
    if not warp then return end
    local pc=read(0x7a)*65536+word(0x78)
    local function peek(i) return emu.read(pc+i,emu.memType.snesMemory,false) end
    local cmd=peek(0)
    entry('op',string.format('%06X %02X',pc,cmd))
    if cmd==0x27 and not chosen then
        chosen=true
        for i=1,pick do tap(n+24*i,'down') end
        shots[n+24*pick+20]='menu'
        tap(n+24*pick+30,'a')
    elseif cmd==0x2f then
        entry('choice',read(0xd3bf)..' '..read(0xd3c1))
        if pick==3 then stop=n+45 end
    elseif cmd==0x2c then
        page=page+1
        shots[n+25]='page'..page
        tap(n+42,'a')
        if pc==0xfca6ff or pc==at(0xaae)-1 then stop=n+90 end
    elseif cmd==0x2b and pick==0 then
        card=card+1
        shots[n+36]='card'..card
        entry('hold',peek(1))
    elseif cmd==0x15 then
        entry('battle',peek(1))
        if battle then shots[n+300]='formation' stop=n+310 return end
        if peek(1)==4 then emu.stop(0) return end
        -- Skip the first two battles in this lettering fixture only.
        put(0x78,(pc+2)%256) put(0x79,((pc+2)//256)%256)
    end
end)
emu.addEventCallback(function()
    local key=press[n]
    if not warp then
        if n>=120 and n<300 and n%30<4 then key='start'
        elseif n>=330 and n<334 then key='a'
        elseif n>=540 and n<820 and n%30<4 then key=n>=600 and n<690 and 'start' or 'a' end
    end
    if key then emu.setInput({[key]=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    n=tick()
    if shots[n] then
        local out=assert(io.open(root..shots[n]..'.png','wb'))
        out:write(emu.takeScreenshot()) out:close()
    end
    if n==stop then entry('done',string.format('%04X %02X %02X',word(0xd51b),read(0x77),read(0xd599))) emu.stop(0) end
    if n>=3400 then fail('Training timeout') end
end,emu.eventType.endFrame)
end
