-- Start from the established upper target checkpoint. Change the display
-- pointer only for measurement and drawing, then resume ordinary targeting.
local root=assert(os.getenv("RS_OUT")).."/"
local ram=emu.memType.snesWorkRam
local function byte(p) return emu.read(p,ram) end
local function word(p) return byte(p)+256*byte(p+1) end
local function put(p,n)
    emu.write(p,n%256,ram)
    emu.write(p+1,n//256,ram)
end
local function read(path)
    local f=assert(io.open(root..path,"rb"))
    local s=f:read("*all")
    f:close()
    return s
end
local function save(path,data)
    local f=assert(io.open(root..path,"wb"))
    f:write(data)
    f:close()
end
local seed=read("../start.mss")
local ids={}
for id in read("../cases.txt"):gmatch("%d+") do ids[#ids+1]=tonumber(id) end
local f=assert(io.open(root.."probe.tsv","w"))
local index,t,original,finish=1,0,nil,nil
local list=root:find("/list/")~=nil
local lower=root:find("/lower/")~=nil
local right=root:find("/right/")~=nil
local moves=right or root:find("/moves/")~=nil
local restart=0
local function hook(addr,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0xff00,function() emu.loadSavestate(seed) end)
emu.addEventCallback(function()
    local frame=10400+t
    local pad={a=frame%30<4}
    if (lower or moves) and frame>=10560 and frame<10680 then
        pad={l=frame<10564,a=frame>=10620 and frame<10624}
    end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
local function trace(tag)
    local s=emu.getState()
    local id=ids[index]
    f:write(string.format("%d %s %d %04X %04X %04X %04X %04X %04X %04X %02X %d %d\n",
        id,tag,t,word(0x9aa),word(0x97e),word(0x980),s["cpu.a"],s["cpu.x"],s["cpu.y"],
        s["cpu.sp"],s["cpu.ps"],s["ppu.scanline"],s.masterClock))
    f:flush()
    local v={}
    for i=(list and 0x8a00 or 0x8200),(list and 0x8dff or lower and 0xb9ff or 0x89ff) do v[#v+1]=string.char(byte(i)) end
    save(id..tag..".bin",table.concat(v))
end
if list then
    local saved
    local function selectName()
        if finish then return end
        local src=ids[index]
        saved={word(0x9aa),byte(0x94b),byte(0x91e),byte(0x965)}
        put(0x9aa,src)
        if src==0x9a0d or src==0x9b1a then
            emu.write(0x91e,byte(0x91e)|16,ram)
            emu.write(0x965,src==0x9a0d and 2 or 38,ram)
        else
            emu.write(0x94b,src<0x1000 and 8 or 10,ram)
        end
    end
    local function restore()
        put(0x9aa,saved[1])
        emu.write(0x94b,saved[2],ram)
        emu.write(0x91e,saved[3],ram)
        emu.write(0x965,saved[4],ram)
    end
    hook(0xc2384b,selectName)
    hook(0xc2384f,function() if not finish then restore() end end)
    hook(0xc2380b,selectName)
    hook(0xc2380f,function() if not finish then trace('in') end end)
    hook(0xc23817,function()
        if not finish then
            trace('out')
            restore()
            finish=t+16
        end
    end)
else
hook(moves and 0xc2cc41 or lower and 0xc2c972 or 0xc244c1,function()
    if not original and (not right or t>880) then
        original=word(0x9aa)
        put(0x9aa,moves and ids[index] or 0xa80+8*ids[index])
    end
end)
hook(moves and 0xc2cc78 or lower and 0xc2c9e2 or 0xc244db,function() if original and not finish then trace('in') end end)
hook(moves and 0xc2cc7c or lower and 0xc2c9e6 or 0xc244df,function()
    if original and not finish then
        trace('out')
        put(0x9aa,original)
        finish=t+16
    end
end)
end
local reset=false
hook(0xff07,function()
    if (lower or moves) and t==(right and 890 or 250) and restart==0 then
        seed=emu.createSavestate()
        restart=t
    end
    if not reset then return end
    if index==#ids then f:close() emu.stop(0) return end
    index,t,original,finish,reset=index+1,restart,nil,nil,false
    emu.loadSavestate(seed)
end)
emu.addEventCallback(function()
    t=t+1
    if finish and t==finish then
        save(ids[index]..".png",emu.takeScreenshot())
        reset=true
    end
    if t>restart+(right and 1000 or 350) then f:close() emu.stop(1) end
end,emu.eventType.endFrame)
