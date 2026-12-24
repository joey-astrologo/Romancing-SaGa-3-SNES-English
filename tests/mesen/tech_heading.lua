-- Navigate every skill heading and return without modifying party data.
local root=assert(os.getenv("RS_OUT")).."/"
local frame=0
local log=assert(io.open(root.."heading.tsv","w"))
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
local function watch(pc)
    if frame<13400 then return end
    local i=r(0x6D8)
    record("%06X %d %04X %04X %04X",pc,i,w(0x675),w(0x2B24),w(0x2B26))
    dump(i..(pc==0xC54629 and "-before" or "-after"),0x2B28,320)
end
for _,pc in ipairs({0xC54629,0xC5462E}) do
    emu.addMemoryCallback(watch,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
dofile(assert(os.getenv("RS_OPENING")))
local keys={[13320]="select",[13440]="down",[13470]="a",[13500]="down",
            [13530]="down",[13560]="down",[13590]="down"}
keys[13620]="a"
local shots={}
for i=0,8 do
    local first=13680+i*180
    keys[first]="a"
    keys[first+90]="b"
    if i<8 then keys[first+150]="down" end
    shots[first+56]=tostring(i)
    shots[first+116]="back"..i
end
emu.addEventCallback(function()
    if frame>=13140 then
        local pad={a=false,select=false,down=false,left=false}
        local key=keys[frame-frame%30]
        if key and frame%30<4 then pad[key]=true end
        emu.setInput(pad,0)
    end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    frame=frame+1
    local shot=shots[frame]
    if shot then
        record("screen %s %d %d %d",shot,r(0x6D8),r(0xF21A),r(0xF21B))
        save(shot..".png",emu.takeScreenshot())
        dump(shot,0xF200,128)
    end
end,emu.eventType.endFrame)
