-- Use the forest encounter and activate Commander Mode at battle entry.
local root=assert(os.getenv("RS_OUT")).."/"
local ram=emu.memType.snesWorkRam
local function byte(p)return emu.read(p,ram)end
local function word(p)return byte(p)+256*byte(p+1)end
local function hook(pc,f)emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
local function save(name,data)
    local f=assert(io.open(root..name,"wb"))
    f:write(data)
    f:close()
end
local function read(path)
    local f=assert(io.open(root..path,"rb"))
    local s=f:read("*all")
    f:close()
    return s
end
local t=9800
local key=root:match("([^/]+)/$")
local seq=read("../"..key..".txt")
local function put(addr,x)emu.write(addr,x,ram)end
local function dump(a,n)
    local data={}
    for j=1,n do data[j]=string.char(byte(a+j-1))end
    return table.concat(data)
end
local log=assert(io.open(root.."draw.tsv","w"))
local function event(pc)
    local s=emu.getState()
    log:write(string.format("%d %06X %02X %04X %04X %04X %04X %04X %02X %04X %04X %02X %04X %04X %04X %04X %04X %02X %02X\n",
        t,pc,byte(0x9ac),word(0x9aa),word(0x97e),word(0x980),word(0x97a),word(0x97c),byte(0x965),
        word(0x929),word(0x938),byte(0xf329),word(0xf4a2),s["cpu.sp"],word(s["cpu.sp"]+1),word(s["cpu.sp"]+4),word(0x9a2),byte(0x94b),byte(0x91e)))
end
hook(0xff00,function()emu.loadSavestate(read("../start.mss"))end)
local once=false
hook(0xc2271d,function()
    if once then return end
    once=true
    if key:match("^pack") or key:match("^moves") then
        local entries=key:match("^pack") and {3,0x3a,1,0x16,12,0x01,99} or {5,10,0x20,0x21,0x33,0xfe}
        local base=key:match("^pack") and 0x14f8 or 0x14ed
        for i,v in ipairs(entries)do put(base+i-1,v)end
    end
end)
hook(0xc20bcf,function()
    event(0xc20bcf)
    emu.write(0xf329,0,ram)
end)
for _,p in ipairs({0xc2ef77,0xc20c4d,0xc2e6fa,0xc2326c,0xc234bb,0xc2289a,0xc2efa6,0xc228f8,0xc229aa,0xc234e3,
                   0xfeaada,0xfeb6a5,0x5a7000,0xc2e68a,0x704240,0xfea414}) do
    hook(p,function()event(p)end)
end
local clock=assert(io.open(root.."clock.tsv","w"))
local function sample(msg)
    local state=emu.getState()
    clock:write(string.format("%d %s %04X %04X %02X %02X %04X %04X %d\n",t,msg,word(0x914),word(0xd018),
        byte(0x2087),byte(0x93a),word(0x929),word(0x938),state.masterClock))
end
for _,pc in ipairs({0xc2289a,0xc2289e,0xc2326f,0xc23273,0xc2ead8,0xc2eadc,0xc2271d,0xc21e7d,0xc2e790,0xc2e842,0xc2e85c,0xc22a5f,0xc2342f,0xc23433,0xc235f2,0xc235f6,0xc228f8,0xc228fc,0xc234bb,0xc234bf}) do
    hook(pc,function()sample(string.format("%06X",pc))end)
end
emu.addMemoryCallback(function(a,v)
    if t>=10465 then
        local state=emu.getState()
        sample(string.format("w%04X-%02X",state["cpu.pc"],v))
    end
end,emu.callbackType.write,0x7e2087,0x7e2087,emu.cpuType.snes,emu.memType.snesMemory)
local buttons={a='a',b='b',X='x',Y='y',l='l',r='r',U='up',D='down',L='left',R='right',s='start'}
emu.addEventCallback(function()
    local pad={a=t<10500 and t%30<4}
    if t>=10560 and t%60<4 then
        local i=(t-10560)//60+1
        local key=buttons[seq:sub(i,i)]
        if key then pad[key]=true end
    end
    emu.setInput(pad,0)
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if t==10482 or (t>=10550 and t%60==50) then
        sample("screen")
        save(t..".png",emu.takeScreenshot())
        if t>10500 then
            save(t..".bin",dump(0xf000,0x300)..dump(0x2000,0x500)..dump(0x14ed,35)..dump(0x928,20)..dump(0x153d,15))
        end
        log:flush()
    end
    if t>=10555+#seq*60 then
        clock:close()
        log:close()
        emu.stop(0)
    end
end,emu.eventType.endFrame)
