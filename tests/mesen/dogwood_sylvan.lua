-- Substitute an observed action name only for the duration of its panel.
-- This is an assisted clock check. The Snes9x replays supply the real fight.
local dir=assert(os.getenv("RS_OUT"))
local ram=emu.memType.snesWorkRam
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","battle_shortcuts.lua")
local f=assert(io.open(path,"rb"))
local script=f:read("*all")
f:close()
local function w(a)return emu.read(a,ram)+256*emu.read(a+1,ram)end
local function put(a,v)
    emu.write(a,v%256,ram)
    emu.write(a+1,v//256,ram)
end
local names={{0x358a,0x15b5},{0x34cc,0x15a6},{0x35b2,0x1588}}
local index=0
local saved=nil
local function hook(pc,handler)
    emu.addMemoryCallback(handler,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
hook(0xc2cc41,function()
    assert(not saved)
    saved={w(0x9aa),w(0x99e)}
    index=index+1
    put(0x9aa,names[index][1])
end)
hook(0xc2cc78,function()put(0x99e,names[index][2])end)
hook(0xc2cc7c,function()
    put(0x99e,saved[2])
    put(0x9aa,saved[1])
    saved=nil
end)
local recorder=[[
local moves=file("turn.tsv")
local count=0
for _,address in ipairs({0xc2cc78,0xc2cc7c,0xc2cca4})do
    hook(address,function()
        if address==0xc2cc78 then count=count+1 end
        local s=emu.getState()
        moves:write(string.format("%d %06X %02X%04X %04X %04X %04X %04X %04X %04X %04X %04X %02X %d %d\n",
            t,address,r(0x9ac),w(0x9aa),w(0x97e),w(0x980),w(0x99e),s["cpu.a"],s["cpu.x"],s["cpu.y"],
            s["cpu.sp"],w(0x964),s["cpu.ps"],s.masterClock,s["ppu.scanline"]))
        moves:flush()
        save(string.format("%d-%06X.bin",count,address),dump(0x8000,0x3000))
        save(string.format("%d-%06X.dp",count,address),dump(0x900,256))
    end)
end
]]
script=script:gsub("local monitor=",function()return recorder.."\nlocal monitor="end)
script=script:gsub("90%+%(%{.-%}%)[^\n]+ end","90+count end")
assert(load(script))()
