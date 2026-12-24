-- linked.lua requests A16 so its battle continuation and timed snapshot
-- hooks stay active. Enter the stock caller before the selector runs.
return function(dest,variant,hook,read,word,entry)
    assert(variant=="follow" and dest==0xA16 and word(0x8D)==dest)
    local function write(addr,value)
        emu.write(addr,value,emu.memType.snesWorkRam)
    end
    local boy = tonumber(assert(os.getenv("RS_BOY")))
    assert(boy==0 or boy==7)
    write(0x8D,0x14)
    local pos = 0xF46A+0x39//2
    write(pos,read(pos)-read(pos)%16+boy)
    entry("caller",string.format("%03X %02X",word(0x8D),read(pos)%16))

    -- Command 10 00 indexes the current map's local jump table. Supply
    -- the table from map 1BF, leaving the entire jump and map load to RS3.
    local jumped = false
    hook(0xC0C1DF,function()
        if jumped then return end
        assert(word(0xD51B)==0xA14 and word(0xD0A7)==0x25F)
        assert(read(0x2A)==0xF8 and word(0x28)==0xC0A4)
        write(0x28,0xE0)
        write(0x29,0x8F)
        jumped = true
    end)
    hook(0xC0C22B,function()
        entry("jump",string.format("%02X%04X %04X",read(0x2D),word(0x2B),word(0xD0A7)))
    end)
    local offset
    emu.addEventCallback(function()
        if offset and offset<=50 then
            local out = assert(io.open(os.getenv("RS_OUT").."/wait"..offset..".png","wb"))
            out:write(emu.takeScreenshot())
            out:close()
            offset = offset+1
        end
    end,emu.eventType.endFrame)
    hook(0xC01BC6,function()
        if not jumped then return end
        local pc = read(0x7A)*65536+word(0x78)
        local code = emu.read(pc,emu.memType.snesMemory,false)
        if pc==0xFC8B44 or (code==0x2B and emu.read(pc+1,emu.memType.snesMemory,false)==0x18) then
            if code==0x2B then offset = 0 end
            entry("map",string.format("%04X %04X %04X",word(0xD0A7),word(0xD9AA),word(0xD9AC)))
        end
    end)
end
