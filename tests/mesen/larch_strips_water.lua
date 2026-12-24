-- Collect adjacent presentations on Water of Life using the same inputs.
dofile((assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","ash_actions.lua")))
local t=10400
local dir=assert(os.getenv("RS_OUT")).."/"
emu.addEventCallback(function()
    t=t+1
    if t>=10592 and t<=10602 then
        local file=assert(io.open(dir..t..".png","wb"))
        file:write(emu.takeScreenshot());file:close()
    end
    if t==10603 then emu.stop(0) end
end,emu.eventType.endFrame)
