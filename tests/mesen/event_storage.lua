local out = assert(io.open(os.getenv("RS_OUT").."/decoded.bin","wb"))
local lengths = {}
for n in os.getenv("RS_LENGTHS"):gmatch("%d+") do lengths[#lengths+1] = tonumber(n) end
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local index = 1
local ram = emu.memType.snesWorkRam
hook(0xC01C25,function()
    emu.write(0x11fff,0x55,ram)
    emu.write(0x12000+lengths[index],0xaa,ram)
end)
hook(0xC01C20,function()
    local cpu = emu.getState()
    local n = lengths[index]
    assert(cpu["cpu.sp"]==0x1fff and cpu["cpu.y"]==n)
    assert(emu.read(0x11fff,ram)==0x55 and emu.read(0x12000+n,ram)==0xaa)
    out:write(string.pack("<I2I2",cpu["cpu.x"],n))
    for j=0,n-1 do out:write(string.char(emu.read(0x12000+j,ram))) end
    index = index+1
    if index>#lengths then out:close() emu.stop(0) end
end)
