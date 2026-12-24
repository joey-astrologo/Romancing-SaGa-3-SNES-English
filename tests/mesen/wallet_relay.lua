-- Replay the zero-payment exit and record the native FE:ED55 list search.
local log=assert(io.open(assert(os.getenv("RS_OUT")).."/lookup.tsv","w"))
emu.addMemoryCallback(function(address,value)
    local cpu=emu.getState()
    if cpu["cpu.k"]~=0xfe or cpu["cpu.pc"]~=0xed59 then return end
    local key=emu.read(cpu["cpu.d"]+0x46,emu.memType.snesWorkRam)
    log:write(string.format("%d %06X %02X %02X\n",cpu.masterClock,address,value,key))
    log:flush()
end,emu.callbackType.read,0xfe9fb2,0xfe9ff0,emu.cpuType.snes,emu.memType.snesMemory)
dofile(assert(os.getenv("RS_TEST")).."/wallet_english.lua")
