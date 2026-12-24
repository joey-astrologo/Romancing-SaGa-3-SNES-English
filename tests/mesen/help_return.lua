-- Extended controller-only followthrough after closing the field menu.
HELP_CAST=true
local dir=assert(os.getenv("RS_OUT")).."/"
local t=0
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function save(name,bytes)
    local f=assert(io.open(dir..name,"wb"))
    f:write(bytes);f:close()
end
local function dump(mem,addr,n)
    local s={}
    for i=1,n do s[i]=string.char(emu.read(addr+i-1,mem)) end
    return table.concat(s)
end
local log=assert(io.open(dir.."field.bin","wb"))
local checkpoint=false
local function hook(pc,fn)emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
hook(0xff07,function()
    if t==13300 and not checkpoint then
        checkpoint=true;save("start.mss",emu.createSavestate())
    end
end)
dofile((assert(os.getenv("RS_OPENING")):gsub("opening.lua","help_use.lua")))
emu.addEventCallback(function()
    t=t+1
    if t==13300 or t==14495 or t==14975 or t==15050 or t==15090 or
       (t>=15094 and t<=15110) or t==15140 or t==15200 or t==15500 then
        save(t..".ram",dump(emu.memType.snesWorkRam,0,131072))
    end
    if t>=15090 and t<=15500 then
        log:write(dump(emu.memType.snesSpriteRam,0,544))
        log:write(dump(emu.memType.snesWorkRam,0xf000,1024))
        if t%40==0 or t==15100 or t==15500 then save(t..".png",emu.takeScreenshot()) end
    end
    if t==15500 then log:close()end
end,emu.eventType.endFrame)
