-- Passive observation. All input and party records come from party_switch.
local root=assert(os.getenv("RS_OUT")).."/"
local trace=assert(io.open(root.."hp.tsv","w"))
local frame=0
local function read(offset) return emu.read(offset,emu.memType.snesWorkRam) end
local function word(offset) return read(offset)+256*read(offset+1) end
local function dump(key,start,n,source)
    local bytes={}
    for i=0,n-1 do bytes[#bytes+1]=string.char(emu.read(start+i,source)) end
    local f=assert(io.open(root..key..".bin","wb"))
    f:write(table.concat(bytes))
    f:close()
end
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addMemoryCallback(function(a,v)
    trace:write(string.format("%d read %06X %02X\n",frame,a,v))
end,emu.callbackType.read,0xfd77c0,0xfd77d0,emu.cpuType.snes,emu.memType.snesMemory)
hook(0xC52E6C,function()
    trace:write(string.format("%d overlay %04X %04X %04X\n",frame,word(0x2b24),word(0x2b26),word(0x610)))
end)
hook(0xE3F531,function()
    trace:write(string.format("%d number %04X %04X %04X\n",frame,word(0x626),word(0xF016+word(0x626)),word(0x610)))
end)
dofile(assert(os.getenv("RS_OPENING")):gsub("opening.lua","party_switch.lua"))
emu.addEventCallback(function()
    frame=frame+1
    local since=frame-13440
    if since>=0 and since<630 and (since%90<=16 or since%90==60) then
        dump(frame.."-tiles",0x2180,128,emu.memType.snesVideoRam)
        dump(frame.."-map",0x9080,384,emu.memType.snesVideoRam)
    end
    if frame==745 or frame==14140 then
        dump(frame.."-post",0x2000,640,emu.memType.snesVideoRam)
        trace:flush()
    end
end,emu.eventType.endFrame)
