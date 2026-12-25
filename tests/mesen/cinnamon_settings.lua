-- Ordinary field-menu navigation. One route keeps both new values, the other restores both.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local keep=root:find('/keep/',1,true)
    local keys={[330]='a',[780]='select',[900]='down',[960]='down',[1020]='down',
                [1080]='down',[1140]='down',[1200]='down',[1260]='a',[1410]='right',
                [1590]='down',[1680]='right',[1860]='down',[1950]='left',[2130]='down',
                [2220]='left',[2400]='b',[2610]='a',[2820]='b',[3030]='b'}
    if keep then
        keys[1950]=nil keys[2220]=nil
    else
        keys[1500]='left' keys[1770]='left'
        keys[1950]='right' keys[2220]='right' keys[2310]='left' keys[2040]='left'
    end
    if root:find('/later/',1,true) then
        keys[2490]='down' keys[2580]='down' keys[2610]=nil keys[2670]='a'
        keys[2760]='a' keys[2820]=nil keys[2910]='b' keys[3030]='b' keys[3180]='b'
    end
    for _,pc in ipairs({0xc57d3d,0xc57d42,0xc57d5f,0xc57d64,0xc57e65,0xc57ed7,0xc57edA}) do
        hook(pc,function()
            local s=emu.getState()
            local dp=s['cpu.d']
            entry('text',string.format('%06X %04X %04X %04X %04X %04X %04X %04X %04X %04X %d %d',pc,
                s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.sp'],word(dp+6),word(dp+0xa),
                word(dp+0xe),word(dp+0x10),word(0xf544),s['ppu.scanline'],s['memoryManager.hClock']))
        end)
    end
    local function video(frame)
        local data={}
        for i=0,543 do data[#data+1]=string.char(emu.read(i,emu.memType.snesSpriteRam)) end
        for i=0,511 do data[#data+1]=string.char(emu.read(i,emu.memType.snesCgRam)) end
        local out=assert(io.open(root..frame..'.video','wb'))
        out:write(table.concat(data)) out:close()
    end
    local function step()
        frame=tick()
        if frame>=720 and frame%60==0 then video(frame) end
        if frame>=680 then
            entry('settings',string.format('%02X %02X %02X %02X %02X',read(0xf544),read(0xf545),
                read(0x3d83),read(0x2000),read(0x2001)))
        end
        return frame
    end
    local path=os.getenv('RS_BUSINESS'):gsub('cinnamon_settings.lua','hemlock_aliases.lua')
    dofile(path)(root,hook,entry,read,word,fail,step,keys)
end
