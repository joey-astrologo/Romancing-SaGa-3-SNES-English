-- Julian's cold opening. Make a private checkpoint before the field menu.
local frame=0
local saved=false
dofile(assert(os.getenv("RS_OPENING")))
local root=assert(os.getenv("RS_OUT")).."/"
emu.addMemoryCallback(function()
    if frame==13300 and not saved then
        saved=true
        local f=assert(io.open(root.."start.mss","wb"))
        f:write(emu.createSavestate())
        f:close()
    end
end,emu.callbackType.exec,0x00FF07,0x00FF07,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()frame=frame+1 end,emu.eventType.endFrame)
