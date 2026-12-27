-- Cast Squall from the established forest checkpoint. Replace just the
-- displayed technique before measurement for assisted comparisons.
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
for id in read("../"..root:match("([^/]+)/$")..".txt"):gmatch("%d+") do ids[#ids+1]=tonumber(id) end
local log=assert(io.open(root.."calls.tsv","w"))
local t,index,reset,restart=10400,1,false,10400
local addr,done
local plain=#ids==1 and ids[1]==0
local stream=plain and assert(io.open(root.."state.bin","wb"))
local function dump(a,n)
    local data={}
    for i=a,a+n-1 do data[#data+1]=string.char(byte(i)) end
    return table.concat(data)
end
local function hook(pc,cb)
    emu.addMemoryCallback(cb,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0xff00,function() emu.loadSavestate(seed) end)
emu.addEventCallback(function()
    local pad={a=false,left=false,b=false,up=false,down=false,right=false}
    if t%30<4 and t-t%30~=10590 or t>=10598 and t<10602 then
        pad[t-t%30==10560 and "left" or "a"]=true
    end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
local function trace(tag)
    local s=emu.getState()
    local id=ids[index]
    log:write(string.format("%d %s %d %04X %04X %04X %04X %04X %04X %04X %02X %d %d %04X %04X\n",
        id,tag,t,word(0x9aa),word(0x97e),word(0x980),s["cpu.a"],s["cpu.x"],s["cpu.y"],
        s["cpu.sp"],s["cpu.ps"],s["ppu.scanline"],s.masterClock,word(0x97c),word(0x99e)))
    log:flush()
    local v={}
    for i=0x8200,0xb9ff do v[#v+1]=string.char(byte(i)) end
    save(id..tag..".bin",table.concat(v))
end
hook(0xc2cbff,function()
    addr=word(0x9aa)
    if ids[index]~=0 then put(0x9aa,ids[index]) end
end)
hook(0xc2cc1a,function() trace("in") end)
hook(0xc2cc3b,function()
    trace("out")
    if not plain then put(0x9aa,addr) end
    done=t+15
end)
hook(0xff07,function()
    if t==10610 and restart==10400 then
        seed=emu.createSavestate()
        restart=t
    end
    if not reset then return end
    if index==#ids then log:close() emu.stop(0) return end
    index,t,done,reset=index+1,restart,nil,false
    emu.loadSavestate(seed)
end)
emu.addEventCallback(function()
    t=t+1
    if done and t==done then
        save(ids[index]..".png",emu.takeScreenshot())
        reset=not plain
    end
    if plain then
        stream:write(dump(0x2000,1280),dump(0xf000,1024),dump(0x914,2),dump(0xd018,2))
        if t==12400 then stream:close() log:close() save("end.png",emu.takeScreenshot()) emu.stop(0) end
        return
    end
    if t>11900 then log:close() emu.stop(1) end
end,emu.eventType.endFrame)
