local root=assert(os.getenv("RS_OUT")).."/"
local t=9800
local f=assert(io.open(root.."lower.tsv","w"))
local function r(a) return emu.read(a,emu.memType.snesWorkRam) end
local function w(a) return r(a)+256*r(a+1) end
local function dump(name,a,n)
 local bytes={}
 for i=1,n do bytes[i]=string.char(r(a+i-1)) end
 local file=assert(io.open(root..name..".bin","wb"))
 file:write(table.concat(bytes)) file:close()
end
local function observe(pc)
 local s=emu.getState()
 local name=string.format("%04X-%06X",w(0x9aa),pc)
 f:write(string.format("%d %s %02X %04X %04X %04X %04X %04X %04X %04X %04X %02X %d\n",t,name,r(0x9ac),w(0x97e),w(0x980),w(0x99e),w(0x972),s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],s["cpu.ps"],s.masterClock))
 f:flush()
 dump(name,0x8200,0x3800)
 dump(name.."-dp",0x900,256)
end
for _,pc in ipairs({0xc2c9e2,0xc2c9e6}) do
 emu.addMemoryCallback(observe,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function() t=t+1 end,emu.eventType.endFrame)
dofile(assert(os.getenv("RS_TEST")).."/linden_actions.lua")
