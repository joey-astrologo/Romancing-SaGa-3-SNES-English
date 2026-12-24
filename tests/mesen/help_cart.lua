-- Observe the actual native uploader. Help text is supplied solely by the ROM.
HELP_CART=true
local frame=13300
local root=assert(os.getenv("RS_OUT")).."/"
local log=assert(io.open(root.."transfer.tsv","w"))
local function w(x)
    local ram=emu.memType.snesWorkRam
    return emu.read(x,ram)+256*emu.read(x+1,ram)
end
local function entry(s)
    log:write(frame," ",s,"\n")
    log:flush()
end
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0xc5f4dc,function() entry(string.format("upload %04x %04x",w(0x3728),w(0x372a))) end)
hook(0x456233,function() entry("cancel") end)
local count=0
local unexpected=0
emu.addMemoryCallback(function(addr)
    if frame<13620 then return end
    local state=emu.getState()
    if state["cpu.k"]~=0xc5 or state["cpu.pc"]~=0xf4e1 or addr~=0x7e372c+count%1408 then
        unexpected=unexpected+1
    end
    count=count+1
end,emu.callbackType.read,0x7e372c,0x7e3cab,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
    frame=frame+1
    if frame==15630 then entry(string.format("reads %d %d",count,unexpected)) end
end,emu.eventType.endFrame)
dofile((assert(os.getenv("RS_OPENING")):gsub("opening.lua","help_paging.lua")))
