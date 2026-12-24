-- Check the protagonist's name in the original opening encounter. These
-- short cases stop before the next command. Only the replay RAM is edited.
local root=assert(os.getenv("RS_OUT")).."/"
local name=assert(os.getenv("RS_NAME_BYTES"))
local actor=tonumber(assert(os.getenv("RS_ACTOR")))
local t=10400
local function hook(a,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
local function r(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return r(a)+256*r(a+1) end
local function write(a,v) emu.write(a,v,emu.memType.snesWorkRam) end
local log=assert(io.open(root.."trace.tsv","w"))
hook(0x00FF00,function()
    local f=assert(io.open(os.getenv("RS_STATE"),"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
    assert(r(0xF000)==0 and r(0x2300)==0 and #name==16)
    write(0xF000,actor)
    write(0x2300,actor)
    for i=0,7 do write(0xF300+i,tonumber(name:sub(2*i+1,2*i+2),16)) end
end)
local function record()
    log:write(t,"\tactor\t",r(0xF000)," ",r(0x2300)," ")
    for i=0,7 do log:write(string.format("%02x",r(0xF300+i))) end
    log:write("\n")
end
emu.addEventCallback(function()
    if t%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if t==10401 or t==10600 then record() end
    if t==10600 then
        log:close()
        emu.stop(0)
    end
end,emu.eventType.endFrame)
dofile(assert(os.getenv("RS_WINDOWS")))(root,hook,r,word,function() return t end)
