-- A standard visit uses the original progress flags. The two fixtures substitute
-- valid objective IDs after the game builds its list. Never change saved flags.
return function(root,hook,entry,read,word,fail,tick)
    local start=root:find('/first/',1,true) and 0 or (root:find('/last/',1,true) and 18 or nil)
    if start then
        hook(0xc57bb7,function()
            emu.write(0x3d84,18,emu.memType.snesWorkRam)
            for i=0,17 do
                emu.write(0x4f04+2*i,start+i,emu.memType.snesWorkRam)
                emu.write(0x4f05+2*i,i%2,emu.memType.snesWorkRam)
            end
        end)
    end

    for _,pc in ipairs({0xc57ac5,0xc57c75,0xc57c78}) do
        hook(pc,function()
            local s=emu.getState()
            entry('draw',string.format('%06X %04X %04X %04X %d',pc,word(0x675),word(0x60e),
                word(0x2b26),s['ppu.scanline']))
        end)
    end
    local keys={[330]='a',[780]='select',[900]='down',[960]='down',[1020]='down',
                [1080]='down',[1140]='a',[2160]='b',[2340]='b'}
    if start then
        for i=1,13 do keys[1260+60*i]='down' end
        keys[2100]='up'
    end
    local t=0
    emu.addEventCallback(function()
        local key=keys[t-t%30]
        if t>=120 and t<300 then key='start' end
        if key and t%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        t=tick()
        if t>=1110 then
            entry('state',string.format('%04X %04X %04X %04X %04X',word(0x914),word(0xd9aa),
                word(0xd9ac),word(0x3d83),word(0x3d85)))
            if t%60==0 then
                local f=assert(io.open(root..t..'.png','wb'))
                f:write(emu.takeScreenshot()) f:close()
                local data={}
                for i=0xf000,0xffff do data[#data+1]=string.char(read(i)) end
                f=assert(io.open(root..t..'.party','wb'))
                f:write(table.concat(data)) f:close()
            end
        end
        if t==2520 then entry('done',t) emu.stop(0) end
    end,emu.eventType.endFrame)
end
