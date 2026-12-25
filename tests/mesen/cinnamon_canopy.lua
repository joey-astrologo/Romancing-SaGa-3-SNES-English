-- Collect previously presented frames without forcing a video RAM read each frame.
local root=assert(os.getenv("RS_OUT")).."/"
local t=10400
emu.addEventCallback(function()
    t=t+1
    if t>=13120 then
        local f=assert(io.open(root..t..".png","wb"))
        f:write(emu.takeScreenshot())
        f:close()
    end
end,emu.eventType.endFrame)
dofile((assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","redwood_caldawing.lua")))
