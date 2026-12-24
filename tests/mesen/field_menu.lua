-- Restore Katarina in her room for the fixture cases. The natural route
-- starts at power-on and supplies the unmodified checkpoint to those cases.
return function(root,hook,entry,read,word,fail,tick)
    local formation=tonumber(os.getenv("RS_FORMATION"))
    local locked=os.getenv("RS_LOCKED")
    local frame=0
    local saved=false
    if not os.getenv("RS_PARTY_STATE") then
        hook(0x00FF07,function()
            if frame==7800 and not saved then
                saved=true
                local out=assert(io.open(root.."field.mss","wb"))
                out:write(emu.createSavestate())
                out:close()
            end
        end)
    end
    hook(0xC536FE,function()
        assert(read(0x601)==0 and read(0xF322)==31)
        if formation then emu.write(0xF322,formation,emu.memType.snesWorkRam) end
        if locked then emu.write(0x601,1,emu.memType.snesWorkRam) end
        entry("menu",read(0x601).." "..read(0xF322))
    end)
    hook(0xC5D7E7,function()
        entry("formation",word(0x675))
        local out=assert(io.open(root.."formation.bin","wb"))
        for i=0,639 do out:write(string.char(read(0x2B28+i))) end
        out:close()
    end)
    hook(0xC53B43,function()
        entry("layout",string.format("%04X %04X %04X",word(0x2B24),word(0x2B26),word(0x610)))
        local out=assert(io.open(root.."commands.bin","wb"))
        for i=0,word(0x2B26)-1 do out:write(string.char(read(0x2B28+i))) end
        out:close()
    end)
    emu.addEventCallback(function()
        local key
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=300 and frame<304 then key="down"
        elseif frame>=330 and frame<334 then key="a"
        elseif frame>=375 and frame<465 and (frame-375)%30<4 then key="down"
        elseif frame>=540 and frame<7800 and frame%30<4 then key=frame>=600 and frame<690 and "start" or "a"
        elseif frame%30<4 then
            if frame>=7860 and frame<7890 then key="select"
            elseif frame>=7980 and frame<8220 then key="down"
            elseif frame>=8220 and frame<8250 then key="up"
            elseif frame>=8250 and frame<8280 then key="b" end
        end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if (frame>=7960 and frame<=8230 and frame%30==10) or frame==8400 then
            entry("cursor",string.format("%d %d %d %d %d %d",read(0x6D6),read(0x4F80),
                  read(0xF322),read(0xF000),word(0xF31A),word(0x8D)))
            local out=assert(io.open(root..frame..".png","wb"))
            out:write(emu.takeScreenshot())
            out:close()
        end
        if frame==(formation and 7960 or 8400) then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
