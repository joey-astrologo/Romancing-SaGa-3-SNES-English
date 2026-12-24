-- Load the Snes9x slot through Continue. At the bedroom prompt ask the
-- stock interpreter to read the original Katarina name command in FB:1A43.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local function bytes(start,n)
        local out=""
        for i=start,start+n-1 do out=out..string.format("%02X",read(i)) end
        return out
    end
    local redirected=false
    hook(0xC01BC6,function()
        local pc=word(0x78)+65536*read(0x7A)
        if pc==0xFA585B and not redirected then
            entry("fixture",string.format("%06X %02X %s",pc,read(0xf000),bytes(0xF300,8)))
            emu.write(0x78,0x43,emu.memType.snesWorkRam)
            emu.write(0x79,0x1A,emu.memType.snesWorkRam)
            emu.write(0x7A,0xFB,emu.memType.snesWorkRam)
            redirected=true
        elseif redirected and pc==0xFB1A45 then
            entry("return",string.format("%06X",pc))
            emu.write(0x78,0x7F,emu.memType.snesWorkRam)
            emu.write(0x79,0x58,emu.memType.snesWorkRam)
            emu.write(0x7A,0xFA,emu.memType.snesWorkRam)
        elseif redirected then
            entry("step",string.format("%06X",pc))
        end
    end)
    hook(0xFF2066,function()
        if read(0x7A)==0x7E then entry("block",bytes(0xd33f,64)) end
    end)
    emu.addEventCallback(function()
        local key
        if frame>=120 and frame<300 and frame%30<4 then key="start"
        elseif frame>=330 and frame<334 or frame>=810 and frame<1500 and frame%30<4 then key="a"
        elseif frame>=720 and frame<760 then key="down"
        elseif frame>=1500 and frame<1540 then key="up" end
        if key then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if frame==680 or frame==1450 or frame==1670 or frame==1755 or frame==1800 then
            entry("name",bytes(0xF300,8))
            local out=assert(io.open(root..frame..".png","wb"))
            out:write(emu.takeScreenshot())
            out:close()
        end
        if frame==1800 then entry("done",frame) emu.stop(0) end
    end,emu.eventType.endFrame)
end
