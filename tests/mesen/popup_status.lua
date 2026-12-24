-- Each diagnostic resumes the same early battle state in a new Mesen process.
local root,case = assert(os.getenv("RS_OUT")).."/",assert(os.getenv("RS_CASE"))
local log = assert(io.open(root.."status.tsv","w"))
local t,changed = 12400,false
local function entry(tag,format,...)
    log:write(string.format("%d %s ",t+1,tag)..string.format(format,...).."\n")
    log:flush()
end
local function watch(first,last,kind,fn)
    emu.addMemoryCallback(fn,kind,first,last,emu.cpuType.snes,emu.memType.snesMemory)
end
local function exec(a,fn) watch(a,a,emu.callbackType.exec,fn) end
local function read(a) return emu.read(a,emu.memType.snesWorkRam) end
exec(0xFF00,function()
    local f = assert(io.open(os.getenv("RS_STATE"),"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
end)
emu.addEventCallback(function()
    if t%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)

-- Replace the queued basic action only. Leave the original actor and target.
exec(0xC20450,function()
    if changed or t~=12772 or case=="alternate" then return end
    local base = read(0x99E)+256*read(0x99F)
    if base~=0x153D or read(base+8)~=1 then return end
    local skill = case=="confuse" and 0x84 or 0x97
    entry("skill","%04X %02X %02X %02X",base+8,read(base+8),skill,read(base+5))
    emu.write(base+8,skill,emu.memType.snesWorkRam)
    changed=true
end)
-- Isolate the chance roll for the secondary Confuse effect of Id Break.
watch(0x98A,0x98A,emu.callbackType.read,function(a,v)
    if case=="confuse" and t==12821 and read(0x93E)==5 and emu.getState()["cpu.pc"]==0xC74F then
        entry("chance","%02X 00",v)
        return 0x00
    end
end)
-- Substitute the other miss bit only at the six display tests.
watch(0x7E0F28,0x7E0F28,emu.callbackType.read,function(a,v)
    local s=emu.getState()
    local pc=s["cpu.pc"]
    if s["cpu.k"]~=0xC1 or pc<0xB6FF or pc>0xB7D5 then return end
    local display = case=="alternate" and v==0x80 and 0x40 or v
    entry("flags","%04X %02X %02X",pc,v,display)
    return display
end)
for _,addr in ipairs({0xC1B8FC,0xC1B932,0xC1B96D,0xC1B9EE,0xC2C6AD,0xC2C6B5,0xC2A061,0xC2A11A}) do
    exec(addr,function(a)
        local s=emu.getState()
        entry("call","%06X %02X %02X",a,s["cpu.a"]&255,read(0x9DA))
    end)
end
watch(0x7E2086,0x7E2086,emu.callbackType.write,function(a,v)
    if t>12772 then entry("status","%04X %02X",emu.getState()["cpu.pc"],v) end
end)
watch(0xE8CA28,0xE8CA5F,emu.callbackType.read,function(a,v)
    if emu.getState()["cpu.pc"]==0xC27B and v~=255 then entry("layout","%06X %02X",a,v) end
end)
local function dump(memory,start,size)
    local bytes={}
    for i=0,size-1 do bytes[i+1]=string.char(emu.read(start+i,memory)) end
    return table.concat(bytes)
end
local last = case=="alternate" and 12768 or case=="confuse" and 13072 or 12996
emu.addEventCallback(function()
    t=t+1
    if t>=12722 and t<=12764 or t>=12907 and t<=12944 or t>=12954 and t<=12994 or t>=13020 then
        local file=assert(io.open(root..t..".bin","wb"))
        file:write(dump(emu.memType.snesSpriteRam,0,544),dump(emu.memType.snesCgRam,0,512),
                   dump(emu.memType.snesVideoRam,0x8000,8192))
        file:close()
        local png=assert(io.open(root..t..".png","wb"))
        png:write(emu.takeScreenshot())
        png:close()
    end
    if t>=last then
        log:write(t.." done\n")
        log:close()
        emu.stop(0)
    end
end,emu.eventType.endFrame)
