-- Cancel from the heading of the keyboard. Press B again on the roster.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local function save(path,data)
        local f=assert(io.open(root..path,"wb"))
        f:write(data)
        f:close()
    end
    local function bytes(start,n)
        local t={}
        for i=0,n-1 do t[#t+1]=string.char(read(start+i)) end
        return table.concat(t)
    end
    local route=tonumber(os.getenv("RS_CREATION"))
    for _,pc in ipairs({0xC58F24,0xC587D8,0xC587FE,0xC58803,0xC58831,0xC589A3}) do
        hook(pc,function()
            entry("call",string.format("%06X %02X %04X %04X",pc,read(0x3D83),word(0x2B24),word(0x2B26)))
            if pc==0xC58803 then save("redraw.bin",bytes(0x2b28,448)) end
        end)
    end
    local function press()
        if frame>=120 and frame<300 and frame%30<4 then return "start" end
        if route>=4 and frame>=300 and frame<304 then return "down" end
        if frame>=375 and frame<375+30*(route%4) and (frame-375)%30<4 then return "down" end
        if frame>=330 and frame<334 or frame>=540 and frame<544 then return "a" end
        if frame>=600 and frame<604 or frame>=750 and frame<754 then return "b" end
    end
    emu.addEventCallback(function()
        local key=press()
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    local shots={[325]="choice",[510]="before",[586]="keyboard",[690]="back",[806]="again"}
    emu.addEventCallback(function()
        frame=tick()
        if frame==510 or frame==690 then
            local v={}
            for i=0x5a60,0x5e9f do
                v[#v+1]=string.char(emu.read(i,emu.memType.snesVideoRam))
            end
            save(shots[frame]..".vram",table.concat(v))
        end
        local key=shots[frame]
        if key then
            entry("screen",key)
            save(key..".png",emu.takeScreenshot())
            save(key..".bin",bytes(0x3d83,26)..bytes(0xF000,2)..bytes(0xF300,8))
        end
        if frame==825 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
