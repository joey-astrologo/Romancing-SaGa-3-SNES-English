return function(root,hook,entry,read,word,fail,tick)
local n=0
local output=assert(io.open(root.."draws.tsv","w"))
local id
local function line(mode)
    local s=emu.getState()
    local d=s['cpu.d'] or 0
    output:write(string.format("%d %d %s %d %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %04X %d\n",
        n,id,mode,s['ppu.scanline']or 0,s['cpu.a'],s['cpu.x'],s['cpu.y'],d,
        word(d+0xbf),word(d+0xc1),word(d+0xc3),word(d+0xc7),word(d+0xc9),word(d+0xd0),
        word(d+0xd2),word(d+0x0f),word(d+0x12),s.masterClock or 0))
    output:flush()
end
hook(0xc43aa8,function()id=emu.getState()['cpu.a']end)
hook(0xc43ac1,function()if id then n=n+1 line('in')end end)
hook(0xc43ac4,function()if id then line('out') id=nil end end)
hook(0xc43a53,function()if id then line('rts') id=nil end end)
hook(0xc43927,function()if id and id>=13 and id<=15 and n<40 then line('glyph')end end)
dofile(assert(os.getenv('RS_TRADE_SCRIPT')))(root,hook,entry,read,word,fail,tick)
end
