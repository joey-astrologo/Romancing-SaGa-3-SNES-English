-- Assisted timing fixture. At the single name call, supply only the actor
-- and coordinates observed in the separate Snes9x third-enemy recording.
local dir=assert(os.getenv("RS_OUT")).."/"
local file=assert(io.open(dir.."actor.tsv","w"))
local ram=emu.memType.snesWorkRam
local function w(a)return emu.read(a,ram)+256*emu.read(a+1,ram)end
local function poke(a,b)emu.write(a,b,ram)end
local live=false
local function observe(pc)
    if w(0x9aa)~=0x1200 then return end
    if pc==0xc2c9e2 then
        assert(not live and w(0x97e)==0x190b and w(0x99e)==0x15a6 and w(0x980)==4)
        live=true
        poke(0x97f,0x0a)
        poke(0x99e,0xb5)
    end
    assert(live and w(0x97e)==0x0a0b and w(0x99e)==0x15b5 and w(0x980)==4)
    local s=emu.getState()
    file:write(string.format("%06X %04X %04X %04X %04X %04X %04X %04X %04X %02X %d\n",
        pc,w(0x9aa),w(0x97e),w(0x980),w(0x99e),s["cpu.a"],s["cpu.x"],s["cpu.y"],
        s["cpu.sp"],s["cpu.ps"],s.masterClock))
    file:flush()
    local function dump(key,base,length)
        local b={}
        for j=1,length do b[j]=string.char(emu.read(base+j-1,ram))end
        local f=assert(io.open(dir..string.format("%06X",pc)..key,"wb"))
        f:write(table.concat(b))
        f:close()
    end
    dump(".bin",0x8200,0x3800)
    dump(".dp",0x900,256)
    if pc==0xc2c9e6 then
        live=false
        poke(0x97f,0x19)
        poke(0x99e,0xa6)
    end
end
for _,pc in ipairs({0xc2c9e2,0xc2c9e6}) do
    emu.addMemoryCallback(observe,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile((assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","battle_shortcuts.lua")))
