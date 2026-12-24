-- Assisted first-turn spell via the combat command list. The field record stays original.
local dir=assert(os.getenv("RS_OUT")).."/"
local id=assert(tonumber(dir:match("/(%x%x)/$"),16))
local source=0x2f36+(id-191)*10
local t=10400
local ram=emu.memType.snesWorkRam
local function r(a)return emu.read(a,ram)end
local function w(a)return r(a)+256*r(a+1)end
local function dump(a,n)
    local bytes={}
    for i=1,n do bytes[i]=string.char(r(a+i-1)) end
    return table.concat(bytes)
end
local function save(key,data)
    local f=assert(io.open(dir..key,"wb"));f:write(data);f:close()
end
local log=assert(io.open(dir.."actions.tsv","w"))
local function note(s)log:write(t," ",s,"\n");log:flush()end
local function hook(pc,f)
    emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0xff00,function()
    local f=assert(io.open(dir.."../start.mss","rb"))
    emu.loadSavestate(f:read("*all"));f:close()
    note(string.format("before %02X %02X %02X %02X",r(0x14e1),r(0x14e2),r(0x24bf),r(0x24ad)))
end)
emu.addMemoryCallback(function(a,v)
    local cpu=emu.getState()
    note(string.format("write %02X%04X %02X",cpu["cpu.k"],cpu["cpu.pc"],v))
    if t==10516 and cpu["cpu.k"]==0xfe and cpu["cpu.pc"]==0xd6df and v==191 then note(string.format("assist 14E2 BF %02X",id)); return id end
end,emu.callbackType.write,0x7e14e2,0x7e14e2,emu.cpuType.snes,emu.memType.snesMemory)
hook(0xc2cd06,function()
    note(string.format("frame %04X %04X %04X %04X %04X %04X",w(0x97a),w(0x97c),w(0x980),w(0x9aa),w(0x99e),w(0x1672)))
end)
local clocks=assert(io.open(dir.."clocks.tsv","w"))
local spoken=0
for _,pc in ipairs({0xc2384b,0xc2384f,0xc2380f,0xc23817,0xc2cbff,0xc2cc03,0xc2cc1a,0xc2cc1e,
                   0xc2cc32,0xc2cc37,0xc244db,0xc1b6ff,0xc2e09c})do
    hook(pc,function()
        local cpu=emu.getState()
        clocks:write(string.format("%d %06X %d %d\n",t,pc,cpu.masterClock,cpu["ppu.scanline"]));clocks:flush()
        note(string.format("%06X %02X%04X %04X %04X %04X %02X %02X %02X %02X %04X %04X %02X",
            pc,r(0x9ac),w(0x9aa),w(0x97e),w(0x980),w(0x99e),r(0x94b),r(0x92a),
            r(0x1581),r(0x249c),w(0x2014),w(0x2094),emu.getState()["cpu.a"]&255))
        if w(0x9aa)==source or pc==0xc2cc37 then save(string.format("%d-%06X.bin",t,pc),dump(0x8000,12288)) end
        if pc==0xc2cc1e then spoken=t+18 end
    end)
end
local data=assert(io.open(dir.."battle.bin","wb"))
emu.addEventCallback(function()
    local pad={a=false,left=false,b=false,up=false,down=false,right=false}
    if t%30<4 and t-t%30~=10590 or t>=10598 and t<10602 then
        pad[t-t%30==10560 and "left" or "a"]=true
    end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if t==10597 then save("command.png",emu.takeScreenshot())end
    if t==spoken then save("speech.png",emu.takeScreenshot())end
    if t==10612 or t==10650 or t%180==0 then save(t..".png",emu.takeScreenshot())end
    data:write(dump(0x2000,0x500),dump(0xf000,0x400),dump(0x914,2))
    if t==13200 then data:close();log:close();clocks:close();emu.stop(0)end
end,emu.eventType.endFrame)
