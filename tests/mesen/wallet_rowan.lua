-- Isolated rooftop victory. Intervene once, before the ordinary award check.
-- Leave the decimal buffer, payment decision, bank and draw routines alone.
local root=assert(os.getenv("RS_OUT")).."/"
local path=assert(os.getenv("RS_STATE"))
local initial=tonumber(assert(os.getenv("RS_WALLET")))
local award=tonumber(assert(os.getenv("RS_PAYOUT")))
local t=12404
local ram=emu.memType.snesWorkRam
local vram=emu.memType.snesVideoRam
local function read(a) return emu.read(a,ram) end
local function word(a) return read(a)+256*read(a+1) end
local function writeword(a,v)
    emu.write(a,v%256,ram)
    emu.write(a+1,v//256,ram)
end
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function save(name,data)
    local f=assert(io.open(root..name,"wb"))
    f:write(data)
    f:close()
end
local function dump(name,addr,size,kind)
    local bytes={}
    for i=1,size do bytes[i]=string.char(emu.read(addr+i-1,kind or ram)) end
    save(name..".bin",table.concat(bytes))
end
local function snapshot(name)
    dump(name.."-wram",0,131072)
    dump(name.."-vram",0,65536,vram)
end
local capture=dofile(assert(os.getenv("RS_TEST")).."/reward_willow.lua")(root,hook,read,word,function()return t end,nil,true)
local log=assert(io.open(root.."wallet.tsv","w"))
local function sample(tag)
    local cpu=emu.getState()
    log:write(string.format("%d %s %d %d %d %d %04X %04X %02X %04X %04X %04X %02X%04X %04X %04X %02X %d\n",
        t,tag,word(0xf31a),word(0x1487),word(0xf31c),word(0xf31e),
        cpu["cpu.sp"],cpu["cpu.d"],cpu["cpu.dbr"],cpu["cpu.a"],cpu["cpu.x"],cpu["cpu.y"],
        read(0x9ac),word(0x9aa),word(0x97e),word(0x980),read(0x91a),cpu.masterClock))
    log:flush()
end
hook(0x00FF00,function()
    local file=assert(io.open(path,"rb"))
    emu.loadSavestate(file:read("*all"))
    file:close()
    assert(word(0xf31a)==100)
    sample("start")
end)
local reached=false
hook(0xC2E1A2,function()
    assert(not reached and word(0xf31a)==100 and word(0x1487)==76)
    reached=true
    sample("source")
    dump("source",0,131072)
    if initial~=100 then writeword(0xf31a,initial) end
    if award~=76 then writeword(0x1487,award) end
    dump("input",0,131072)
    sample("input")
end)
for _,pc in ipairs({0xC2E1B2,0xC2E1BA,0xC2E1C6,0xC2E1CE,0xC2CF11,0xC2CF4B,0xC2CF4F,
                     0xC2CF70,0xC2CFAA,0xC2CFAE,0xC2CFBD,0xC2CFC1,0xC2E1D4}) do
    hook(pc,function()
        local tag=string.format("%06X",pc)
        sample(tag)
        if pc==0xC2CF70 then dump("digits",0x9d7,read(0x91a)) end
        if pc==0xC2CFAA or pc==0xC2CFAE or pc==0xC2CFBD or pc==0xC2CFC1 then
            dump(tag,0x8a00,2048)
        end
        if pc==0xC2E1D4 then dump("return",0,131072) end
    end)
end
emu.addEventCallback(function()
    if (t-8947)%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    -- Mesen may finish one last frame after the stop request.
    if t>=12480 then return end
    t=t+1
    sample("frame")
    capture(t)
    if (t==12455 and award~=0) or (t==12440 and award==0) then
        save(t..".png",emu.takeScreenshot())
        snapshot(t)
    elseif t==12423 or t==12466 then
        snapshot(t)
    elseif t>=12434 and t<12455 then
        emu.takeScreenshot()
    end
    if t==12480 then
        snapshot(t)
        sample("end")
        emu.stop(0)
    end
end,emu.eventType.endFrame)
