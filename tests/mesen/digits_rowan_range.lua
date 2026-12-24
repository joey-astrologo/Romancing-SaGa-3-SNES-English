-- Reset-only fixture. Each Tech slot sees every byte, including 0 and 255.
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
    for _,address in ipairs({0xf018+n,0xf01a+n}) do
        write(address,n)
        write(address+1,255-n)
    end
    for _,addr in ipairs({0x2da6,0x2fa8}) do
        write(addr,0x5a)
        write(addr+1,0xa5)
    end
end)
hook(0x008032,function()
    local state=emu.getState()
    assert(state["cpu.x"]==n and state["cpu.y"]==65534 and state["cpu.sp"]==0x1fff)
    assert(word(0x640)==0xa55a and word(0x2ca6)==0xa55a and word(0x2d28)==0xa55a)
    assert(word(0x2da6)==0xa55a and word(0x2fa8)==0xa55a and word(0x610)==67)
    assert(word(0x4003)==0x4915 and word(0x4012)==0x4919 and word(0x4021)==255)
    local bytes={}
    for _,section in ipairs({{0x2ca8,128},{0x2da8,512},{0x4003,30}}) do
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
