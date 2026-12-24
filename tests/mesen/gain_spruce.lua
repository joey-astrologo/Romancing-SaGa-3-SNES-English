-- Resume the normal five-person forest encounter before entering battle.
local root=assert(os.getenv("RS_OUT")).."/"
local mp=os.getenv("RS_CASE")=="mp"
local form=mp and 2 or assert(tonumber(os.getenv("RS_CASE")))
local t=9800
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
    assert(r(0xf322)==10)
    if form~=10 then emu.write(0xf322,form,emu.memType.snesWorkRam) end
    rec(0)
end)
for _,pc in ipairs({0xc2cc78,0xc2da40,0xc2db7c,0xc2dbe6,0xc2cd9e,0xc2cda2,
                     0xc2cdde,0xc2cde2,0xc2ce3b,0xc2ce3f,0xc2cee6,0xc2cf4b,0xc2e09c}) do
    hook(pc,rec)
end
hook(0xc2db7c,function()
    dump("positions",0x164b,54)
    dump("party",0x2280,5*128)
    dump("players",0xf000,0x46a)
end)
-- Optional assisted Whirlwind replay. Set Ellen's Soryu usage and cap
-- competing WP after the enemies fall, before the native growth rolls.
if mp then
    hook(0x00ff07,function()
        if t~=11864 then return end
        assert(w(0x2014)==0 and w(0x2094)==0 and r(0x2380)==1 and r(0xf080)==1)
        dump("pre",0x2380,128)
        dump("field",0xf080,128)
        local function put(n,v) emu.write(n,v,emu.memType.snesWorkRam) end
        for _,p in ipairs({0x2380,0xf080}) do
            put(p+0x2a,1) put(p+0x1b,250) put(p+0x1d,0)
        end
        put(0x23b4,0) put(0x23b5,4)
    end)
end
local rng=assert(io.open(root.."rng.tsv","w"))
for _,pc in ipairs({0xc2dbe6,0xc2dc7c,0xc2dcc7,0xc2dd25,0xc2cdde,0xc2cde2,0xc2e09c}) do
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
