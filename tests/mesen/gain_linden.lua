-- Start before the existing Gwayne award checks. Set one skill's level
-- and usage bit, cap the competing gains and let the game roll the award.
local root=assert(os.getenv("RS_OUT")).."/"
local case=assert(os.getenv("RS_CASE"))
local mp=case=="mp"
local id=mp and 5 or assert(tonumber(case))
local t=11000
local cue=id==3 and 11191 or id==4 and 11192 or 11193
local log=assert(io.open(root.."trace.tsv","w"))
local function read(a) return emu.read(a,emu.memType.snesWorkRam) end
local function word(a) return read(a)+256*read(a+1) end
local function put(a,v) emu.write(a,v%256,emu.memType.snesWorkRam) end
local function hook(a,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
local function save(name,bytes)
    local f=assert(io.open(root..name,"wb"))
    f:write(bytes) f:close()
end
local function dump(name,a,n,mem)
    local bytes={}
    for i=0,n-1 do bytes[i+1]=string.char(emu.read(a+i,mem or emu.memType.snesWorkRam)) end
    save(name..".bin",table.concat(bytes))
end
local function record(pc)
    log:write(string.format("%d %06X %02X%04X %04X %04X %02X %04X %04X %02X %02X\n",
        t,pc,read(0x9ac),word(0x9aa),word(0x97e),word(0x980),read(0x93d),word(0x9b8),
        word(0x22b4),read(0x22a5+id),read(0x229d)))
    log:flush()
end
hook(0x00ff00,function()
    local f=assert(io.open(os.getenv("RS_STATE"),"rb"))
    emu.loadSavestate(f:read("*all")) f:close()
    assert(read(0xf000)==7 and word(0x2296)==999 and word(0x22b4)==0x8000)
    dump("original",0x2280,128)
    put(0x22a5+id,1) put(0xf025+id,1)
    put(0x22b4,0x8000>>id) put(0x22b5,0x8000>>(id+8))
    put(0x229b,250) put(0xf01b,250)
    if not mp then put(0x229d,250) put(0xf01d,250) end
    dump("setup",0x2280,128)
    record(0)
end)
for _,pc in ipairs({0xc2dbe6,0xc2dd92,0xc2cdf7,0xc2ce26,0xc2ce3b,0xc2ce3f,
                     0xc2cdcc,0xc2cdde,0xc2cde2,0xc2cee6,0xc2ceea}) do hook(pc,record) end
hook(0xc2dbe6,function() dump("rates",0x1489,17) end)
local before=mp and 0xc2cdde or 0xc2ce3b
local after=before+4
hook(before,function() dump("before",0x9800,4096) end)
hook(after,function() dump("after",0x9800,4096) end)
emu.addEventCallback(function()
    if (t-8098)%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if t>=11185 and t<cue then emu.takeScreenshot() end
    if t==cue then
        save("gain.png",emu.takeScreenshot())
        dump("video",0,65536,emu.memType.snesVideoRam)
        dump("oam",0,544,emu.memType.snesSpriteRam)
    end
    if t==11250 then
        dump("end",0xf000,0x46a)
        record(1) log:close() emu.stop(0)
    end
end,emu.eventType.endFrame)
