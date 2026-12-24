-- Replay only the battle with the eight-byte name substituted at the
-- pre-battle checkpoint. Keep the original party, equipment and inputs.
local root=assert(os.getenv("RS_OUT")).."/"
local t=10400
local function hook(a,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
local function read(x) return emu.read(x,emu.memType.snesWorkRam) end
local function word(x) return read(x)+256*read(x+1) end
local log=assert(io.open(root.."trace.tsv","w"))
hook(0x00ff00,function()
    local f=assert(io.open(os.getenv("RS_STATE"),"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
    local name=assert(os.getenv("RS_NAME_BYTES"))
    assert(#name==16)
    for i=0,7 do
        emu.write(0xf300+i,tonumber(name:sub(2*i+1,2*i+2),16),emu.memType.snesWorkRam)
    end
    log:write(t,"\tname\t",name,"\n")
end)
emu.addEventCallback(function()
    local function press(key) emu.setInput({[key]=true},0) end
    if t<10680 then
        if t%30<4 then press("a") end
    elseif t<10684 then press("down")
    elseif t>=10710 and t<10714 then press("a")
    elseif t>=10730 and t<10734 then press("up")
    elseif t>=10755 and (t-10755)%30<4 then press("a") end
end,emu.eventType.inputPolled)
local samples={[10680]=1,[10700]=1,[10730]=1,[10750]=1,[11460]=1,[11485]=1,[11570]=1,[11650]=1,[12360]=1}
emu.addEventCallback(function()
    t=t+1
    if samples[t] then
        log:write(string.format("%d\tcombat\t%02X %02X %02X %02X %d %d %d\n",
            t,read(0x2380),read(0x1563),read(0x1560),read(0x1565),read(0x239a),word(0x2014),word(0x2094)))
    end
    if t==12365 then
        log:write(t,"\tdone\t0\n")
        log:close()
        emu.stop(0)
    end
end,emu.eventType.endFrame)
dofile(assert(os.getenv("RS_WINDOWS")))(root,hook,read,word,function() return t end)
