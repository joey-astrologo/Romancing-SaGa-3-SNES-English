-- Use the six-member menu and move the protagonist out of the active party.
return function(root,hook,entry,read,word,fail,tick)
    local keys={[330]='a',[780]='select',[900]='down',[960]='down',[1020]='down',[1080]='down',
                [1140]='down',[1200]='a',[1320]='down',[1410]='a',[1560]='b'}
    local t=0
    local function save(name,data)
        local f=assert(io.open(root..name,'wb'))
        f:write(data) f:close()
    end
    hook(0xc2ef77,function()
        emu.write(0xf329,0,emu.memType.snesWorkRam)
        entry('mode',string.format('%d %d',read(0xf329),read(0xf4a2)))
    end)
    hook(0xc2efa6,function()entry('title',string.format('%04X %04X',word(0x9aa),word(0x97e)))end)
    emu.addEventCallback(function()
        local key=keys[t-t%30]
        if t>=120 and t<300 then key='start' end
        if key and t%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        t=tick()
        if t==710 then
            assert(read(0xf319)==6)
            local ram=emu.memType.snesWorkRam
            for i=0,5 do emu.write(0xf323+i,(i+1)%6,ram) end
        end
        if t==1300 or t==1380 or t==1530 or t==1650 then
            save(t..'.png',emu.takeScreenshot())
            local data={}
            for i=0xf000,0xf3ff do data[#data+1]=string.char(read(i))end
            save(t..'.bin',table.concat(data))
        end
        if t==1680 then entry('done',t) emu.stop(0) end
    end,emu.eventType.endFrame)
end
