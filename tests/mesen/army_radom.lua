-- Enter the existing 4F 5C selector. Stop at its three continuations.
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
for b=0,255 do push(b,0x3107,0x31d8,0xb40,0) end
for _,p in ipairs({0,0x3106,0x3108,0xffff}) do push(0xfc,p,0x31d8,0xb40,0) end
for _,p in ipairs({0,0x31d7,0x31d9,0xffff}) do push(0xfc,0x3107,p,0xb40,0) end
for _,p in ipairs({0,0x85b,0xb3f,0xb41}) do push(0xfc,0x3107,0x31d8,p,0) end
for _,p in ipairs({1,2,3,255}) do push(0xfc,0x3107,0x31d8,0xb40,p) end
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
        assert(s["cpu.x"]==0x56 and word(0x78)==0x2800 and word(0x7b)==0x2a6c and emu.read(0x7a,ram)==0x53)
    else
        assert(s["cpu.x"]==0xb8 and word(0x78)==pc and word(0x7b)==limit and emu.read(0x7a,ram)==bank)
    end
    out:write(path.."\n")
    pending=false
end
hook(0xc01c8c,function() finish("stock") end)
hook(0x542206,function() finish("sinon") end)
hook(0xc02095,function() finish("report") end)
