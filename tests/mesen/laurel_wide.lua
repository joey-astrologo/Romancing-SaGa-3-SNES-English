-- Observe the prior command/speech draw gates and the expanded counterparts.
local dir=assert(os.getenv("RS_OUT")).."/"
local slot=assert(tonumber(dir:match("/(%x%x)/$"),16))
local source=0x27c0+10*slot
local f=assert(io.open(dir.."gate.tsv","w"))
local function word(a)
    return emu.read(a,emu.memType.snesWorkRam)+256*emu.read(a+1,emu.memType.snesWorkRam)
end
for _,pc in ipairs({0x5d4000,0xd9faa2,0xd9fab7,0xffe100,0xfeb585,0xea0fd0,0xea0fda,0x5b5348,
                     0x5b5380,0x5b53e0,0x5b5900,0x5ba040,0x5bd500})do
    emu.addMemoryCallback(function()
        if word(0x9aa)==source then
            local s=emu.getState()
            f:write(string.format("%06X %04X %04X %04X %04X %04X %04X %04X %04X %d\n",
                pc,word(0x97e),word(0x980),word(0x99e),word(0x1672),s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"],s.masterClock))
            f:flush()
        end
    end,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local observer=assert(io.open((assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","larch_strips.lua")),"rb"))
local script=observer:read("*all")
observer:close()
script=script:gsub("0xc2cc1e,0xc2cc32","0xc2cc1e,0x5bdf00,0xc2cc32")
script=script:gsub("pc==0xc2cc1e then spoken=t%+18 end", "pc==0xc2cc1e or pc==0x5bdf00 then spoken=boosted and id==0xb0 and 11199 or t+18 end")
-- Dragon's Descent reaches the name blit one frame later than its narrower
-- parent. Sample the same 18 absolute frames after the parent's blit on both.
script=script:gsub("or spoken>0 and t<=spoken then panel%(%)end",
    "or spoken>0 and t<=spoken or boosted and id==0xb0 and t==11182 then panel()end")
assert(load(script))()
