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
local inn=tonumber(os.getenv("RS_INN_LIMIT")) or 0
local specs={{0xfc,0x3107,0x31d8,0xb40,0},{0xfc,0x3239,0x327d,0xb4b,0},
        {0xfc,0x3287,0x32c7,0x85d,0},{0xfb,0x3408,0x3460,0x494,2},{0xfb,0x1c58,0x1c72,0x43d,0}}
if inn>0 then table.insert(specs,{0xfc,0x55b5,0x5628,0x8f9,1}) end
if os.getenv("RS_HOME_TEST")=="1" then table.insert(specs,{0xfb,0x68e3,0x6924,0x532,0}) end
for _,spec in ipairs(specs) do
    local bank,pc,lim,ev,depth=table.unpack(spec)
    for b=0,255 do push(b,pc,lim,ev,depth) end
    for _,d in ipairs({-2,-1,1,2}) do
        push(bank,pc+d,lim,ev,depth)
        push(bank,pc,lim+d,ev,depth)
        push(bank,pc,lim,ev+d,depth)
        push(bank,pc,lim,ev,(depth+d)%256)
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
    if path=="duty" or path=="menu" then
        local menu=path=="menu"
        assert(s["cpu.x"]==0x56 and emu.read(0x7a,ram)==0x53)
        assert(word(0x78)==(menu and 0x6464 or 0x6d20))
        assert(word(0x7b)==(menu and 0x6547 or 0x6d7c))
    elseif path=="home" then
        assert(s["cpu.x"]==0x56 and word(0x78)==0x425b and word(0x7b)==0x4340 and emu.read(0x7a,ram)==0x53)
    elseif path=="inn" then
        assert(s["cpu.x"]==0x48 and word(0x78)==0xca61 and word(0x7b)==inn and emu.read(0x7a,ram)==0x53)
    elseif path=="report" then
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
hook(0xc02095,function() finish(({[0x2800]="radom",[0x3400]="victory",[0x6464]="menu",[0x6d20]="duty",[0x425b]="home"})[word(0x78)]) end)
hook(0xc01c7a,function() finish("report") end)
if inn>0 then hook(0xc02285,function() finish("inn") end) end
