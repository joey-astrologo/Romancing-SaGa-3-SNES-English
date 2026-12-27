-- Give the second roster member Leonid's identity and the eight skills
-- from his actual starting record. Do not set any mastery flags.
return function(root,hook,entry,read,word,fail,tick)
    local t=0
    local keys={[330]='a',[780]='select',[930]='down',[1020]='a',[1110]='down',[1200]='a',
                [1320]='left',[1410]='up',[1500]='up',[1590]='up',[1680]='up',
                [1800]='b',[1890]='b',[1980]='b',[2070]='down',[2160]='a',[2250]='down',
                [2340]='a',[2460]='b',[2550]='b',[2640]='b'}
    hook(0xc5d7a3,function()
        entry('draw',string.format('%04X %04X %04X',word(0x675),word(0x60a),word(0x2b24)))
    end)
    emu.addEventCallback(function()
        local key=keys[t-t%30]
        if t>=120 and t<300 then key='start' end
        if key and t%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        t=tick()
        if t==710 then
            local function set(a,v) emu.write(0xf080+a,v,emu.memType.snesWorkRam) end
            local function stock(a) return emu.read(0xfe0780+a,emu.memType.snesMemory) end
            set(0,8)
            for i=0,2 do set(i+1,stock(i)) end
            for i=0,7 do set(0x37+i,stock(23+i)) end
        end
        if t>=840 then
            entry('state',string.format('%04X %04X %04X %04X %04X',word(0x914),word(0xf30b),
                       word(0xf30d),word(0x3d41),word(0x3d83)))
            if t%90==0 then
                local f=assert(io.open(root..t..'.png','wb'))
                f:write(emu.takeScreenshot()) f:close()
                local data={}
                for i=0xf000,0xffff do data[#data+1]=string.char(read(i)) end
                f=assert(io.open(root..t..'.party','wb'))
                f:write(table.concat(data)) f:close()
            end
        end
        if t==2790 then entry('done',t) emu.stop(0) end
    end,emu.eventType.endFrame)
end
