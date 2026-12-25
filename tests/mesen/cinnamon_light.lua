-- Extra samples establish which of the last four Defend pictures Mesen presented.
local d=assert(os.getenv("RS_OUT")).."/"
local tick=10400
local offset=d:find("/shift/")and 1 or 0
local function dump(space,n)
    local a={}
    for i=1,n do a[i]=string.char(emu.read(i-1,space)) end
    return table.concat(a)
end
local function save(name,bytes)
    local f=assert(io.open(d..name,"wb"))
    f:write(bytes) f:close()
end
emu.addEventCallback(function()
    tick=tick+1
    if tick>=13190-offset then
        save(tick..".png",emu.takeScreenshot())
        save(tick..".bin",dump(emu.memType.snesVideoRam,65536)..dump(emu.memType.snesSpriteRam,544)
            ..dump(emu.memType.snesCgRam,512))
    end
end,emu.eventType.endFrame)
dofile(assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","cinnamon_impale.lua"))
