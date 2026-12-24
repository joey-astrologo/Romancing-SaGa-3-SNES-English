-- Yew-only display fixture. No field record changes or gameplay overrides on disk.
local dir=assert(os.getenv("RS_OUT")).."/"
local id=assert(tonumber(dir:match("/(%x%x)/$"),16))
local source=0x27c0+10*id
local dim=dir:match("/dim/%x%x/$")~=nil
local boosted=dir:match("/assisted/%x%x/$")~=nil
local t,spoken,done=10400,0,0
local ram=emu.memType.snesWorkRam
local function r(a)return emu.read(a,ram)end
local function w(a)return r(a)+256*r(a+1)end
local function store(a,n)emu.write(a,n%256,ram);emu.write(a+1,n//256,ram)end
local function dump(a,n)
    local bytes={}
    for i=1,n do bytes[i]=string.char(r(a+i-1)) end
    return table.concat(bytes)
end
local function save(key,data)
    local f=assert(io.open(dir..key,"wb"));f:write(data);f:close()
end
local log=assert(io.open(dir.."spell.tsv","w"))
local function note(s)log:write(t," ",s,"\n");log:flush()end
local function hook(pc,f)
    emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local slots=assert(io.open(dir.."slots.tsv","w"))
for _,pc in ipairs({0xc2380f,0xc23813,0xc23817}) do
    hook(pc,function()
        if w(0x9aa)==source then
            local cpu=emu.getState()
            slots:write(string.format("%d %06X %04X %04X %04X %04X %04X %04X %04X %d\n",
              t,pc,w(0x9aa),w(0x964),w(0x97e),w(0x980),cpu["cpu.a"],cpu["cpu.x"],cpu["cpu.y"],cpu.masterClock))
            slots:flush()
            save(string.format("dp-%06X.bin",pc),dump(0x900,256))
        end
    end)
end
hook(0xff00,function()
    local f=assert(io.open(dir.."../../start.mss","rb"))
    emu.loadSavestate(f:read("*all"));f:close()
    note(string.format("before %04X %d %d %d %d",w(0x249c),w(0x2014),w(0x2016),w(0x2094),w(0x2096)))
    if dim then emu.write(0x249c,0,ram) end
    if boosted then
        store(0x249c,0x6363)
        for _,p in ipairs({0x2014,0x2016,0x2094,0x2096}) do store(p,999) end
    end
    note(string.format("battle %04X %d %d %d %d",w(0x249c),w(0x2014),w(0x2016),w(0x2094),w(0x2096)))
end)
emu.addMemoryCallback(function(a,v)
    local cpu=emu.getState()
    if t==10516 and cpu["cpu.k"]==0xfe and cpu["cpu.pc"]==0xd6df and v==191 then
        note(string.format("list 14E2 BF %02X",id))
        if id~=191 then return id end
    end
end,emu.callbackType.write,0x7e14e2,0x7e14e2,emu.cpuType.snes,emu.memType.snesMemory)
for _,pc in ipairs({0xc2384b,0xc2384f,0xc2380f,0xc23817,0xc2cbff,0xc2cc03,0xc2cc1a,0xc2cc1e,0xc2cc32,0xc2cc37,0xc2e09c})do
    hook(pc,function()
        if (w(0x9aa)~=source or r(0x9ac)~=0xfd) and pc~=0xc2e09c and (spoken==0 or pc~=0xc2cc37 and pc~=0xc2cc32) then return end
        note(string.format("%06X %02X%04X %04X %04X %04X %02X %02X %02X %02X %04X %04X %02X",
            pc,r(0x9ac),w(0x9aa),w(0x97e),w(0x980),w(0x99e),r(0x94b),r(0x92a),
            r(0x1581),r(0x249c),w(0x2014),w(0x2094),emu.getState()["cpu.a"]&255))
        if pc==0xc2380f or pc==0xc23817 then save(string.format("%06X.bin",pc),dump(0x8000,12288)) end
        if pc==0xc2cc1a or pc==0xc2cc1e or pc==0xc2cc37 then save(string.format("%06X.bin",pc),dump(0x8000,12288)) end
        if pc==0xc2cc1e then spoken=t+18 end
        if pc==0xc2e09c then done=t+2 end
    end)
end
emu.addEventCallback(function()
    local pad={a=false,left=false,b=false,up=false,down=false,right=false}
    if t%30<4 and t-t%30~=10590 or t>=10598 and t<10602 then
        pad[t-t%30==10560 and "left" or "a"]=true
    end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
local frames=assert(io.open(dir.."frames.bin","wb"))
emu.addEventCallback(function()
    t=t+1
    frames:write(dump(0x2000,0x500),dump(0x914,2))
    if t==10597 then save("command.png",emu.takeScreenshot())end
    if t==spoken then save("speech.png",emu.takeScreenshot())end
    if (spoken>0 and t==spoken+320) or t==done or t==12400 or dim and t==10650 then
        note(string.format("end %02X %d %d",r(0x249c),w(0x2014),w(0x2094)))
        log:close();frames:close();slots:close();emu.stop(0)
    end
end,emu.eventType.endFrame)
