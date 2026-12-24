-- Reuse the instrumented Larch routes. Also check the under-four-cell
-- command gate before it branches to the native return.
local path=assert(os.getenv("RS_OUT")).."/"
local slot=assert(tonumber(path:match("/(%x%x)/$"),16))
local file=assert(io.open(path.."gate.tsv","w"))
for _,pc in ipairs({0xffe61b,0xffe63d,0x5b5800,0x5b5900})do
    emu.addMemoryCallback(function()
        local function w(a)return emu.read(a,emu.memType.snesWorkRam)+256*emu.read(a+1,emu.memType.snesWorkRam)end
        if w(0x9aa)==0x27c0+10*slot then
            local s=emu.getState()
            file:write(string.format("%06X %04X %04X %04X %04X %04X\n",pc,w(0x97e),w(0x980),w(0x99e),w(0x1672),s["cpu.a"]))
            file:flush()
        end
    end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile((assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","larch_strips.lua")))
