-- Scanline writes which position BG3. Use the same temporary selection,
-- end after the cursor appears. No input or RAM adjustments of our own.
local path=assert(os.getenv("RS_OUT")).."/"
local f=assert(io.open(path.."scroll.tsv","w"))
local t=10400
local function scroll(a,v)
    if t>=10568 and t<10598 then
        local s=emu.getState()
        f:write(string.format("%d %d %04X %02X\n",t,s["ppu.scanline"],a,v))
    end
end
emu.addMemoryCallback(scroll,emu.callbackType.write,0x2111,0x2112,emu.cpuType.snes,emu.memType.snesMemory)
dofile((assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","yew_magic.lua")))
emu.addEventCallback(function()
    t=t+1
    if t==10610 then f:close();emu.stop(0)end
end,emu.eventType.endFrame)
