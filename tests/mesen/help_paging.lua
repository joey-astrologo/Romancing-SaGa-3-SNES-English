-- Display-only paging proof. After the assisted loadout, only the foreground
-- plane of the active help strips is changed in the three speed trials.
local root=assert(os.getenv("RS_OUT")).."/"
local kind,period=root:match("/(skills)/(%d+)/$")
if not kind then kind,period=root:match("/(spells)/(%d+)/$") end
local skill=kind=="skills"
local cartridge=HELP_CART==true
local race=root:find("/race/")~=nil
local duration=assert(tonumber(period))
assert(not cartridge or duration==0,"Native paging runs must disable Lua page writes")
local ram=emu.memType.snesWorkRam
local vram=emu.memType.snesVideoRam
local frame=13300
local function read(file)
    local f=assert(io.open(root..file,"rb"))
    local data=f:read("*all")
    f:close()
    return data
end
local function save(name,bytes)
    local f=assert(io.open(root..name,"wb"))
    f:write(bytes)
    f:close()
end
local function r(x) return emu.read(x,ram) end
local function w(x) return r(x)+256*r(x+1) end
local function tile(x) return emu.read(x,vram)+256*emu.read(x+1,vram) end
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local events=assert(io.open(root.."events.tsv","w"))
local timing=assert(io.open(root.."timer.tsv","w"))
local graphics=assert(io.open(root.."graphics.bin","wb"))
local function snapshot(mem,start,size)
    local bytes={}
    for j=0,size-1 do bytes[j+1]=string.char(emu.read(start+j,mem)) end
    graphics:write(table.concat(bytes))
end
local party=assert(io.open(root.."party.bin","wb"))
local function log(s)
    events:write(frame," ",s,"\n")
    events:flush()
end
hook(0x00ff00,function()emu.loadSavestate(read(race and "../../../start/start.mss" or "../../start/start.mss"))end)
local ids=skill and {82,83,113} or {208,203,204}
local key=skill and {[13320]="select",[13440]="down",[13470]="a",[13500]="down",
        [13530]="down",[13560]="down",[13590]="down",[13620]="a",[13710]="left",
        [14760]="right",[14940]="left",[15180]="b",[15240]="b",[15300]="up",
        [15330]="a",[15420]="left",[15540]="b",[15600]="b"}
    or {[13320]="select",[13440]="down",[13470]="down",[13500]="a",[13560]="down",
        [13590]="down",[13620]="down",[13680]="a",[14760]="b",[14940]="a",
        [15180]="b",[15240]="up",[15300]="a",[15540]="b"}
local firstDown=race and (skill and 14312 or 14291) or 14310
key[14310]="down"
key[14340]="down"
key[14640]="up"
key[14670]="up"
emu.addEventCallback(function()
    local pad={a=false,b=false,up=false,down=false,left=false,right=false,select=false}
    local button=key[frame-frame%30]
    if race and frame>=14290 and frame<14320 then
        button=(frame>=firstDown and frame<firstDown+4) and "down" or nil
    elseif frame%30>=4 then button=nil end
    if button then
        pad[button]=true
        log("input "..button)
    end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)

local masks={}
for id,n1,n2 in read("../masks.tsv"):gmatch("(%d+) (%d+) (%d+)") do
    local pages=read("../"..id..".bin")
    local size=32*(tonumber(n1)+tonumber(n2))
    assert(#pages==size*2 or #pages==size*3)
    masks[tonumber(id)]={n1=tonumber(n1),n2=tonumber(n2),size=size,old=pages:sub(1,size),
        pages={pages:sub(size+1,2*size),#pages==size*3 and pages:sub(2*size+1) or nil}}
end
local active,actor,page,age,waiting=0,-1,1,0,false
hook(0xc542a1,function()
    local selected=emu.getState()["cpu.x"]
    local person=r(0x906)
    assert(masks[selected] and person==r(0x6d7))
    if selected~=active or person~=actor then
        active,actor,page,age=selected,person,1,0
    end
    waiting=true
    log(string.format("select %d %d %d",actor,selected,r(0x3d84)))
end)
local offset,count
hook(0xc5dda0,function()
    offset,count=w(0x60a),r(0x606)
    log(string.format("row %04x %d %d",w(0x675),count,offset))
end)
hook(0xc5dda3,function()
    if cartridge then return end
    local entry=assert(masks[active])
    local base=0x2b28+offset
    assert((offset==0 and count==entry.n1) or (offset==64*entry.n1 and count==entry.n2))
    for j=0,count*32-1 do
        local i=offset//2+j+1
        assert(r(base+2*j)==entry.old:byte(i))
        if duration>0 then emu.write(base+2*j,entry.pages[page]:byte(i),ram) end
    end
end)
local function visible()
    if active==0 or tile(0x9da2)~=0x2376 or actor~=r(0x906) then return false end
    local entry=masks[active]
    -- Both lines must have the exact expected map before counting any time.
    if tile(0x9e22)~=0x2376+4*entry.n1 then return false end
    if waiting then
        local target=duration==0 and entry.old or entry.pages[page]
        if not cartridge then
            for j=0,entry.size-1 do
                if emu.read(0x7760+2*j,vram)~=target:byte(j+1) then return false end
            end
        end
        waiting=false
    end
    return true
end
local function flip()
    local entry=masks[active]
    -- Refuse to write after the game has reused a single help tile.
    for j=0,entry.size-1 do
        assert(emu.read(0x7760+2*j,vram)==entry.pages[page]:byte(j+1))
    end
    page=3-page
    age=0
    for j=0,entry.size-1 do emu.write(0x7760+2*j,entry.pages[page]:byte(j+1),vram) end
end
emu.addEventCallback(function()
    frame=frame+1
    if frame==13610 then
        for _,base in ipairs(skill and {0xf200,0xf180} or {0xf180,0xf100}) do
            if not skill then for j=0,5 do emu.write(base+0x2a+j,0,ram) end end
            for j,id in ipairs(ids) do emu.write(base+(skill and 0x36 or 0x3e)+j,id,ram) end
        end
    end
    if frame<13620 then return end
    local live=visible()
    if live and duration>0 and #masks[active].pages>1 then
        if age==duration then flip() end
        age=age+1
    end
    timing:write(string.format("%d %d %d %d %d %d %d %d\n",frame,actor,active,
       live and 1 or 0,page,age,r(0x3d84),r(0x906)))
    local sample={}
    for j=0,383 do sample[j+1]=string.char(r(0xf100+j)) end
    party:write(table.concat(sample))
    snapshot(emu.memType.snesSpriteRam,0,544)
    for addr=0x9da2,0x9e62,64 do snapshot(vram,addr,26) end
    snapshot(vram,0x7760,1664)
    local first=skill and 13713 or 13692
    if (frame>=first and frame<=14300 and (frame-first)%15==10) or
       (frame>14300 and frame%30==20) then
        save(frame..".png",emu.takeScreenshot())
    end
    if frame==15630 then
        timing:close()
        events:close()
        party:close()
        graphics:close()
        emu.stop(0)
    end
end,emu.eventType.endFrame)
