-- Study Mesen screenshot timing without changing the battle fixture.
local root=assert(os.getenv("RS_OUT")).."/"
local t=10400
local function save(name,data)
    local f=assert(io.open(root..name,"wb"))
    f:write(data) f:close()
end
local function read(space,n)
    local buf={}
    for i=1,n do buf[i]=string.char(emu.read(i-1,space)) end
    return table.concat(buf)
end
emu.addEventCallback(function()
    t=t+1
    local offset=root:find("/shift/")and 1 or 0
    if (t>=10584-offset and t<=10599) or (t>=13190-offset and t<=13200) then
        save(t..".png",emu.takeScreenshot())
        save(t..".bin",read(emu.memType.snesVideoRam,65536)..read(emu.memType.snesSpriteRam,544)
             ..read(emu.memType.snesCgRam,512))
    end
end,emu.eventType.endFrame)
local script=root:find("/reject/")and "redwood_reject.lua"or "redwood_actions.lua"
if root:find("/native/") then script="redwood_caldawing.lua" end
if root:find("/third/") then script="dogwood_faye.lua" end
dofile(assert(os.getenv("RS_OPENING")):gsub("opening%.lua$",script))
