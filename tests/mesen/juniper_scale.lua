-- Replay an alternate item after the natural drop roll, before inventory insertion.
local root=assert(os.getenv("RS_OUT"))
local item=assert(({fish=0xdb,dragon=0xdc,other=0x06})[root:match("/([^/]+)/[^/]+$")])
local pc=0xc2e0be
emu.addMemoryCallback(function()
    assert(emu.read(0x946,emu.memType.snesWorkRam)==5)
    emu.write(0x946,item,emu.memType.snesWorkRam)
end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
dofile(assert(os.getenv("RS_OPENING")):gsub("opening.lua","juniper_drop.lua"))
