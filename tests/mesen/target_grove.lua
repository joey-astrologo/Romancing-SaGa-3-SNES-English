-- Observe the target popup on the original opening route, including the
-- two brief Lobo selections before Ellen switches to Faye.
dofile(assert(os.getenv("RS_TOMAHAWK")))
local root=assert(os.getenv("RS_OUT")).."/"
local frame,index=0,0
local log=assert(io.open(root.."targets.tsv","w"))
local function r(a)return emu.read(a,emu.memType.snesWorkRam)end
local function w(a)return r(a)+256*r(a+1)end
local function mark(pc)
    if pc==0xC244C5 then index=index+1 end
    local width=pc==0xC244C5 and emu.getState()["cpu.a"]%256 or w(0x980)
    log:write(string.format("%d %06X %02X%04X %d %04X %04X\n",frame,pc,r(0x9AC),w(0x9AA),width,w(0x97A),w(0x97E)))
    log:flush()
    if pc==0xC244C5 then return end
    local bytes={}
    for i=0x8400,0x87ff do bytes[#bytes+1]=string.char(r(i)) end
    local out=assert(io.open(root..index..(pc==0xC244DB and "-input.bin" or "-output.bin"),"wb"))
    out:write(table.concat(bytes))
    out:close()
end
for _,pc in ipairs({0xC244C5,0xC244DB,0xC244DF}) do
    emu.addMemoryCallback(mark,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function() frame=frame+1 end,emu.eventType.endFrame)
