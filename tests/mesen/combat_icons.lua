-- Observe the party status animation separately from the popup words.
local dir=assert(os.getenv("RS_OUT")).."/"
local blind=dir:find("/blind/")~=nil
local t=10400
local log=assert(io.open(dir.."icons.tsv","w"))
local ram=emu.memType.snesWorkRam
local function r(a)return emu.read(a,ram)end
local function w(a)return r(a)+256*r(a+1)end
local function save(name,data)
    local f=assert(io.open(dir..name,"wb"));f:write(data);f:close()
end
local function dump(mem,start,n)
    local s={}
    for i=1,n do s[i]=string.char(emu.read(start+i-1,mem))end
    return table.concat(s)
end
local function note(s)log:write(t," ",s,"\n");log:flush()end
local function hook(pc,f)emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
hook(0xff00,function()
    local f=assert(io.open(dir.."../start.mss","rb"))
    emu.loadSavestate(f:read("*all"));f:close()
    note(string.format("initial %02X %04X",r(0x2280),w(0x2285)))
    if blind then
        emu.write(0x2286,128,ram)
        note("assist 2286 80")
    end
end)
hook(0xc1bd94,function()
    note(string.format("status %02X %02X %04X %04X",r(0x11bd),r(0x1140),w(0x2285),emu.getState()["cpu.y"]))
end)
emu.addMemoryCallback(function(a,v)
    local cpu=emu.getState()
    note(string.format("write %02X%04X %02X",cpu["cpu.k"],cpu["cpu.pc"],v))
end,emu.callbackType.write,0x7e1140,0x7e1140,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
    if t%30<4 and t-t%30~=10590 or t>=10598 and t<10602 then
        if t-t%30==10560 then emu.setInput({left=true},0) else emu.setInput({a=true},0)end
    end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if (t>=10580 and t<=10597) or (t>=10790 and t<=10860) then
        save(t..".bin",dump(emu.memType.snesSpriteRam,0,544)..dump(emu.memType.snesCgRam,0,512)..
                       dump(emu.memType.snesVideoRam,0x8000,2048))
        save(t..".png",emu.takeScreenshot())
    end
    if t==10861 then note("done");log:close();emu.stop(0)end
end,emu.eventType.endFrame)
