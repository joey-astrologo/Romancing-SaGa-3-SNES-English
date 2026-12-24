-- Read-only observation of Sinon opening routes from a clean keyboard start.
return function(root,hook,entry,read,word,fail,tick)
    local frame=0
    local route=tonumber(os.getenv("RS_ROUTE"))
    local custom=tonumber(os.getenv("RS_CUSTOM"))
    local letters=tonumber(os.getenv("RS_LETTERS")) or 0
    local walk=tonumber(os.getenv("RS_WALK"))
    local count=0
    local shots={}
    local function bytes(addr)
        local data=""
        for i=0,7 do data=data..string.format("%02X",read(addr+i)) end
        return data
    end
    hook(0xC01B4C,function()
        entry("event",string.format("%03X %s",word(0x8D),bytes(0xF300)))
    end)
    hook(0xC0327E,function()
        if word(0xD51B)~=0x84A then return end
        entry("name",string.format("%02X%04X %04X %04X %s",read(0xD51F),word(0xD51D),word(0xD520),word(0x7B),bytes(0xD56D)))
    end)
    hook(0xC01BC6,function()
        if word(0xD51B)~=0x84A then return end
        local pc=read(0x7A)*65536+word(0x78)
        local op=emu.read(pc,emu.memType.snesMemory,false)
        entry("step",string.format("%06X %02X",pc,op))
        if op==0x2c or pc==walk then
            count=count+1
            shots[frame+6]=string.format("%02d %06X",count,pc)
            if pc==walk then shots[frame+29]=string.format("walk %06X",pc) end
        end
    end)
    emu.addEventCallback(function()
        local function press(key) emu.setInput({[key]=true},0) end
        if frame>=120 and frame<300 and frame%30<4 then press("start")
        elseif frame>=300 and frame<304 and route>=4 then press("down")
        elseif frame>=330 and frame<334 then press("a")
        elseif frame>=375 and frame<375+(route%4)*30 and (frame-375)%30<4 then press("down")
        -- Fit the visible English letters in the original input window.
        elseif letters>0 and frame>=600 and frame<600+30*custom then
            if frame<600+10*letters and frame%10<4 then press("b") end
        elseif frame>=540 and frame%30<4 then
            if custom>0 then
                if frame<570 then press("a")
                elseif frame<600 then press("down")
                elseif frame<600+30*custom then press("b")
                elseif frame<840+30*custom then press("a")
                elseif frame<900+30*custom then press("start")
                else press("a") end
            else press(frame>=600 and frame<690 and "start" or "a") end
        end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        frame=tick()
        if shots[frame] then
            local name=shots[frame]:match("^(%S+)")
            local f=assert(io.open(root..name..".png","wb"))
            f:write(emu.takeScreenshot())
            f:close()
            entry("capture",shots[frame])
        end
        if frame==7300 then entry("done",count) emu.stop(0) end
    end,emu.eventType.endFrame)
end
