-- Reuse the actual menu inputs and actor change from the speed study.
HELP_CART=true
local root=assert(os.getenv("RS_OUT")).."/"
local frame=13300
local log=assert(io.open(root.."audit.tsv","w"))
local function hook(pc,label)
    emu.addMemoryCallback(function()log:write(frame," ",label,"\n");log:flush()end,
        emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0x456379,"upload")
hook(0x456331,"cancel")
-- Additional modal idle loop uses the same 67 bytes as the main tick.
-- Accept its instruction addresses only if the explicit hook is installed.
local modal=emu.read(0xc53ec9,emu.memType.snesMemory,false)==0x22
if modal then
    for i=0,66 do
        assert(emu.read(0x456500+i,emu.memType.snesMemory,false)==emu.read(0x456100+i,emu.memType.snesMemory,false))
    end
end
local ops,bad,buffer=0,0,0
for _,kind in ipairs({"read","write"})do
    emu.addMemoryCallback(function()
        local state=emu.getState()
        if state["cpu.k"]~=0x45 or state["cpu.pc"]<0x6000 or state["cpu.pc"]>=(modal and 0x6543 or 0x6500) then bad=bad+1 end
        ops=ops+1
    end,emu.callbackType[kind],0x7e3d97,0x7e3d9a,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addMemoryCallback(function()
        if frame>=13620 then buffer=buffer+1 end
    end,emu.callbackType[kind],0x7e372c,0x7e3cab,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function()
    frame=frame+1
    if frame==15630 then log:write(string.format("%d audit %d %d %d\n",frame,ops,bad,buffer));log:close()end
end,emu.eventType.endFrame)
dofile((assert(os.getenv("RS_OPENING")):gsub("opening.lua","help_paging.lua")))
