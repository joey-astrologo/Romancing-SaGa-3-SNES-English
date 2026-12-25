-- Use Thomas's ordinary Squall control sequence. No RAM writes.
local dir=assert(os.getenv("RS_OUT")).."/"
local warm=dir:find("/ordinary%-attack/")~=nil
local t=warm and 10400 or 0
local ram=emu.memType.snesWorkRam
local function r(a)return emu.read(a,ram)end
local function w(a)return r(a)+256*r(a+1)end
local function dump(addr,n)
    local chunks={}
    for i=1,n do chunks[i]=string.char(r(addr+i-1)) end
    return table.concat(chunks)
end
local function save(key,bytes)
    local file=assert(io.open(dir..key,"wb"));file:write(bytes);file:close()
end
local log=assert(io.open(dir.."labels.tsv","w"))
local function hook(pc,f)emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
local function note(s)log:write(t," ",s,"\n");log:flush()end
local shot={}
for _,pc in ipairs({0xc2384f,0xc23853,0xc2380f,0xc23817,0xc2cc1a,0xc2cc1e,0xc2cc78,0xc244db,0xc2c9e2,
                   0xc1b8fc,0xc1b96d,0xc1b9ee,0xc2e09c,0xc1b6ff,0xc2cbff,0xc2cd06})do
    hook(pc,function()
        local label=string.format("%06X %02X%04X %04X %04X %04X %04X %02X %02X",pc,
            r(0x9ac),w(0x9aa),w(0x97e),w(0x980),w(0x99e),w(0x97c),r(0xf28),r(0x249c))
        note(label)
        if pc==0xc2cc1a or pc==0xc2384f or pc==0xc2cc78 or pc==0xc1b6ff then shot[t+18]=true end
        if w(0x9aa)==0x2f36 or (pc==0xc2cc1e and t>=11500) then
            save(t.."-"..string.format("%06X",pc)..".bin",dump(0x8000,0x3000))
        end
    end)
end
hook(0xff07,function()
    if t==10400 then save("start.mss",emu.createSavestate())end
end)
if warm then
    hook(0xff00,function()
        local f=assert(io.open(dir.."../start.mss","rb"))
        emu.loadSavestate(f:read("*all"));f:close()
    end)
else
    dofile((assert(os.getenv("RS_OPENING")):gsub("opening.lua","help_squall.lua")))
end
local data=assert(io.open(dir.."combat.bin","wb"))
emu.addEventCallback(function()
    if t>=10400 and t<13300 then
        local pad={a=false,left=false,b=false,up=false,down=false,right=false}
        if warm then pad.a=t%30<4
        elseif (t%30<4 and t-t%30~=10590) or (t>=10598 and t<10602) then
            local key=t-t%30==10560 and "left" or "a"
            pad[key]=true
        end
        emu.setInput(pad,0)
    end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if warm and t>=10900 and t<10960 then
        local oam={}
        for i=1,544 do oam[i]=string.char(emu.read(i-1,emu.memType.snesSpriteRam))end
        save(t.."-oam.bin",table.concat(oam))
        save(t.."-stun.png",emu.takeScreenshot())
    end
    if t>=10587 and t<=10599 then save("phase"..t..".png",emu.takeScreenshot())end
    if t==10593 then save("command.png",emu.takeScreenshot())end
    if shot[t] then
        save(t.."-label.png",emu.takeScreenshot())
        save(t.."-label.bin",dump(0x8000,0x3000))
    end
    if t>10400 and t<=13200 then
        data:write(dump(0x2000,0x500),dump(0xf000,0x400),dump(0x914,2))
    end
    if t==13200 then
        data:close()
        if warm then log:close();emu.stop(0)end
    end
    if t==15100 then log:close()end
end,emu.eventType.endFrame)
