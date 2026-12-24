-- Paired field checkpoint. In the spell route, give Thomas Lunar Light
-- in slot two so he can exchange that slot with his ordinary Squall.
local dir=assert(os.getenv("RS_OUT")).."/"
local t=13300
local spell=dir:find("/reorder%-spells/")~=nil
local forget=dir:find("/forget/")~=nil
local keys={[13320]="select",[13440]="down",[13470]="a",[13500]="down",[13530]="down",
            [13560]="down",[13590]="down",[13620]="a"}
if spell then
    keys={[13320]="select",[13440]="down",[13470]="down",[13500]="a",[13560]="down",
          [13590]="down",[13620]="down",[13680]="a",[13770]="a",[13950]="a",[14130]="b"}
elseif forget then
    for i=0,8 do keys[13740+30*i]="down" end
    keys[14040]="a";keys[14130]="down";keys[14310]="a"
    keys[14430]="down";keys[14520]="a";keys[14730]="a";keys[14850]="b"
else
    keys[13710]="left";keys[13770]="a";keys[13950]="a";keys[14130]="b"
end
local last=forget and 14900 or 14200
local ram=emu.memType.snesWorkRam
local function r(address)return emu.read(address,ram)end
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local log=assert(io.open(dir.."actions.tsv","w"))
local function note(s)log:write(t," ",s,"\n");log:flush()end
hook(0xff00,function()
    local f=assert(io.open(dir.."../../return/"..(dir:match("/([^/]+)/$")).."/start.mss","rb"))
    emu.loadSavestate(f:read("*all"));f:close()
end)
for _,pc in ipairs({0xc53ec9,0xc53ffc,0xc541c0,0xc55746})do
    hook(pc,function()note(string.format("modal %06x",pc))end)
end
hook(0xc542a1,function()note("help "..emu.getState()["cpu.x"])end)
hook(0x456379,function()note("turn")end)
hook(0x456331,function()note("cancel")end)
local data=assert(io.open(dir.."frames.bin","wb"))
local function dump(mem,addr,n)
    local s={}
    for i=1,n do s[i]=string.char(emu.read(addr+i-1,mem))end
    data:write(table.concat(s))
end
emu.addEventCallback(function()
    local pad={a=false,b=false,select=false,down=false,left=false,up=false,right=false}
    local key=keys[t-t%30]
    if key and t%30<4 then pad[key]=true;note("input "..key)end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if spell and t==13670 then
        assert(r(0xf1bf)==255 and r(0xf1c0)==255)
        -- Replace the innate Squall slot with a movable pair.
        for i=0,5 do emu.write(0xf1aa+i,0,ram)end
        emu.write(0xf1bf,191,ram)
        emu.write(0xf1c0,208,ram);note("assist 208")
    end
    if forget and t==14410 then
        -- After the real removal, make Artful Slash available to relearn.
        -- C5:44F2 tests F50A + (id >> 3), bit 7 - (id & 7).
        assert(r(0xf238)==110 and r(0xf239)==255)
        emu.write(0xf50c,r(0xf50c)|0x40,ram);note("assist 17")
    end
    if t<13620 then return end
    dump(ram,0xf000,1024)
    dump(emu.memType.snesSpriteRam,0,544)
    data:write(string.char(r(0x906),r(0x3d84),r(0x3d85),r(0x3d7f)))
    dump(emu.memType.snesVideoRam,0x7760,1664)
    -- Also sample four frames past the blinking pointer transition.
    if t%60==10 or t%60==14 then
        local f=assert(io.open(dir..t..".png","wb"));f:write(emu.takeScreenshot());f:close()
    end
    if t==last then data:close();log:close();emu.stop(0) end
end,emu.eventType.endFrame)
