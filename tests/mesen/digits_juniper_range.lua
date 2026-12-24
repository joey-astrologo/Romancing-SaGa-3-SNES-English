-- Exhaustive CPU fixture only. Set independent MP, WP, and LP inputs.
local root=assert(os.getenv("RS_OUT")).."/"
local out=assert(io.open(root.."tiles.bin","wb"))
local function read(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return read(a)+256*read(a+1) end
local function write(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
local n=0
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0x00802e,function()
    for i,v in ipairs({n,255-n,255-n,n,n,255-n}) do write(0xf017+n+i,v) end
    for _,addr in ipairs({0x2d66,0x3068,0x4041}) do
        write(addr,0x5a)
        write(addr+1,0xa5)
    end
end)
hook(0x008032,function()
    local state=emu.getState()
    assert(state["cpu.x"]==n and state["cpu.y"]==65534 and state["cpu.sp"]==0x1fff)
    assert(word(0x640)==0xa55a and word(0x2ca6)==0xa55a and word(0x2d28)==0xa55a)
    assert(word(0x2d66)==0xa55a and word(0x3068)==0xa55a and word(0x4041)==0xa55a)
    assert(word(0x610)==97 and word(0x403f)==255)
    local bytes={}
    for _,section in ipairs({{0x2ca8,128},{0x2da8,704},{0x2d68,64},{0x3fde,99}}) do
        for i=0,section[2]-1 do bytes[#bytes+1]=string.char(read(section[1]+i)) end
    end
    out:write(table.concat(bytes))
    n=n+1
    if n==256 then
        out:close()
        emu.stop(0)
    end
end)
emu.addEventCallback(function()
    if emu.getState()["frameCount"]>250 then emu.stop(1) end
end,emu.eventType.endFrame)
