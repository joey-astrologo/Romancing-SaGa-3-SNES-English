-- Keep the normal Julian controls and watch cartridge reads through Equipment.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local opening=assert(os.getenv("RS_OPENING"))
dofile(opening)
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(opening:gsub("opening.lua","menu_watch.lua"))(root,hook,nil,nil,function()return frame end,true)
emu.addEventCallback(function() frame=frame+1 end,emu.eventType.endFrame)
