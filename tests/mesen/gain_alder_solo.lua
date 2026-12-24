-- Replay the unchanged Linden setup with the random draws visible.
dofile(assert(os.getenv("RS_TEST")).."/gain_linden.lua")
local rng=assert(io.open(assert(os.getenv("RS_OUT")).."/rng.tsv","w"))
local function r(a) return emu.read(a,emu.memType.snesWorkRam) end
local function w(a) return r(a)+256*r(a+1) end
for _,pc in ipairs({0xc2dbe6,0xc2dd82,0xc2dd92,0xc2ce3b,0xc2ce3f,0xc2dc7c,
                     0xc2dcc7,0xc2dd25,0xc2e09c,0xc2cee6,0xc2ceea}) do
    emu.addMemoryCallback(function()
        rng:write(string.format("%06X %04X %04X %02X %02X\n",
            pc,w(0x9b8),w(0x914),r(0x9bf),r(0x93d)))
        rng:flush()
    end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
