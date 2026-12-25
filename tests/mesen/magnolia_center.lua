-- Same assisted rows as the 116-pair comparison. Record the physical return
-- separately, forwarding the logical C2:CC1E observer to the inlined call.
local dir=assert(os.getenv("RS_OUT")).."/"
local id=assert(tonumber(dir:match("/(%x%x)/$"),16))
local code
for j,k in ipairs({0xaa,0xac,0xad,0xb1,0xb3,0xb6,0xb7,0xb8,0xba,0xbb,0xc2,0xc4,0xc8,0xd3}) do
    if id==k then code=0x5bf540+(j-1)*196 end
end
assert(code)
local script=(id==0xaa or id==0xb1) and "ash_actions.lua" or "larch_strips.lua"
local f=assert(io.open((assert(os.getenv("RS_OPENING")):gsub("opening%.lua$",script)),"rb"))
local src=f:read("*all")
f:close()
local hook=[[
local function hook(pc,f)
    if pc==0xc2cc1e then
        emu.addMemoryCallback(f,emu.callbackType.exec,POINT,POINT,emu.cpuType.snes,emu.memType.snesMemory)
    end
]]
local route=[[
local logRoute=assert(io.open(dir.."route.tsv","w"))
for _,address in ipairs({ENTRY,POINT,0xc2cc1e,0xc2cc37}) do
    emu.addMemoryCallback(function()
        local s=emu.getState()
        local sp=s["cpu.sp"]
        logRoute:write(string.format("%d %06X %04X %04X %04X %04X %04X %04X %04X %d %d\n",
            t,address,sp,s["cpu.a"],s["cpu.x"],s["cpu.y"],w(sp+6),w(sp+8),w(sp+10),
            s.masterClock,s["ppu.scanline"]))
        logRoute:flush()
    end,emu.callbackType.exec,address,address,emu.cpuType.snes,emu.memType.snesMemory)
end
]]
local body=route..hook
body=body:gsub("POINT",tostring(code+34)):gsub("ENTRY",tostring(code))
local count
src,count=src:gsub("local function hook%(pc,f%)",function()return body end)
assert(count==1)
assert(load(src))()
