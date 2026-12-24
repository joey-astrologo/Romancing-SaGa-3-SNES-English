-- Isolated exercise of the renderer reached by the fixture reset vector.
local root=assert(os.getenv("RS_OUT")).."/"
local out=assert(io.open(root.."tiles.bin","wb"))
local function read(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return read(a)+256*read(a+1) end
local hp=0
emu.addMemoryCallback(function()
    local state=emu.getState()
    assert(state["cpu.x"]==hp and state["cpu.y"]==65534 and state["cpu.sp"]==0x1fff)
    assert(word(0x640)==0xa55a and word(0x2ca6)==0xa55a and word(0x2d28)==0xa55a)
    local bytes={}
    for n=0,127 do bytes[n+1]=string.char(read(0x2ca8+n)) end
    out:write(table.concat(bytes))
    hp=hp+1
    if hp==1001 then
        out:close()
        emu.stop(0)
    end
end,emu.callbackType.exec,0x008032,0x008032,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
    if emu.getState()["frameCount"]>250 then emu.stop(1) end
end,emu.eventType.endFrame)
