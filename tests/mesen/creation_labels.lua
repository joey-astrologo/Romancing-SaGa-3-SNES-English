-- Fresh boots. Select the default hero and accept, or explicitly pick No.
return function(root,hook,entry,read,word,fail,tick)
    local route=tonumber(os.getenv("RS_CREATION"))
    local reject=route==8
    if reject then route=7 end
    local frame=0
    local function write(file,data)
        local out=assert(io.open(root..file,"wb"))
        out:write(data)
        out:close()
    end
    local function bytes(start,n)
        local data={}
        for i=0,n-1 do data[#data+1]=string.char(read(start+i)) end
        return table.concat(data)
    end
    hook(0xC01B4C,function() entry("scene",string.format("%03X",word(0x8D))) end)
    hook(0xC5973D,function()
        entry("list",string.format("%02X%04X %02X %04X %04X",read(0x677),word(0x675),
                                  read(0x606),word(0x2B24),word(0x2B26)))
    end)
    hook(0xC59740,function() write("buffer.bin",bytes(0x2B28,0x440)) end)
    for _,pc in ipairs({0xC5973D,0xC59743,0xC01B4C}) do
        hook(pc,function() entry("clock",string.format("%06X %d",pc,emu.getState().masterClock)) end)
    end
    emu.addMemoryCallback(function(_,value)
        if frame>700 then entry("seed",string.format("%02X",value)) end
    end,emu.callbackType.read,0x00213C,0x00213C,emu.cpuType.snes,emu.memType.snesMemory)
    emu.addEventCallback(function()
        local key
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=300 and frame<304 and route>=4 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=375 and frame<375+(route%4)*30 and (frame-375)%30<4 then key="down"
        elseif frame>=540 and frame%30<4 and frame<780 then
            if reject and frame>=750 then key="right"
            else key=frame>=600 and frame<690 and "start" or "a" end
        elseif reject and frame>=780 and frame<784 then key="a" end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    local shots={[745]="profile"}
    if reject then shots[765]="no" shots[840]="roster" end
    emu.addEventCallback(function()
        frame=tick()
        local key=shots[frame]
        if key then
            entry("screen",key)
            write(key..".png",emu.takeScreenshot())
            write(key..".bin",bytes(0xF000,128)..bytes(0xF300,128))
        end
        if frame==850 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
