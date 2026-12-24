-- Enter the existing 4F 5C selector. Stop at its four continuations.
local out=assert(io.open(os.getenv("RS_OUT").."/paths.txt","w"))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local ram=emu.memType.snesWorkRam
local function put(p,v)
    emu.write(p,v%256,ram)
end
local function pair(p,v)
    put(p,v)
    put(p+1,v//256)
end
local function word(p)
    return emu.read(p,ram)+256*emu.read(p+1,ram)
end
local cases={}
local function push(bank,address,limit,event,depth)
    table.insert(cases,{bank,address,limit,event,depth})
end
for _,triple in ipairs({{0x3107,0x31d8,0xb40},{0x3239,0x327d,0xb4b},{0x3287,0x32c7,0x85d}}) do
    local pc,lim,ev=table.unpack(triple)
    for b=0,255 do push(b,pc,lim,ev,0) end
    for _,d in ipairs({-2,-1,1,2}) do
        push(0xfc,pc+d,lim,ev,0)
        push(0xfc,pc,lim+d,ev,0)
        push(0xfc,pc,lim,ev+d,0)
        push(0xfc,pc,lim,ev,d%256)
    end
end
local i=0
local pending=false
hook(0xc01c20,function()
    assert(not pending)
    i=i+1
    if not cases[i] then
        out:close()
        emu.stop(0)
        return
    end
    local bank,pc,limit,event,depth=table.unpack(cases[i])
    pair(0x78,pc)
    put(0x7a,bank)
    pair(0x7b,limit)
    pair(0xd51b,event)
    put(0x77,depth)
    pending=true
end)
local function finish(path)
    local s=emu.getState()
    assert(pending and s["cpu.sp"]==0x1fff and s["cpu.y"]==0x5aa5 and (s["cpu.ps"]&0x30)==0x20)
    local bank,pc,limit,event,depth=table.unpack(cases[i])
    assert(word(0xd51b)==event and emu.read(0x77,ram)==depth)
    if path=="report" then
        assert(s["cpu.x"]==0xb8 and word(0x78)==0x2fff and word(0x7b)==0x3118 and emu.read(0x7a,ram)==0x53)
    elseif path=="victory" then
        assert(s["cpu.x"]==0x56 and word(0x78)==0x3400 and word(0x7b)==0x3480 and emu.read(0x7a,ram)==0x53)
    elseif path=="radom" then
        assert(s["cpu.x"]==0x56 and word(0x78)==0x2800 and word(0x7b)==0x2a6c and emu.read(0x7a,ram)==0x53)
    else
        assert(s["cpu.x"]==0xb8 and word(0x78)==pc and word(0x7b)==limit and emu.read(0x7a,ram)==bank)
    end
    out:write(path.."\n")
    pending=false
end
hook(0xc01c8c,function() finish("stock") end)
hook(0x542206,function() finish("sinon") end)
hook(0xc02095,function() finish(word(0x78)==0x2800 and "radom" or "victory") end)
hook(0xc01c7a,function() finish("report") end)
