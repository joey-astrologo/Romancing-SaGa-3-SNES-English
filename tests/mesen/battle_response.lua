-- The same controller-only Defend recording. Add CPU and hardware observations
-- around the three ordinary actions, including the previous title's release.
local path=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","battle_shortcuts.lua")
local f=assert(io.open(path,"rb"))
local script=f:read("*all")
f:close()
local recorder=[[
local moves,ppulog,stream,brightness=file("turn.tsv"),file("ppu.tsv"),file("turn.bin"),file("blank.tsv")
local active,index,last=false,0,-1
for _,address in ipairs({0xc2cc78,0xc2cc7c,0xc2cca4})do
    hook(address,function()
        if address==0xc2cc78 then
            index=index+1
            active=true
            last=t+47
        end
        if not active then return end
        local s=emu.getState()
        moves:write(string.format("%d %06X %02X%04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %d %d\n",
            t,address,r(0x9ac),w(0x9aa),w(0x97e),w(0x980),w(0x99e),s["cpu.a"],s["cpu.x"],s["cpu.y"],
            s["cpu.sp"],w(0x1920),w(0x964),s.masterClock,s["ppu.scanline"]))
        moves:flush()
        save(string.format("%d-%06X.bin",index,address),dump(0x8000,0x3000))
        save(string.format("%d-%06X.dp",index,address),dump(0x900,256))
        if address==0xc2cca4 then active=false end
    end)
end
for _,a in ipairs({0x2100,0x802100})do
    emu.addMemoryCallback(function(a,v)
        if t>=last then return end
        local s=emu.getState()
        brightness:write(string.format("%d %06X %02X %d %d %d\n",t,a,v,s["ppu.scanline"],
                         s["memoryManager.hClock"],s["ppu.forcedBlank"]and 1 or 0))
    end,emu.callbackType.write,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
emu.addEventCallback(function()
    if t<last then
        local s=emu.getState()
        ppulog:write(string.format("%d %d %d %d %d %d %d %d %d\n",t+1,s["ppu.bgMode"],s["ppu.mainScreenLayers"],
            s["ppu.subScreenLayers"],s["ppu.forcedBlank"]and 1 or 0,s["ppu.layers[2].chrAddress"],
            s["ppu.layers[2].tilemapAddress"],s["ppu.layers[2].hscroll"],s["ppu.layers[2].vscroll"]))
        stream:write(dump(0x3000,0x5000,emu.memType.snesVideoRam),dump(0,544,emu.memType.snesSpriteRam),
                     dump(0,512,emu.memType.snesCgRam))
    end
    if t==finish-1 then
        for _,h in ipairs({moves,ppulog,stream,brightness})do h:close()end
    end
end,emu.eventType.endFrame)
]]
local count
script,count=script:gsub("local monitor=",function()return recorder.."\nlocal monitor="end)
assert(count==1)
assert(load(script))()
