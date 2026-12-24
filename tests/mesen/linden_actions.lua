-- Additional observers for the five opening forest formations.
local root=assert(os.getenv("RS_OUT")).."/"
local function read(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return read(a)+256*read(a+1) end
local function dump(file,first,n,kind)
    local f=assert(io.open(root..file,"wb"))
    local bytes={}
    for k=1,n do bytes[k]=string.char(emu.read(first+k-1,kind or emu.memType.snesWorkRam)) end
    f:write(table.concat(bytes)) f:close()
end
local f=assert(io.open(root.."actions.tsv","w"))
local tick=9800
local n=0
local function record(pc)
    if pc==0xc2cc78 then n=n+1 end
    local ptr=word(0x99e)
    f:write(string.format("%d %06X %02X%04X %04X %04X %04X %02X %04X %d\n",
        tick,pc,read(0x9ac),word(0x9aa),word(0x97e),word(0x980),ptr,read(ptr+8),word(0x1920),emu.getState().masterClock))
    f:flush()
    dump(n.."-"..string.format("%06X",pc)..".bin",0x8200,2048)
end
for _,pc in ipairs({0xc2cc78,0xc2cc7c,0xc2cca4}) do
    emu.addMemoryCallback(function()record(pc)end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function()
    tick=tick+1
    if tick==11112 or tick==11120 or tick==10990 or tick==11350 then
        dump(tick.."-vram.bin",0,65536,emu.memType.snesVideoRam)
        local shot=assert(io.open(root..tick..".png","wb"))
        shot:write(emu.takeScreenshot()) shot:close()
    end
end,emu.eventType.endFrame)
dofile(assert(os.getenv("RS_TEST")).."/aspen_cases.lua")
