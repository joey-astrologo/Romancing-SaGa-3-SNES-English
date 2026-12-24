-- Restore the verified room checkpoint. Change only the lead actor ID
-- and name, or add one copied test party member for the FD reader.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=7800
local log=assert(io.open(root.."trace.tsv","w"))
local function entry(k,v)
    log:write(frame,"\t",k,"\t",v,"\n")
    log:flush()
end
local function hook(addr,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,addr,addr,emu.cpuType.snes,emu.memType.snesMemory)
end
local function read(pos) return emu.read(pos,emu.memType.snesWorkRam) end
local function word(pos) return read(pos)+256*read(pos+1) end
local function put(pos,value) emu.write(pos,value,emu.memType.snesWorkRam) end
hook(0x00FF00,function()
    local f=assert(io.open(os.getenv("RS_PARTY_STATE"),"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
    assert(read(0xF000)==7 and read(0xF319)==1)
    local id=tonumber(os.getenv("RS_PARTY_ACTOR"))
    local name=os.getenv("RS_PARTY_NAME")
    assert(id>=0 and id<=7 and #name==16)
    put(0xF000,id)
    for i=0,7 do put(0xF300+i,tonumber(name:sub(2*i+1,2*i+2),16)) end
    local member=tonumber(os.getenv("RS_PARTY_MEMBER"))
    if member then
        for i=0,127 do put(0xF080+i,read(0xF000+i)) end
        put(0xF080,member)
        put(0xF319,2)
    end
    entry("fixture",string.format("%02X %s %s",id,name,member or "-"))
end)
dofile(assert(os.getenv("RS_BUSINESS")))(root,hook,entry,read,word,error,function()
    frame=frame+1
    return frame
end)
