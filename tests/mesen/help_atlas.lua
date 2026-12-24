-- Open the original party menu before supplying controlled alternate lists.
local root=assert(os.getenv("RS_OUT")).."/"
local skill=root:find("/skills/")~=nil
local case=skill and "skills" or "spells"
local inputs,seeds,shots={},{},{}
local stop
for line in io.lines(root.."../"..case..".txt") do
    local action,number,value=line:match("^(%a+) (%d+)%s*(.*)$")
    local t=tonumber(number)
    if action=="stop" then stop=t
    elseif action=="shot" then shots[t]=value
    elseif action=="input" then inputs[t]=value
    elseif action=="seed" then
        local ids={}
        for k in value:gmatch("%d+") do ids[#ids+1]=tonumber(k)end
        seeds[t]=ids
    else error(line) end
end
local frame=13300
local ram=emu.memType.snesWorkRam
local vram=emu.memType.snesVideoRam
local function r(x)return emu.read(x,ram)end
local function w(x)return r(x)+256*r(x+1)end
local log=assert(io.open(root.."events.tsv","w"))
local function entry(s)log:write(frame," ",s,"\n");log:flush()end
local function save(name,bytes)
    local f=assert(io.open(root..name,"wb"));f:write(bytes);f:close()
end
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0xff00,function()
    local f=assert(io.open(root.."../start/start.mss","rb"))
    emu.loadSavestate(f:read("*all"));f:close()
end)
hook(0xc542a1,function()
    entry(string.format("select %d %d %d",r(0x906),emu.getState()["cpu.x"],r(0x3d84)))
end)
hook(0xc5dda0,function()
    entry(string.format("row %02x%04x %d %d",r(0x677),w(0x675),r(0x606),w(0x60a)))
end)
hook(0x456300,function()entry(string.format("secondary %04x %d",w(0x3728),w(0x372a)))end)
hook(0x4563c0,function()entry("initialize")end)
hook(0x456280,function()entry("clear")end)
-- Additional modal idle loop uses the same 67 bytes as the main tick.
-- Accept its instruction addresses only if the explicit hook is installed.
local modal=emu.read(0xc53ec9,emu.memType.snesMemory,false)==0x22
if modal then
    for i=0,66 do
        assert(emu.read(0x456500+i,emu.memType.snesMemory,false)==emu.read(0x456100+i,emu.memType.snesMemory,false))
    end
end
local ops,bad,buffer=0,0,0
for _,kind in ipairs({"read","write"})do
    emu.addMemoryCallback(function()
        local state=emu.getState()
        if state["cpu.k"]~=0x45 or state["cpu.pc"]<0x6000 or state["cpu.pc"]>=(modal and 0x6543 or 0x6500) then bad=bad+1 end
        ops=ops+1
    end,emu.callbackType[kind],0x7e3d97,0x7e3d9a,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addMemoryCallback(function()
        if frame>=13620 then buffer=buffer+1 end
    end,emu.callbackType[kind],0x7e372c,0x7e3cab,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function()
    local pad={a=false,b=false,select=false,down=false,left=false}
    local button=inputs[frame-frame%30]
    if button and frame%30<4 then pad[button]=true;entry("input "..button)end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
local data=assert(io.open(root.."frames.bin","wb"))
local function dump(mem,addr,n)
    local s={}
    for i=1,n do s[i]=string.char(emu.read(addr+i-1,mem))end
    data:write(table.concat(s))
end
emu.addEventCallback(function()
    frame=frame+1
    local page=seeds[frame]
    if page then
        if not skill then for j=0,5 do emu.write(0xf1aa+j,0,ram)end end
        for j=1,8 do emu.write((skill and 0xf236 or 0xf1be)+j,page[j] or 255,ram)end
        entry("seed "..page[1])
    end
    if frame<13620 then return end
    dump(ram,0xf100,384)
    dump(emu.memType.snesSpriteRam,0,544)
    data:write(string.char(r(0x906),r(0x3d84),r(0x3d7f)))
    for addr=0x9da2,0x9e62,64 do dump(vram,addr,28)end
    dump(vram,0x7760,1664)
    if shots[frame] then save(shots[frame]..".png",emu.takeScreenshot())end
    if frame==stop then
        entry(string.format("audit %d %d %d",ops,bad,buffer))
        data:close();log:close();emu.stop(0)
    end
end,emu.eventType.endFrame)
