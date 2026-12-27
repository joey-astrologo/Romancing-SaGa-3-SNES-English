-- Start before the forest encounter, or replay the right-shoulder shortcut
-- just before Thomas selects an action. Isolate the encounter result selector.
local root=assert(os.getenv("RS_OUT")).."/"
local ram=emu.memType.snesWorkRam
local key=assert(root:match("/([a-z]+)/$"))
local flee=key=="blocked"
local round=key=="fusion" or key=="first" or key=="last"
local t=(flee or round) and 10400 or 9800
local function byte(p) return emu.read(p,ram) end
local function word(p) return byte(p)+256*byte(p+1) end
local function put(p,n)emu.write(p,n%256,ram)end
local function hook(pc,cb)
    emu.addMemoryCallback(cb,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function save(name,data)
    local f=assert(io.open(root..name,"wb"))
    f:write(data)
    f:close()
end
local function dump(a,b)
    local v={}
    for i=a,b do v[#v+1]=string.char(byte(i))end
    return table.concat(v)
end
local log=assert(io.open(root.."panels.tsv","w"))
local finish,original
hook(0xff00,function()
    local f=assert(io.open(root..((flee or round)and "../start.mss" or "../early.mss"),"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
end)
if flee then
    local trace=assert(io.open(root.."sequence.tsv","w"))
    for _,addr in ipairs({0xc23cd9,0xfec14e,0xc23cdd,0xc23ce9,0xc23ced,0xc23beb,0xc2380f})do
        hook(addr,function()
            if t>=10560 then
                local state=emu.getState()
                trace:write(string.format("%d %06X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X\n",
                    t,addr,state["cpu.a"],state["cpu.x"],state["cpu.y"],state["cpu.sp"],word(0x91d),
                    word(0x964),word(0x966),word(0x96a),word(0x972),word(0x974),word(0x97e),word(0x9aa),word(0x921)))
                trace:flush()
            end
        end)
    end
    hook(0xc23be1,function()
        original=byte(0xf4a2)
        put(0xf4a2,original|1)
    end)
    hook(0xc23beb,function()put(0xf4a2,original)end)
elseif round then
    hook(0xc2cc41,function()
        if original then return end
        original={word(0x9aa),byte(0x91e),byte(0x965)}
        local source=({first=0x9b06,last=0x9b0e,fusion=0x9ad4})[key]
        put(0x9aa,source)
        put(0x9ab,source//256)
        put(0x965,({first=0x23,last=0x24,fusion=0x1c})[key])
        put(0x91e,original[2]|16)
    end)
else
    hook(0xc20bcf,function()
        original=byte(0x153c)
        put(0x153c,({surprise=255,player=0,enemy=254})[key])
        if key=='surprise' then
            put(0x91b,byte(0x91b)&127)
            put(0x937,1)
        end
    end)
    hook(0xc20bce,function()put(0x153c,original)end)
end
local function event(tag)
    local s=emu.getState()
    log:write(string.format("%s %d %04X %04X %04X %04X %04X %02X %02X %d\n",
        tag,t,word(0x9aa),word(0x97e),word(0x980),s["cpu.sp"],word(0x914),byte(0x91e),byte(0x965),s.masterClock))
    log:flush()
    save(tag..".bin",dump(0x8200,0x93ff))
end
local pc=flee and 0xc23cd9 or round and 0xc2cc78 or 0xc2ccd2
hook(pc,function()if not finish then event("in")end end)
hook(pc+4,function()
    if finish then return end
    event("out")
    if round then
        put(0x9aa,original[1])
        put(0x9ab,original[1]//256)
        put(0x965,original[3])
        put(0x91e,original[2])
    end
    finish=t+(flee and 52 or 16)
end)
emu.addEventCallback(function()
    local pad={a=t%30<4}
    if (flee or round) and t>=10560 then
        pad={r=flee and t<10564,l=round and t<10564,a=t>=10620 and t<10624}
    end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if flee and t>=10566 and t<=10625 then
        local v={}
        for a=0x4800,0x4dff do v[#v+1]=string.char(emu.read(a,emu.memType.snesVideoRam))end
        save(t..".vram",table.concat(v))
        if t<=10590 or t%10==0 then save(t..".png",emu.takeScreenshot())end
    end
    if finish and t==finish then
        save("panel.png",emu.takeScreenshot())
        save("party.bin",dump(0x2000,0x24ff)..dump(0xf000,0xf3ff))
        log:close() emu.stop(0)
    end
    if t>10900 then log:close() emu.stop(1)end
end,emu.eventType.endFrame)
