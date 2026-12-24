-- Paired Skills and Spells observer. Only assisted loadouts and ordinary
-- controller inputs are supplied by Lua. The cartridge owns every page.
HELP_CART=true
local root=assert(os.getenv("RS_OUT")).."/"
local frame=13300
local skill=root:find("/skills/")~=nil
local other=root:find("/other/")~=nil
local ram=emu.memType.snesWorkRam
local log=assert(io.open(root.."audit.tsv","w"))
local function w(x)return emu.read(x,ram)+256*emu.read(x+1,ram)end
local function entry(text)log:write(frame," ",text,"\n");log:flush()end
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0xc5f4dc,function()entry(string.format("upload %04x %d",w(0x3728),w(0x372a)))end)
hook(0x456343,function()entry("cancel")end)
hook(0x4563c0,function()entry("initialize")end)
hook(0x456274,function()entry("clear")end)
local writes,reads,foreign,ops,bad=0,0,0,0,0
local size=(skill and not other) and 1408 or 1280
for _,kind in ipairs({"read","write"}) do
    emu.addMemoryCallback(function(addr)
        local state=emu.getState()
        if state["cpu.k"]~=0x45 or state["cpu.pc"]<0x6000 or state["cpu.pc"]>=0x6400 then
            foreign=foreign+1
        end
        ops=ops+1
    end,emu.callbackType[kind],0x7e3d97,0x7e3d99,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addMemoryCallback(function(addr)
        if frame<13620 then return end
        local state=emu.getState()
        local write=kind=="write"
        if state["cpu.k"]~=(write and 0x45 or 0xc5) or
           state["cpu.pc"]~=(write and 0x6152 or 0xf4e1) or
           addr~=0x7e372c+(write and writes or reads)%size then bad=bad+1 end
        if write then writes=writes+1 else reads=reads+1 end
    end,emu.callbackType[kind],0x7e372c,0x7e3cab,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function()
    frame=frame+1
    if other and frame==13611 then
        for _,base in ipairs(skill and {0xf200,0xf180} or {0xf180,0xf100}) do
            for j,k in ipairs(skill and {83,82} or {203,208}) do
                emu.write(base+(skill and 0x36 or 0x3e)+j,k,ram)
            end
        end
    end
    if frame==15630 then
        entry(string.format("clock %d %d",ops,foreign))
        entry(string.format("buffer %d %d %d",writes,reads,bad))
        log:close()
    end
end,emu.eventType.endFrame)
dofile((assert(os.getenv("RS_OPENING")):gsub("opening.lua","help_paging.lua")))
-- Also leave the actor picker to check release of the temporary timer.
emu.addEventCallback(function()
    local back=skill and 15620 or 15600
    if frame>=back and frame<back+4 then emu.setInput({b=true},0) end
end,emu.eventType.inputPolled)
