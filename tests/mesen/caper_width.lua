local dir=assert(os.getenv("RS_OUT")).."/"
local name=assert(dir:match("/([a-z]+)/$"))
local ram=emu.memType.snesWorkRam
local function r(a)return emu.read(a,ram)end
local function w(a)return r(a)+256*r(a+1)end
local function hook(pc,f)emu.addMemoryCallback(f,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)end
local file=assert(io.open(dir.."width.tsv","w"))
local t=10400
hook(0xff00,function()
    local f=assert(io.open(dir.."../start.mss","rb"))
    emu.loadSavestate(f:read("*all"))
    f:close()
end)
local probes={short=0x2cd4,blade=0x2874,parry=0x2856,shot=0x2cde,sword=0x286a}
for _,pc in ipairs({0xc2384b,0xc2384f,0xc2380f,0xc23813,0xc23817,0xd9faa2,0x5d0814}) do
    hook(pc,function()
        local s=emu.getState()
        if (pc==0xc2384b or pc==0xc2380f) and probes[name] then
            emu.write(0x92a,1,ram)
            emu.write(0x94b,10,ram)
            local v=probes[name]
            emu.write(0x9aa,v%256,ram)
            emu.write(0x9ab,v//256,ram)
        end
        file:write(string.format("%d %06X %04X %d %04X %04X %04X %04X %04X %d %d\n",t,pc,w(0x9aa),r(0x92a),w(0x980),s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],s.masterClock,s["ppu.scanline"]))
        file:flush()
        if pc==0xc2384f then file:close() emu.stop(0) end
    end)
end
emu.addEventCallback(function()if t%30<4 then emu.setInput({a=true},0)end end,emu.eventType.inputPolled)
emu.addEventCallback(function()t=t+1 if t>=10600 then emu.stop(1)end end,emu.eventType.endFrame)
