-- Observe the spell-cost window from a pre-selection checkpoint.
local dir=assert(os.getenv("RS_OUT")).."/"
local t=10400
local log=assert(io.open(dir.."cost.tsv","w"))
emu.addMemoryCallback(function(a,v)
    local cpu=emu.getState()
    log:write(string.format("%d %02X%04X %06X %02X\n",t,cpu["cpu.k"],cpu["cpu.pc"],a,v))
end,emu.callbackType.read,0xfef8b0,0xfef9cf,emu.cpuType.snes,emu.memType.snesMemory)
local function save(key,bytes)
    local f=assert(io.open(dir..key,"wb"));f:write(bytes);f:close()
end
local function dump(mem,addr,n)
    local data={}
    for i=1,n do data[i]=string.char(emu.read(addr+i-1,mem))end
    return table.concat(data)
end
emu.addMemoryCallback(function()
    local f=assert(io.open(dir.."../start.mss","rb"))
    emu.loadSavestate(f:read("*all"));f:close()
end,emu.callbackType.exec,0xff00,0xff00,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()
    if t%30<4 and t-t%30~=10590 or t>=10598 and t<10602 then
        if t-t%30==10560 then emu.setInput({left=true},0) else emu.setInput({a=true},0)end
    end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if t==10455 or t==10593 then
        save(t..".png",emu.takeScreenshot())
        save(t.."-vram.bin",dump(emu.memType.snesVideoRam,0,65536))
        save(t.."-wram.bin",dump(emu.memType.snesWorkRam,0,131072))
    end
    if t==10595 then log:close();emu.stop(0)end
end,emu.eventType.endFrame)
