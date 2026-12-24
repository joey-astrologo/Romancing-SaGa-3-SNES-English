-- Normal cold boot, open Spells for each member, then inspect Thomas's Sweep
-- to exercise the existing equipped technique and two-line help path.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local log=assert(io.open(root.."spells.tsv","w"))
local function r(x) return emu.read(x,emu.memType.snesWorkRam) end
local function w(x) return r(x)+256*r(x+1) end
local function save(name,data)
    local f=assert(io.open(root..name,"wb"))
    f:write(data)
    f:close()
end
local function dump(name,addr,n)
    local data={}
    for j=addr,addr+n-1 do data[#data+1]=string.char(r(j)) end
    save(name..".bin",table.concat(data))
end
local function record(fmt,...)
    log:write(frame," ",string.format(fmt,...),"\n")
    log:flush()
end
local index=0
local function watch(pc)
    if frame<13400 then return end
    if pc==0xC542A1 then
        record("help %02X",emu.getState()["cpu.x"])
    elseif pc==0xC5D7A3 or pc==0xC5DDA0 then
        index=index+1
        record("%06X %02X%04X %02d %04X",pc,r(0x677),w(0x675),r(0x606),w(0x60A))
        dump(index.."-before",0x2B28,1920)
    else
        record("%06X %d",pc,index)
        dump(index.."-after",0x2B28,1920)
    end
end
for _,pc in ipairs({0xC542A1,0xC5D7A3,0xC5DDA0,0xC5D7A6,0xC5DDA3}) do
    emu.addMemoryCallback(watch,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(os.getenv("RS_OPENING")))
local keys={[13320]="select",[13440]="down",[13470]="down",[13500]="a",
    [13560]="a",[13650]="b",[13710]="down",[13740]="a",[13830]="b",[13890]="down",
    [13920]="a",[14010]="b",[14070]="down",[14100]="a",[14190]="down",[14250]="a",
    [14340]="b",[14400]="down",[14460]="a",[14550]="b",[14610]="down",[14670]="a",
    [14760]="b",[14820]="b",[14880]="up",[14940]="a",[15000]="down",[15030]="down",
    [15060]="down",[15090]="down",[15150]="a",[15240]="left"}
emu.addEventCallback(function()
    if frame>=13140 then
        local pad={a=false}
        local key=keys[frame-frame%30]
        if key and frame%30<4 then pad[key]=true end
        emu.setInput(pad,0)
    end
end,emu.eventType.inputPolled)
local shots={[13616]="Julian",[13796]="Ellen",[13976]="Sarah",[14156]="Thomas",
             [14216]="wrapped",[14296]="confirm",[14516]="Khalid",[14726]="Monika",
             [15206]="skills",[15296]="sweep"}
emu.addEventCallback(function()
    frame=frame+1
    if frame==13430 then
        save("party.png",emu.takeScreenshot())
        save("place.bin",string.char(r(0xF30E)))
    end
    local shot=shots[frame]
    if shot then
        record("screen %s %d %d",shot,r(0xF19C),r(0xF19D))
        save(shot..".png",emu.takeScreenshot())
        dump(shot,0xF000,0x400)
    end
end,emu.eventType.endFrame)
