-- Revisit the first command using this cartridge's own cold-boot state.
local root=assert(os.getenv("RS_OUT")).."/"
local case=assert(os.getenv("RS_CASE"))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
if case=="boot" then
    local frame=0
    local saved=false
    dofile(assert(os.getenv("RS_OPENING")))
    hook(0x00FF07,function()
        if frame==10400 and not saved then
            saved=true
            local f=assert(io.open(root.."10400.mss","wb"))
            f:write(emu.createSavestate())
            f:close()
        end
    end)
    emu.addEventCallback(function()frame=frame+1 end,emu.eventType.endFrame)
    return
end

local skill=({cross=19,riptide=20,backstab=21,monsoon=26})[case]
local direction=({sweep="right",punch="left"})[case]
local count=skill and 2 or case=="sweep" and 1 or 0
local t=10400
local log=assert(io.open(root.."rows.tsv","w"))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a)return r(a)+256*r(a+1)end
local function dump(name,a,n)
    local bytes={}
    for i=a,a+n-1 do bytes[#bytes+1]=string.char(r(i)) end
    local f=assert(io.open(root..name..".bin","wb"))
    f:write(table.concat(bytes))
    f:close()
end
local function shot(name)
    local f=assert(io.open(root..name..".png","wb"))
    f:write(emu.takeScreenshot())
    f:close()
end
hook(0x00FF00,function()
    local f=assert(io.open(os.getenv("RS_STATE"),"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
    assert(r(0x22B8)==17 and r(0xF238)==17)
    -- For alternate sword techniques, replace just the active combat copy
    -- of Artful Slash. Punch and Sweep need no changes.
    if skill then emu.write(0x22B8,skill,emu.memType.snesWorkRam) end
    dump("start",0x2280,128)
end)
local calls=0
local spoken=0
local function logdraw(pc)
    if t>10550 and pc~=0xC2CC1A and pc~=0xC2CC1E then return end
    log:write(string.format("%d %06X %02X%04X %04X %04X %02X\n",
        t,pc,r(0x9AC),w(0x9AA),w(0x97E),w(0x980),r(0x92A)))
    if pc==0xC2380B or pc==0xC23817 then
        if pc==0xC2380B then calls=calls+1 end
        dump(calls..(pc==0xC2380B and "-before" or "-after"),0x8A00+r(0x92A)*1024,1024)
    elseif pc==0xC2CC1A or pc==0xC2CC1E then
        dump(pc==0xC2CC1A and "before" or "after",0x9C00,1024)
        if pc==0xC2CC1E then spoken=t+16 end
    end
    log:flush()
end
for _,pc in ipairs({0xC2CC1A,0xC2CC1E,0xC2380B,0xC23817,0xC2384F}) do hook(pc,logdraw) end
emu.addEventCallback(function()
    local off=direction and 10530 or 10500
    if t<10499 then
        if t%30<4 then emu.setInput({a=true},0) end
    elseif direction and t>=10500 and t<10504 then emu.setInput({[direction]=true},0)
    elseif t>=off and t<off+20*count then
        if (t-off)%20<4 then emu.setInput({down=true},0) end
    elseif t>=10560 and t%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if t==10550 then shot("command")
    elseif t==spoken then shot("speech")
    elseif t==11650 then shot("outcome") end
    if t>=10550 and t%10==0 then
        log:write(string.format("%d status %02X %02X %02X %d %d %d\n",
            t,r(0x2280),r(0x1545),r(0x1542),r(0x229A),w(0x2014),w(0x2094)))
    end
    if t>=12000 then
        dump("end",0x2280,128)
        log:close()
        emu.stop(0)
    end
end,emu.eventType.endFrame)
