-- Reproduce Whirlwind before the growth checks. The saved checkpoint
-- is taken before editing usage, levels, caps or opponent rating.
local root=assert(os.getenv("RS_OUT")).."/"
local case=assert(os.getenv("RS_CASE"))
local t=case=="save" and 9800 or 11864
local log=assert(io.open(root.."trace.tsv","w"))
local function r(a) return emu.read(a,emu.memType.snesWorkRam) end
local function w(a) return r(a)+256*r(a+1) end
local function hook(a,f)
    emu.addMemoryCallback(f,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
local function save(name,bytes)
    local f=assert(io.open(root..name,"wb"))
    f:write(bytes)
    f:close()
end
local function dump(name,addr,n,mem)
    local bytes={}
    for i=1,n do bytes[i]=string.char(emu.read(addr+i-1,mem or emu.memType.snesWorkRam)) end
    save(name..".bin",table.concat(bytes))
end
local function rec(pc)
    log:write(string.format("%d %06X %04X %02X%04X %04X %04X %04X %02X %04X %04X %02X %d %d %d\n",
        t,pc,w(0x9b8),r(0x9ac),w(0x9aa),w(0x97a),w(0x97e),w(0x980),r(0x93d),
        w(0x99e),w(0x9a0),r(0x92d),w(0x2014),w(0x2094),w(0xF31A)))
    log:flush()
end
hook(0x00ff00,function()
    local f=assert(io.open(os.getenv("RS_STATE"),"rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()

    if case=="save" then
        assert(r(0xf322)==10)
        emu.write(0xf322,2,emu.memType.snesWorkRam)
        return
    end
    assert(r(0xf322)==2 and w(0x2014)==0 and w(0x2094)==0)
    dump("original",0x2000,0x500)
    dump("original-field",0xf000,0x46a)
    local z=case=="forest" and 10 or case=="khalid" and 1 or assert(tonumber(case))
    local function put(n,v) emu.write(n,v%256,emu.memType.snesWorkRam) end
    if case~="forest" then put(0x2032,30) end
    for i=0,4 do
        local a=0x2280+i*128
        local id=r(a)
        local j=(z+i)%11
        for _,p in ipairs({a,0xf000+128*id}) do
            put(p+0x25+j,1) put(p+0x1b,250) put(p+0x1d,250)
            put(p+0x16,231) put(p+0x17,3)
        end
        put(a+0x34,0x8000>>j) put(a+0x35,0x8000>>(j+8))
    end
    if case=="khalid" then
        -- Add Sword to his Axe/Club use, letting the game roll both.
        put(0x22a5,1) put(0xf225,1) put(0x22b5,0xc0)
    end
    dump("setup",0x2000,0x500)
    dump("setup-field",0xf000,0x46a)
    rec(0)
end)
for _,pc in ipairs({0xc2cc78,0xc2da40,0xc2db7c,0xc2dbe6,0xc2cd9e,0xc2cda2,
                     0xc2cdde,0xc2cde2,0xc2cdf7,0xc2ce26,0xc2ce3b,0xc2ce3f,0xc2cee6,0xc2cf4b,0xc2e09c}) do
    hook(pc,rec)
end

hook(0xc2ce3b,function()
    dump(t.."-pre",0x8000,0x4000)
end)
hook(0xc2db7c,function()
    dump("positions",0x164b,54)
    dump("party",0x2280,5*128)
    dump("players",0xf000,0x46a)
end)
hook(0x00ff07,function()
    if case=="save" and t==11864 then
        assert(w(0x2014)==0 and w(0x2094)==0)
        save("victory.mss",emu.createSavestate())
        rec(0xff07)
        log:close()
        emu.stop(0)
    end
end)
hook(0xc2dbe6,function()
    dump(string.format("rates-%04X",w(0x9b8)),0x1489,17)
end)
local rng=assert(io.open(root.."rng.tsv","w"))
for _,pc in ipairs({0xc2dbe6,0xc2dd82,0xc2dd92,0xc2dc7c,0xc2dcc7,0xc2dd25,0xc2cdde,0xc2cde2,0xc2e09c}) do
    hook(pc,function()
        rng:write(string.format("%d %06X %04X %04X %02X %02X %04X\n",
            t,pc,w(0x9b8),w(0x914),r(0x9bf),r(0x1498),w(w(0x9b8)+0x34)))
        rng:flush()
    end)
end
local shot,last
hook(0xc2e09c,function() last=t+130 end)
for _,pc in ipairs({0xc2cda2,0xc2cde2,0xc2ce3f}) do
    hook(pc,function()
        shot=t+7
        dump(shot.."-gain",0x8000,0x4000)
    end)
end
emu.addEventCallback(function()
    if t%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if shot and t<=shot then
        local png=emu.takeScreenshot()
        if t==shot then
            save(t..".png",png)
            dump(t.."-vram",0,65536,emu.memType.snesVideoRam)
            dump(t.."-oam",0,544,emu.memType.snesSpriteRam)
        end
    end
    if t==last then
        dump("end",0xf000,0x46a)
        rec(1) log:close() emu.stop(0)
    elseif t>14000 then emu.stop(1) end
end,emu.eventType.endFrame)
