-- Reuse the three assisted action panel timings. Only the third actor
-- changes, to match the observed Monika encounter.
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","dogwood_sylvan.lua")
local f=assert(io.open(path,"rb"))
local text=f:read("*all")
f:close()
local script,n=text:gsub("0x35b2,0x1588","0x35b2,0x1597")
assert(n==1)
-- Mesen can return a different frame of the moving light through the
-- canopy for a screenshot. Record native display data at the fixed tick.
local extra=[[
script=script:gsub('save%("end.png",emu.takeScreenshot%(%)%)',function(match)
    return match..[=[
        local s=emu.getState()
        save("end.bin",dump(0,65536,emu.memType.snesVideoRam)..dump(0,544,emu.memType.snesSpriteRam)
            ..dump(0,512,emu.memType.snesCgRam)..tostring(s.masterClock))
    ]=]
end)
]]
script,n=script:gsub("assert%(load%(script%)%)%(%)",function()return extra.."assert(load(script))()"end)
assert(n==1)
assert(load(script))()
