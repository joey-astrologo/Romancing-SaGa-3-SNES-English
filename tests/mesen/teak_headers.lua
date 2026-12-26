return function(root,hook,entry,read,word,fail,tick)
local f=assert(io.open(root.."headers.tsv","w"))
local function status(pc)
    local s=emu.getState()
    local d=s["cpu.d"] or 0
    f:write(string.format("%d %06x %04x %04x %04x %04x %04x %04x %04x %04x %04x %04x %04x %04x %d\n",
       emu.getState().frameCount or 0,pc,s["cpu.a"],s["cpu.x"],s["cpu.y"],s["cpu.sp"] or 0,
       word(d+0xbf),word(d+0xc1),word(d+0xc3),word(d+0xc7),word(d+0xc9),word(d+0xd0),word(d+0xd2),word(0xfa94),s.masterClock or 0))
    f:flush()
end
for _,pc in ipairs({0xc44c60,0xc47b42,0xc47d90,0xc499af,0xc4aeb8,0xc4bd93,0xc4c2c9,0xc4c2d8,
     0xc4c3c5,0xc4c3db,0xc4c6c7,0xc4c6dd,0xc43aa8,0xc439fb}) do
    hook(pc,function()status(pc)end)
end
dofile(assert(os.getenv('RS_TRADE_SCRIPT')))(root,hook,entry,read,word,fail,tick)
end
