-- Assisted display values only. The controller-only route never writes WRAM.
local frame=0
local values={{0,9},{2,10},{9,99},{10,100},{99,199},{255,255}}
dofile(assert(os.getenv("RS_OPENING")):gsub("opening.lua","digits_rowan.lua"))
emu.addEventCallback(function()
    frame=frame+1
    if frame==13430 then
        for i,pair in ipairs(values) do
            for j,v in ipairs(pair) do
                emu.write(0xf019+(i-1)*128+j,v,emu.memType.snesWorkRam)
            end
        end
    end
end,emu.eventType.endFrame)
