-- Substitute a pending battle message on the post-combat checkpoint.
-- The fixture image redirects the drop to the native defeat window at CE54.
local root=assert(os.getenv("RS_OUT")).."/"
local ram=emu.memType.snesWorkRam
local function byte(p)return emu.read(p,ram)end
local function word(p)return byte(p)+256*byte(p+1)end
local function save(name,data)
    local f=assert(io.open(root..name,"wb"))
    f:write(data)
    f:close()
end
local function read(path)
    local f=assert(io.open(root..path,"rb"))
    local s=f:read("*all")
    f:close()
    return s
end
local seed=read("../start.mss")
local ids={}
for id in read("../"..root:match("([^/]+)/$")..".txt"):gmatch("%d+")do ids[#ids+1]=tonumber(id)end
local log=assert(io.open(root.."lines.tsv","w"))
local t,idx,done,reset=11177,1,nil,false
local bubbles=root:find("/muse",1,true)~=nil
local function hook(pc,cb)emu.addMemoryCallback(cb,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
local function put(x,val)emu.write(x,val%256,ram)end
hook(0xff00,function()emu.loadSavestate(seed)end)
hook(0xc2ce63,function()
    local id=ids[idx]
    if id==121 or id==221 then
        local name=id==121 and {239,101,92,89,81,94,230,80} or {252,252,252,252,252,252,252,252}
        for j,v in ipairs(name)do put(0xf2ff+j,v)end
        id=21
    end
    local header=id==21 and 213 or id-50+192
    if root:find("/headers/",1,true) then
        local headers={[52]=0x82,[53]=0x83,[58]=0x88,[59]=0x89,[61]=0x8b,[62]=0x8c,[63]=0x8d,
                       [64]=0x4e,[65]=0xcf,[66]=0x90,[67]=0x91,[68]=0x12,[69]=0x13}
        header=assert(headers[id])
    end
    put(0x9b0,0xff)
    put(0x9b1,0x7f)
    put(0x9b2,0x7e)
    put(0x7fff,header)
    if id==51 then
        -- C2:0943 takes the skill from the active attack record.
        put(word(0x99e)+8,130)
    end
end)
local function event(tag)
    local id=ids[idx]
    log:write(string.format("%d %s %d %04X %04X %04X %04X %04X %04X %04X %04X %04X %d\n",
        id,tag,t,word(0x9aa),word(0x97e),word(0x980),word(0x97c),word(0x9b8),word(0x965),
        word(0x914),word(0x922),emu.getState()["cpu.sp"],emu.getState().masterClock))
    log:flush()
    if tag=="in" or tag=="out"then
        local v={}
        for p=(bubbles and 0x8200 or 0x8a00),(bubbles and 0xb9ff or 0x95ff) do v[#v+1]=string.char(byte(p))end
        save(id..tag..".bin",table.concat(v))
    end
end
if bubbles then
    hook(0xc2ca64,function()put(0x99e,0x3d) put(0x99f,0x15) put(0x153d,0)end)
    hook(0xc2ca85,function()event("in")end)
    hook(0xc2ca89,function()event("out") done=t end)
else
hook(0xc2d1dc,function()event("in")end)
hook(0xfeb822,function()event("name")end)
hook(0xc2d1e0,function()event("out")done=t end)
end
hook(0xff07,function()
    if not reset then return end
    if bubbles and idx==1 then idx=2 done=nil reset=false return end
    if idx==#ids then log:close() emu.stop(0) return end
    t,idx,done,reset=11177,idx+1,nil,false
    emu.loadSavestate(seed)
end)
emu.addEventCallback(function()
    if t<11198 then emu.setInput({a=(t-8098)%30<4},0)else emu.setInput({a=false},0)end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if done and t>=done+1 then
        local png=emu.takeScreenshot()
        if t==done+20 then save(ids[idx]..".png",png)reset=true end
    end
    if t>11520 then log:close() emu.stop(1)end
end,emu.eventType.endFrame)
