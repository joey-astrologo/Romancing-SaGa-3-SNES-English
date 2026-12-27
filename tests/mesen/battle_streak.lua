-- Restore after the Gwayne fight. Exercise both tournament results in place of the drop.
local root=assert(os.getenv("RS_OUT")).."/"
local ram=emu.memType.snesWorkRam
local function byte(p) return emu.read(p,ram) end
local function word(p) return byte(p)+256*byte(p+1) end
local function put(p,n) emu.write(p,n,ram) end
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
local function dump(a,b)
    local v={}
    for i=a,b do v[#v+1]=string.char(byte(i)) end
    return table.concat(v)
end
local seed=read("../start.mss")
local ids={}
for id in read("../cases.txt"):gmatch("%d+") do ids[#ids+1]=tonumber(id) end
local log=assert(io.open(root.."streak.tsv","w"))
local t,index,done,reset=11177,1,nil,false
local function hook(pc,cb)
    emu.addMemoryCallback(cb,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0xff00,function() emu.loadSavestate(seed) end)
hook(0xc2d043,function()
    local id=ids[index]
    put(0x1451,5)
    put(0x1452,id%10)
    local who=id//10
    put(0x2280,who%100)
    if who>=100 then
        put(0xf000,who%100)
        local name=({[1]={239,101,92,89,81,94,230,80},[2]={252,252,252,252,252,252,252,252},
                      [3]={238,80,80,80,80,80,80,80},[4]={239,101,80,92,89,81,94,80}})[who//100]
        for k,value in ipairs(name)do put(0xf2ff+k,value) end
    end
end)
local function trace(tag)
    local id=ids[index]
    local s=emu.getState()
    log:write(string.format("%d %s %d %04X %04X %04X %04X %04X %04X %04X %02X %02X %d %d\n",
        id,tag,t,word(0x9aa),word(0x97e),word(0x980),s["cpu.a"],s["cpu.x"],s["cpu.y"],
        s["cpu.sp"],s["cpu.ps"],byte(0x965),s["ppu.scanline"],s.masterClock))
    log:flush()
    if tag~="return" then save(id..tag..".bin",dump(0x8800,0x93ff))end
end
hook(0xc2d074,function()trace("in")end)
hook(0xc2d0b3,function()trace("out") done=t+10 end)
hook(0xc2d0d3,function()
    trace("return")
    save(ids[index].."end.bin",dump(0x2000,0x24ff)..dump(0xf000,0xf3ff)..dump(0x144f,0x1452)..dump(0x914,0x915))
    reset=true
end)
hook(0xff07,function()
    if not reset then return end
    if index==#ids then log:close() emu.stop(0) return end
    index,t,done,reset=index+1,11177,nil,false
    emu.loadSavestate(seed)
end)
emu.addEventCallback(function()emu.setInput({a=(t-8098)%30<4},0)end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if done and t==done then
        save(ids[index]..".png",emu.takeScreenshot())
        save(ids[index].."state.bin",dump(0x2000,0x24ff)..dump(0xf000,0xf3ff)..dump(0xd018,0xd019))
    end
    if t>11500 then log:close() emu.stop(1) end
end,emu.eventType.endFrame)
