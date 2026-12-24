-- Check the overflow dispatcher's three disjoint ranges, including both
-- boundaries, mode exclusions and cross-bank aliases, with full CPU state.
local folder = os.getenv("RS_OUT")
local out = assert(io.open(folder.."/routes.bin","wb"))
local function hook(address,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,address,address,emu.cpuType.snes,emu.memType.snesMemory)
end
local function write(addr,value)
    emu.write(addr,value%256,emu.memType.snesWorkRam)
end
local i,j,phase,pending = 1,0,0,false
local ranges = {{0xE1,0xAA00,1536},{0xED,0x5C00,1024},{0xEF,0x8800,1536}}
hook(0xC01C20,function()
    assert(not pending)
    if phase==3 then
        out:close()
        emu.stop(0)
        return
    end
    local bank,start,length = table.unpack(ranges[i])
    local pos = start+j
    write(0x78,pos)
    write(0x79,pos//256)
    write(0x7A,phase==2 and 0x7E or bank)
    write(0x8D,phase==1 and 16 or 0)
    write(0x8E,0)
    j = j+1
    if j==length+2 then
        i,j = i+1,0
        if i==4 then i,phase = 1,phase+1 end
    end
    pending = true
end)
local function result(english)
    local cpu = emu.getState()
    assert(pending and cpu["cpu.sp"]==0x1FFF and cpu["cpu.x"]==0xA55A and cpu["cpu.y"]==0x5AA5)
    assert((cpu["cpu.ps"] & 0x30)==(english and 0 or 0x20))
    out:write(english and "1" or "0")
    pending = false
end
hook(0xFA5B10,function() result(false) end)
hook(0xFA5C1C,function() result(true) end)
