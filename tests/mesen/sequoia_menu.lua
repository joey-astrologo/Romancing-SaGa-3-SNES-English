-- Observe the page compare after the Skills repair skips the old accumulator load.
local folder=assert(os.getenv('RS_OUT'))..'/'
local log=assert(io.open(folder..'dispatch.tsv','w'))
local frame=0
local function byte(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return byte(a)+256*byte(a+1) end
emu.addEventCallback(function() frame=frame+1 end,emu.eventType.endFrame)
for _,pc in ipairs({0x5dfcb3,0x5da279,0x5dfcb0,0x5dfc00}) do
    emu.addMemoryCallback(function()
        if frame>=13438 then
            log:write(string.format('%d %06X %02X %02X %02X %04X %04X %04X %04X\n',frame,pc,
                byte(0x6d6),byte(0x6d7),byte(0x3d7f),word(0x2b24),word(0x2b26),word(0x3728),word(0x372a)))
            log:flush()
        end
    end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile((assert(os.getenv('RS_OPENING')):gsub('opening.lua$','larch_levels.lua')))
