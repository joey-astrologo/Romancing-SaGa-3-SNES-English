-- Show each field Formation description using Y. Only the reduced rosters
-- and the unlocked six-member list need assisted party state.
return function(root,hook,entry,read,word,fail,tick)
    local size=tonumber(root:match('/n(%d)/'))
    local count=({1,2,3,4,0,11})[size]
    local last=1410+count*180
    local keys={[330]='a',[780]='select',[900]='down',[960]='down',[1020]='down',
                [1080]='down',[1140]='down',[1200]='a',[1320]='down',
                [last]='b',[last+120]='b'}
    for i=1,count-1 do keys[1410+180*i-60]='down' end
    local t=0
    local function save(name,data)
        local f=assert(io.open(root..name,'wb'))
        f:write(data) f:close()
    end
    local function block(addr,n)
        local data={}
        for i=addr,addr+n-1 do data[#data+1]=string.char(read(i)) end
        return table.concat(data)
    end
    hook(0xc2ef73,function()
        local s=emu.getState()
        entry('finish',string.format('%d %d',read(0x938),s['ppu.scanline']*1364+s['memoryManager.hClock']))
    end)
    hook(0xc2ef60,function()
        entry('help',string.format('%02X %02X',read(0x938),read(0x965)))
    end)
    hook(0xc2ef64,function()
        local n=read(0x938)
        save(n..'.stage',block(0x8800,3072))
        entry('draw',n)
    end)
    emu.addEventCallback(function()
        local key=keys[t-t%30]
        if t>=120 and t<300 then key='start' end
        if t>=1410 and t<last and (t-1410)%180<75 then emu.setInput({y=true},0)
        elseif key and t%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    local function set(i,v) emu.write(i,v,emu.memType.snesWorkRam) end
    emu.addEventCallback(function()
        t=tick()
        if t==710 and size>=3 then
            assert(read(0xf319)==6)
            if size<6 then
                set(0xf319,size)
                set(0xf322,({[3]=24,[4]=16})[size])
                for i=0,5 do set(0xf323+i,i<size and i or 255) end
            else
                set(0xf320,255) set(0xf321,224)
            end
        end
        if t>=1380 and t%30==0 then
            entry('state',string.format('%04X %04X %04X %02X %02X %02X',word(0x914),
                word(0xd9aa),word(0xd9ac),read(0xf319),read(0xf322),read(0x92a)))
            if t%180==0 or t%180==120 or t>=last then
                save(t..'.png',emu.takeScreenshot())
                save(t..'.party',block(0xf000,4096))
            end
        end
        if t==last+270 then entry('done',t) emu.stop(0) end
    end,emu.eventType.endFrame)
end
