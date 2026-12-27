-- Restore after the Gwayne fight. Change only the display ID and
-- breakage flag, after the outcome. Case 220 uses the actual drop.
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
local log=assert(io.open(root.."loot.tsv","w"))
local t,index,done,reset=11177,1,nil,false
local function hook(pc,cb)
    emu.addMemoryCallback(cb,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0xff00,function() emu.loadSavestate(seed) end)
local mastery=root:find("/battle-mastery/",1,true)~=nil
local flag
local saved
if mastery then
    hook(0xc2e244,function()
        saved={byte(0x947),byte(0x16e8),byte(0x16e9),byte(0x16ea)}
        put(0x947,1)
        put(0x16e8,0)
        put(0x16e9,ids[index])
        put(0x16ea,255)
    end)
else
hook(0xc2ce7a,function()
    assert(byte(0x946)==220)
    flag=byte(0x91c)
    if ids[index]~=220 then put(0x946,ids[index]%256) end
    if ids[index]>=256 then put(0x91c,flag|2) end
end)
end
local function trace(tag)
    local id=ids[index]
    local s=emu.getState()
    log:write(string.format("%d %s %d %04X %04X %04X %04X %04X %04X %04X %02X %02X %d %d\n",
        id,tag,t,word(0x9aa),word(0x97e),word(0x980),s["cpu.a"],s["cpu.x"],s["cpu.y"],
        s["cpu.sp"],s["cpu.ps"],byte(0x965),s["ppu.scanline"],s.masterClock))
    log:flush()
    save(id..tag..".bin",dump(0x8800,0x93ff))
end
hook(mastery and 0xc2d112 or 0xc2cec0,function()trace("in")end)
hook(mastery and 0xc2d14a or 0xc2ceea,function()
    trace("out")
    if mastery then
        put(0x947,saved[1])
        for i=2,4 do put(0x16e6+i,saved[i])end
    elseif ids[index]~=220 then put(0x946,220) end
    if ids[index]>=256 then put(0x91c,flag) end
    done=t+10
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
        reset=true
    end
    if t>11500 then log:close() emu.stop(1) end
end,emu.eventType.endFrame)
