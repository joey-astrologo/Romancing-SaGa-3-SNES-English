-- Use real target requests. Replace only the displayed record before native
-- measurement, or change a guard operand after the frame has been drawn.

local d=assert(os.getenv("RS_OUT")).."/"
local log=assert(io.open(d.."probe.tsv","w"))
local mem=emu.memType.snesWorkRam
local index,frame=0,10400
local reset=false
emu.addMemoryCallback(function()
    local f=assert(io.open(d.."../start.mss","rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
end,emu.callbackType.exec,0xff00,0xff00,emu.cpuType.snes,emu.memType.snesMemory)
emu.addEventCallback(function()emu.setInput({a=frame%30<4},0)end,emu.eventType.inputPolled)
local function r(p)return emu.read(p,mem)end
local function w(p)return r(p)+256*r(p+1)end
local function put(p,n)
    emu.write(p,n%256,mem)
    emu.write(p+1,n//256,mem)
end
local function save(s,p,n)
    local t={}
    for i=1,n do t[i]=string.char(r(p+i-1))end
    local f=assert(io.open(d..index..s..".bin","wb"))
    f:write(table.concat(t))
    f:close()
end
local names={0x1178,0x1080,0x1100,0x0b78,0x0b80,0x1200,0x0ef8,0x12b0,0x1080,0x1100,0x1178,0x1100,0x1178,0x1080,0x693e,0x1080,0x1178,0x1090,0x1108,0x1178}
local addr
local function hook(pc)
    if pc==0xc244c1 then
        index=index+1
        addr=w(0x9aa)
        if names[index] then put(0x9aa,names[index]) end
        if index==15 then emu.write(0x9ac,0xfe,mem) end
        if index==20 then emu.write(0x9ac,0xe5,mem) end
        return
    end
    if pc==0xc244db then
        if index==9 then put(0x980,5) end
        if index==10 then put(0x97e,0x107) end
        if index==11 then put(0x980,6) end
        if index==12 then put(0x980,7) end
        if index==13 then put(0x97e,0x107) end
        if index==14 then put(0x97e,0x107) end
        if index==16 then emu.write(0x91d,r(0x91d)|8,mem) end
        if index==17 then emu.write(0x91d,r(0x91d)|1,mem) end
        if index==20 then put(0x980,7) end
        save("in",0x8400,1024)
    elseif pc==0xc244df then
        save("out",0x8400,1024)
        save("dp",0x900,256)
    end
    local s=emu.getState()
    log:write(string.format("%d %06X %d %04X %04X %04X %04X %04X %04X %04X %02X %d %d\n",
                    index,pc,frame,w(0x9aa),w(0x97e),w(0x980),s["cpu.a"],s["cpu.x"],s["cpu.y"],
                    s["cpu.sp"],s["cpu.ps"],s["ppu.scanline"],s.masterClock))
    log:flush()
    if pc==0xc244df then put(0x9aa,addr) reset=true end
end
emu.addMemoryCallback(function()
    if not reset then return end
    if index>=#names then log:close() emu.stop(0) return end
    local f=assert(io.open(d.."../start.mss","rb"))
    frame,reset=10400,false
    emu.loadSavestate(f:read("*all"))
    f:close()
end,emu.callbackType.exec,0xff07,0xff07,emu.cpuType.snes,emu.memType.snesMemory)
for _,pc in ipairs({0xc244c1,0xc244db,0xeA4b50,0xfeaaf5,0xea4b54,0xc244df}) do
    emu.addMemoryCallback(hook,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function()
    frame=frame+1
    if frame>10550 then log:close() emu.stop(0) end
end,emu.eventType.endFrame)
