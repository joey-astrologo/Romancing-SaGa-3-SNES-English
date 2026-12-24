-- In a disposable image, both exits return to the test loop before drawing.
local out = assert(io.open(os.getenv("RS_OUT").."/routes.bin","wb"))
local function hook(address, fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,address,address,emu.cpuType.snes,emu.memType.snesMemory)
end
local function write(address,value)
    emu.write(address,value%256,emu.memType.snesWorkRam)
end
local i, pending = 0, false
local banks = {0xE1,0xED,0xEF,0x7E}
hook(0xC01C20,function()
    assert(not pending)
    if i==5*8192+6 then
        out:close()
        emu.stop(0)
        return
    end
    local group = i//8192
    local bank = banks[group+1] or 0xED
    local pos = 0x6001+i%8192
    if group==5 then
        bank = banks[1+(i%6)//2]
        pos = i%2==0 and 0x6000 or 0x8001
    end
    write(0x78,pos)
    write(0x79,pos//256)
    write(0x7A,bank)
    write(0x8D,group==4 and 16 or 0)
    write(0x8E,0)
    pending = true
end)
local function result(english)
    local cpu = emu.getState()
    assert(pending and cpu["cpu.sp"]==0x1FFF and cpu["cpu.x"]==0xA55A and cpu["cpu.y"]==0x5AA5)
    assert((cpu["cpu.ps"] & 0x30)==(english and 0 or 0x20))
    out:write(english and "1" or "0")
    i,pending = i+1,false
end
hook(0xFA5B10,function() result(false) end)
hook(0xFA5C1C,function() result(true) end)
