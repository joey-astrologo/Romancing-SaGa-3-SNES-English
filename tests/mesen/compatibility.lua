-- Opening replay observer. Do not write game memory or supply additional input.
return function(root,hook,read,word,frame)
    dofile(assert(os.getenv("RS_COMPAT_WINDOWS")))(root,hook,read,word,frame)
    local file = assert(io.open(root.."storage.tsv","w"))
    local selecting, routing = false, false
    hook(0xFA58E0,function() selecting=true end)
    hook(0xC01B8A,function() selecting=false end)
    hook(0xEDFE00,function() routing=true end)
    for _,addr in ipairs({0xFA5B10,0xFA5C1C}) do hook(addr,function() routing=false end) end
    local function record(kind,addr)
        file:write(string.format("%d %s %06X %02X%04X %04X %d %d\n",frame(),kind,addr,
            read(0x7A),word(0x78),word(0x7B),selecting and 1 or 0,routing and 1 or 0))
    end
    local function watch(first,last)
        local function observe(addr) record("read",addr) end
        local function execute(addr) record("exec",addr) end
        emu.addMemoryCallback(observe,emu.callbackType.read,first,last,emu.cpuType.snes,emu.memType.snesMemory)
        emu.addMemoryCallback(execute,emu.callbackType.exec,first,last,emu.cpuType.snes,emu.memType.snesMemory)
    end
    -- HiROM lower-half ROM banks have just one mirror. The upper halves
    -- also map in banks 00-3F and 80-BF.
    for _,bank in ipairs({0x61,0x6D,0x6F,0xE1,0xED,0xEF}) do
        watch(bank*65536+0x6000,bank*65536+0x7FFF)
    end
    for _,bank in ipairs({0x2D,0x6D,0xAD,0xED}) do
        watch(bank*65536+0xDB00,bank*65536+0xFFFF)
    end
    if os.getenv("RS_CAMP_EXTENSION")=="1" then
        for _,mirror in ipairs({0x400000,0xC00000}) do
            watch(mirror+0x2D5FBF,mirror+0x2D5FFF)
            watch(mirror+0x215AC0,mirror+0x215B3F)
        end
    end
    if os.getenv("RS_INVENTORY_WATCH")=="1" then
        for _,mirror in ipairs({0,0x400000,0x800000,0xC00000}) do
            watch(mirror+0x04CF60,mirror+0x04FFFF)
            watch(mirror+0x05F960,mirror+0x05F9FF)
            watch(mirror+0x16A400,mirror+0x16A6FF)
            watch(mirror+0x05FA00,mirror+0x05FA8E)
            watch(mirror+0x05FB00,mirror+0x05FFFF)
            watch(mirror+0x2EE000,mirror+0x2EFFFF)
        end
    end
    emu.addEventCallback(function() file:flush() end,emu.eventType.endFrame)
end
