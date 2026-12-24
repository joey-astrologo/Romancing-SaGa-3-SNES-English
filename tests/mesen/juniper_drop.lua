-- Observe the first forest battle without changing random draws or inventory.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local function read(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return read(a)+256*read(a+1) end
local log=assert(io.open(root.."reward.tsv","w"))
local function record(pc)
    log:write(string.format("%d %06X %04X %04X %04X %02X %04X %04X %04X\n",
        frame,pc,word(0x914),word(0x9b8),word(0x946),read(0x9bf),word(0x1920),word(0xf32a),word(0xf30a)))
    log:flush()
end
for _,pc in ipairs({0xc2dbe6,0xc2dc7c,0xc2dcc7,0xc2dd25,0xc2cdde,0xc2cde2,
    0xc2e09c,0xc2e0bc,0xc2e0be,0xc2e0c1,0xc2e0c4,0xc2cc78,0xc2cca4,0xc237cb,0xc2380b}) do
    emu.addMemoryCallback(function()record(pc)end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local panel=assert(io.open(root.."panel.tsv","w"))
for _,pc in ipairs({0xc2cee6,0xd8de74,0xd8de9b,0x452000,0xd8deeb,0xc2ceea}) do
    emu.addMemoryCallback(function()
        panel:write(string.format("%d %06X %02X%04X %04X %04X %02X %04X\n",frame,pc,
            read(0x9ac),word(0x9aa),word(0x97e),word(0x980),read(0x946),word(0xf32a)))
        panel:flush()
    end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(os.getenv("RS_OPENING")))
emu.addEventCallback(function()
    frame=frame+1
    if frame%60==0 then record(0) end
    if frame>=12784 and frame<=13136 and frame%8==0 then
        local f=assert(io.open(root..frame..".png","wb"))
        f:write(emu.takeScreenshot())
        f:close()
    end
end,emu.eventType.endFrame)
