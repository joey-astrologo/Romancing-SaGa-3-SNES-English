-- A single isolated combat trial. No writes to results, graphics or display flags.
local root,case = assert(os.getenv("RS_OUT")).."/",assert(os.getenv("RS_CASE"))
local first,last = tonumber(os.getenv("RS_FIRST")),tonumber(os.getenv("RS_LAST"))
local action = tonumber(os.getenv("RS_ACTION"))
local level = tonumber(os.getenv("RS_LEVEL"))
local t = first<12000 and 10600 or 12400
local log = assert(io.open(root.."outcome.tsv","w"))
local function entry(tag,fmt,...)
    log:write(string.format("%d %s ",t+1,tag)..string.format(fmt,...).."\n")
    log:flush()
end
local function watch(a,b,kind,fn)
    emu.addMemoryCallback(fn,kind,a,b,emu.cpuType.snes,emu.memType.snesMemory)
end
local function exec(a,fn) watch(a,a,emu.callbackType.exec,fn) end
local function read(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return read(a)+256*read(a+1) end
local function seed(a,v)
    entry("seed","%04X %02X %02X",a,read(a),v)
    emu.write(a,v,emu.memType.snesWorkRam)
end
exec(0xFF00,function()
    local f=assert(io.open(os.getenv("RS_STATE"),"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
    if case=="equipped" then seed(0x22BE,0xE8) end
end)
emu.addEventCallback(function()
    if t%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)
local changed=false
exec(0xC20450,function()
    if changed or not action then return end
    local actor=word(0x99E)
    if t==10954 and actor==0x15A6 or t==12772 and actor==0x153D then
        seed(actor+8,action)
        if level then seed(actor==0x15A6 and 0x2286 or 0x2086,level) end
        changed=true
    end
end)
-- The roll for learning an evasion and the secondary effect threshold
-- in Id Break are independent of the display code.
watch(0x9BF,0x9BF,emu.callbackType.read,function(a,v)
    if t==11001 and emu.getState()["cpu.pc"]==0xC0F4 then
        entry("roll","%02X %02X",v,case=="learn" and 0 or v)
        if case=="learn" then return 0 end
    end
end)
watch(0x98A,0x98A,emu.callbackType.read,function(a,v)
    if level and t==12821 and read(0x93E)==5 and emu.getState()["cpu.pc"]==0xC74F then
        entry("threshold","%02X 00",v)
        return 0
    end
end)
watch(0xFE21EE,0xFE21EE,emu.callbackType.read,function(a,v)
    if emu.getState()["cpu.pc"]==0xAA42 then entry("evade","%02X",v) end
end)
exec(0xC2AA53,function() entry("slot","%04X",0x2280+emu.getState()["cpu.y"]) end)
exec(0xC2AA89,function() entry("result","%04X",word(0xF1E)) end)
exec(0xC1B9EE,function() entry("glyph","%02X",emu.getState()["cpu.a"]&255) end)
watch(0x7E0F28,0x7E0F28,emu.callbackType.read,function(a,v)
    local s=emu.getState()
    local pc=s["cpu.pc"]
    if s["cpu.k"]==0xC1 and pc>=0xB6FF and pc<=0xB7D5 then
        entry("flags","%04X %02X",pc,v)
    end
end)
local function writes(a,v)
    local s=emu.getState()
    if s["cpu.k"]==0xC2 and (t>=11000 and t<11300 or t>=12800) then
        entry("write","%04X %04X %02X",s["cpu.pc"],a&0xFFFF,v)
    end
end
for _,a in ipairs({0x2086,0x2285,0x2286,0xF28}) do
    watch(0x7E0000+a,0x7E0000+a,emu.callbackType.write,writes)
end
local function dump(memory,start,size)
    local bytes={}
    for i=0,size-1 do bytes[i+1]=string.char(emu.read(start+i,memory)) end
    return table.concat(bytes)
end
emu.addEventCallback(function()
    t=t+1
    if t>=first then
        local f=assert(io.open(root..t..".bin","wb"))
        f:write(dump(emu.memType.snesSpriteRam,0,544),dump(emu.memType.snesCgRam,0,512),
                dump(emu.memType.snesVideoRam,0x8000,4096))
        f:close()
        local png=assert(io.open(root..t..".png","wb"))
        png:write(emu.takeScreenshot())
        png:close()
    end
    if t>=last then
        log:write(string.format("%d final %02X %02X %02X %02X %02X\n",
                  t,read(0x22BA),read(0x22BE),read(0x2285),read(0x2286),read(0x2086)))
        log:close()
        emu.stop(0)
    end
end,emu.eventType.endFrame)
