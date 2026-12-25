-- No signed preview here. Check both shield cache and repeated actor changes.
return function(root,hook,entry,read,word,fail,tick)
    local getenv=os.getenv
    local path=getenv('RS_BUSINESS'):gsub('thyme_menu_extra.lua$','chestnut_equipment.lua')
    os.getenv=function(k)
        if k=='RS_BUSINESS' then return path end
        return getenv(k)
    end
    local frame,offset,first=0,0,0
    local closer=root:find('/closer/',1,true)
    local upload=closer and 1344 or 1216
    emu.addMemoryCallback(function(addr)
        local s=emu.getState()
        if offset==0 then
            first=addr
            entry('start',string.format('%06X',addr))
            assert(first==(closer and 0x65d780 or 0x65d800) or first==0x65d200)
        end
        assert(s['cpu.k']==0x65 and s['cpu.pc']==0xd041 and addr==first+offset)
        offset=(offset+1)%upload
        if offset==0 then entry('complete',upload) end
    end,emu.callbackType.read,0x65d000,0x65dcbf,emu.cpuType.snes,emu.memType.snesMemory)
    local stop=root:find('/last/',1,true)
    local function observe()
        frame=tick()
        if stop and frame==7800 then
            assert(read(0xf000)==7 and read(0xf319)==1)
            for i,id in ipairs({80,87,81,95}) do
                emu.write(0xf046+i,id,emu.memType.snesWorkRam)
            end
        end
        if math.abs(frame-9150)<=12 then
            local file=assert(io.open(root..frame..'.png','wb'))
            file:write(emu.takeScreenshot())
            file:close()
        end
        return frame
    end
    dofile(path)(root,hook,entry,read,word,fail,observe)
    if stop then
        emu.addEventCallback(function()
            if frame>=8370 and frame<8790 then
                emu.setInput({up=false,down=false,a=false,b=false},0)
            end
        end,emu.eventType.inputPolled)
    end
    os.getenv=getenv
end
