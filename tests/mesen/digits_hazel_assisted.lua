-- This additional display-only trial exercises low LP and both warning palettes.
local frame=0
local values={{0,10},{3,12},{4,12},{5,12},{89,99},{7,7}}
dofile(assert(os.getenv("RS_OPENING")):gsub("opening.lua","digits_hazel.lua"))
emu.addEventCallback(function()
    frame=frame+1
    if frame==13430 then
        for i,pair in ipairs(values) do
            for j,v in ipairs(pair) do
                emu.write(0xf017+(i-1)*128+j,v,emu.memType.snesWorkRam)
            end
        end
    end
end,emu.eventType.endFrame)
