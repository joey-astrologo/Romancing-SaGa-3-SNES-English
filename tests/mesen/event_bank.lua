-- Cover the full new 32 KiB range, its mode exclusion, the old locations
-- (including still-live neighbors) and the two out-of-range endpoints.
local out = assert(io.open(os.getenv("RS_OUT").."/routes.bin","wb"))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function write(addr,value)
    emu.write(addr,value%256,emu.memType.snesWorkRam)
end
local i,pending = 0,false
hook(0xC01C20,function()
    assert(not pending)
    if i==73730 then
        out:close()
        emu.stop(0)
        return
    end
    local bank,cursor=0x42,1+i%32768
    if i>=73728 then
        cursor=(i==73728 and 0 or 0x8001)
    elseif i>=65536 then
        bank,cursor=0xE1,0x6001+i-65536
    end
    write(0x78,cursor)
    write(0x79,cursor//256)
    write(0x7A,bank)
    write(0x8D,i>=32768 and i<65536 and 16 or 0)
    write(0x8E,0)
    pending=true
end)
local function result(english)
    local cpu=emu.getState()
    assert(pending and cpu["cpu.sp"]==0x1FFF and cpu["cpu.x"]==0xA55A and cpu["cpu.y"]==0x5AA5)
    assert((cpu["cpu.ps"] & 0x30)==(english and 0 or 0x20))
    out:write(english and "1" or "0")
    i,pending=i+1,false
end
hook(0xFA5B10,function() result(false) end)
hook(0xFA5C1C,function() result(true) end)
