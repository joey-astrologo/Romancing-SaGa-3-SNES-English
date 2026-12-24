-- Full bank 44, excluded modes, retired ED addresses and both potential
-- aliases of the unallocated EF overflow bitmap.
local out=assert(io.open(os.getenv("RS_OUT").."/routes.bin","wb"))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function write(addr,value)
    emu.write(addr,value%256,emu.memType.snesWorkRam)
end
local ranges={{0x44,0,65536,0},{0x44,0x5c01,9216,16},{0xed,0x5c01,9216,0},
              {0xef,0x8801,1536,0},{0x43,0x8801,1536,0}}
if os.getenv("RS_EF_EXTRA")=="1" then table.insert(ranges,{0xef,0x8801,1536,16}) end
if os.getenv("RS_ARRIVAL_MARKERS")=="1" then
    -- Full bank 53, unallocated bank 55 and both neighbors.
    ranges={{0x53,0,65536,0},{0x53,0,32769,16},{0x55,0,65536,0},
            {0x52,0,32769,0},{0x54,0,32769,0}}
end
local i,j,pending=1,0,false
hook(0xC01C20,function()
    assert(not pending)
    if not ranges[i] then
        out:close()
        emu.stop(0)
        return
    end
    local bank,start,count,mode=table.unpack(ranges[i])
    write(0x78,start+j)
    write(0x79,(start+j)//256)
    write(0x7a,bank)
    write(0x8d,mode)
    write(0x8e,0)
    j=j+1
    if j==count then i,j=i+1,0 end
    pending=true
end)
local function result(english)
    local cpu=emu.getState()
    assert(pending and cpu["cpu.sp"]==0x1FFF and cpu["cpu.x"]==0xA55A and cpu["cpu.y"]==0x5AA5)
    assert((cpu["cpu.ps"] & 0x30)==(english and 0 or 0x20))
    out:write(english and "1" or "0")
    pending=false
end
hook(0xFA5B10,function() result(false) end)
hook(0xFA5C1C,function() result(true) end)
