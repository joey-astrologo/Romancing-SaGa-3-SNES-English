-- Use the trial's own room checkpoint. Only the title and sex bits change.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=7800
local log=assert(io.open(root.."trace.tsv","w"))
local function entry(k,v) log:write(frame,"\t",k,"\t",v,"\n") log:flush() end
local function hook(a,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
local function read(x) return emu.read(x,emu.memType.snesWorkRam) end
local function word(x) return read(x)+256*read(x+1) end
hook(0x00FF00,function()
    local f=assert(io.open(os.getenv("RS_PANEL_STATE"),"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
    local title=tonumber(os.getenv("RS_PANEL_TITLE"))
    assert(read(0xF000)==7 and read(0xF002)==4)
    emu.write(0xF002,title,emu.memType.snesWorkRam)
    emu.write(0xF003,read(0xF003)%64+({128,64,0})[1+title%3],emu.memType.snesWorkRam)
    entry("fixture",title)
end)
dofile(os.getenv("RS_BUSINESS"))(root,hook,entry,read,word,error,function()
    frame=frame+1
    return frame
end)
