-- Katarina's normal route checks B back to the full menu, then A into gear.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local case=tonumber(os.getenv("RS_PANEL_TITLE"))
    local saved=false
    local count=0
    local function write(file,data)
        local output=assert(io.open(root..file,"wb"))
        output:write(data)
        output:close()
    end
    local function bytes(start,n)
        local data={}
        for i=0,n-1 do data[#data+1]=string.char(read(start+i)) end
        return table.concat(data)
    end
    if not case then
        hook(0x00FF07,function()
            if frame==7800 and not saved then
                saved=true
                write("room.mss",emu.createSavestate())
            end
        end)
    end
    hook(0xC01B4C,function() entry("scene",string.format("%03X",word(0x8D))) end)
    hook(0xC5D24B,function()
        count=count+1
        entry("title",string.format("%04X",word(0x675)))
    end)
    hook(0xC5D2B5,function() entry("sex",string.format("%04X",word(0x675))) end)
    hook(0xC5D2B8,function() write("header"..count..".bin",bytes(0x2B28,640)) end)
    hook(0xC5D62B,function()
        entry("buffer",string.format("%04X %04X %04X",word(0x2B24),word(0x2B26),word(0x610)))
        write("body"..count..".bin",bytes(0x2B28,word(0x2B26)))
    end)
    hook(0xC5D669,function() entry("complete",count) end)
    hook(0xC52E6C,function()
        entry("overlay",string.format("%d %04X %04X %04X",count,word(0x2B24),word(0x2B26),word(0x610)))
        write("english"..count..".bin",bytes(0x2B28,3072))
    end)
    local keys={[7860]="select",[7980]="a",[8070]="b",[8160]="a",[8250]="a"}
    emu.addEventCallback(function()
        local key=keys[frame-frame%30]
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=300 and frame<304 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=375 and frame<465 and (frame-375)%30<4 then key="down"
        elseif frame>=540 and frame<7800 and frame%30<4 then key=frame>=600 and frame<690 and "start" or "a"
        elseif frame%30>=4 then key=nil end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    local shots={[745]="profile",[7960]="menu",[8050]="panel",[8140]="back",[8230]="again",[8340]="equipment"}
    emu.addEventCallback(function()
        frame=tick()
        local shot=shots[frame]
        if shot then
            entry("screen",shot)
            write(shot..".png",emu.takeScreenshot())
            write(shot..".bin",bytes(0xF000,128)..bytes(0xF300,128))
        end
        if frame==(case and 8055 or 8350) then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
