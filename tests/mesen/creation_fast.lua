-- Sample every frame around rapid B input, including each redraw and retry.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local route=tonumber(os.getenv("RS_CREATION"))
    local function save(path,data)
        local file=assert(io.open(root..path,"wb"))
        file:write(data)
        file:close()
    end
    hook(0xC58ED3,function() entry("delete",read(0x3d89)) end)
    emu.addEventCallback(function()
        local key
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=300 and frame<304 and route>=4 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=375 and frame<375+(route%4)*30 and (frame-375)%30<4 then key="down"
        elseif frame>=540 and frame<544 then key="a"
        elseif frame>=570 and frame<573 then key="down"
        elseif frame>=600 and frame<636 and frame%4<2 then key="b"
        elseif frame>=648 and frame<656 and frame%4<2 then key="a" end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame>=560 and frame<=670 then
            local raw=""
            for i=0,7 do raw=raw..string.format("%02X",read(0xf300+i)) end
            entry("frame",string.format("%02X %02X %s",read(0x3d84),read(0x3d89),raw))
            save(frame..".png",emu.takeScreenshot())
            local data={}
            for i=0x7ce0,0x7fdf do
                data[#data+1]=string.char(emu.read(i,emu.memType.snesVideoRam))
            end
            for _,base in ipairs({0x98CE,0x990E}) do
                for i=base,base+15 do data[#data+1]=string.char(emu.read(i,emu.memType.snesVideoRam)) end
            end
            save(frame..".bin",table.concat(data))
        end
        if frame==670 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
