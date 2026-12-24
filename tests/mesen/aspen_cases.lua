-- Temporary RAM setups only. Leave all reward drawing and inventory logic to the game.
local root=assert(os.getenv('RS_OUT'))..'/'
local mode=assert(os.getenv('RS_CASE'))
local formation=tonumber(mode)
local t=formation and 9800 or 11000
local log=assert(io.open(root..'cases.tsv','w'))
local function r(a) return emu.read(a,emu.memType.snesWorkRam) end
local function w(a) return r(a)+r(a+1)*256 end
local function set(a,b) emu.write(a,b,emu.memType.snesWorkRam) end
local function hook(a,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,a,a,emu.cpuType.snes,emu.memType.snesMemory)
end
local function dump(name,start,n,kind)
    local s={}
    for i=0,n-1 do s[#s+1]=string.char(emu.read(start+i,kind or emu.memType.snesWorkRam)) end
    local f=assert(io.open(root..name..'.bin','wb'))
    f:write(table.concat(s)) f:close()
end
local function row(pc)
    log:write(string.format('%d %06X %02X%04X %04X %04X %02X %02X %04X %04X %04X %04X %04X\n',
        t,pc,r(0x9ac),w(0x9aa),w(0x97e),w(0x980),r(0x946),r(0x91c),w(0x9b8),w(0xf016),w(0x2296),r(0x1498),w(0x1920)))
    log:flush()
end
hook(0x00ff00,function()
    local f=assert(io.open(os.getenv('RS_STATE'),'rb'))
    emu.loadSavestate(f:read('*all')) f:close()
    row(0)
    if formation then
        log:write('formation ',r(0xf322),' ',formation,'\n')
        set(0xf322,formation)
    elseif mode=='full' or mode=='last' or mode=='packed' then
        for i=0,(mode=='last' and 30 or 31) do set(0xf32a+i*2,64+i) set(0xf32b+i*2,1) end
        if mode=='packed' then set(0xf32a,0xdc) end
    elseif mode=='stack' or mode=='near' then
        set(0xf32a,0xdc) set(0xf32b,mode=='stack' and 99 or 98)
    elseif mode=='hp' then
        set(0xf014,0xe0)
        set(0xf016,0xe0)
        set(0x2296,0xe0)
    end
    dump('before',0xf000,0x46a)
end)
-- Switch the selected candidate before the inventory call, never edit the
-- output slot, quantity, text selector or displayed reward.
if mode=='fish' then
    hook(0xc2e0be,function()
        assert(r(0x946)==0xdc)
        set(0x946,0xdb)
        row(0xc2e0be)
    end)
end
if mode=='hp' then
    hook(0xc2cda2,function()dump('bubble',0x9cd0,1024)end)
end
for _,pc in ipairs({0xc2dc53,0xc2dc69,0xc2dc7c,0xc2dc98,0xc2dcab,0xc2cd7a,
    0xc2cd8c,0xc2cd9e,0xc2cda2,0xc2cdde,0xc2cde2,0xc2cee6,0xc2ceea,0xc2e09c,
    0xc2e0bc,0xc2e0c1,0xc2e0c4,0xc2cc78,0xc2cca4,0xc237cb,0xc2380b}) do
    hook(pc,function()row(pc)end)
end
emu.addEventCallback(function()
    if (t-(formation and 0 or 8098))%30<4 then emu.setInput({a=true},0) end
end,emu.eventType.inputPolled)
emu.addEventCallback(function()
    t=t+1
    if t==10560 or t==10680 or t==10980 or t==11340 or
       (mode=="hp" and t>=11190 and t<=11194) or (not formation and t==11212) then
        if formation or mode=="hp" and t<11212 then
            dump(t..'-vram',0,65536,emu.memType.snesVideoRam)
            dump(t..'-oam',0,544,emu.memType.snesSpriteRam)
        end
        local f=assert(io.open(root..t..'.png','wb'))
        f:write(emu.takeScreenshot()) f:close()
    end
    if t==(formation and 11420 or 11250) then
        dump('after',0xf000,0x46a)
        row(1) log:close() emu.stop(0)
    end
end,emu.eventType.endFrame)
