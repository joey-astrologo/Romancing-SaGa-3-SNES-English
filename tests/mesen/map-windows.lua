return function(dest,variant,hook,read,word,entry)
    assert(variant=="follow" and word(0x8D)==dest)
    local function write(addr,value)
        emu.write(addr,value,emu.memType.snesWorkRam)
    end
    local function pointer(addr,value)
        for i=0,2 do write(addr+i,(value>>(8*i))%256) end
    end
    -- Conditions established by 858 just before handing control to 859.
    if dest==0x859 then
        write(0xF46A+0x80//2,0x40+read(0xF46A+0x80//2)%16)
        write(0xF46A+0x34//2,0xC0+read(0xF46A+0x34//2)%16)
        entry("camp",string.format("80 %02X 34 %02X",read(0xF46A+0x80//2)//16,read(0xF46A+0x34//2)//16))
    end
    local jump = assert(tonumber(os.getenv("RS_MAP_JUMP"),16))
    local phase = 0
    local original
    hook(0xC0C1DF,function()
        if phase~=0 then return end
        assert(word(0xD0A7)==0x25F and read(0x2A)==0xF8 and word(0x28)==0xC0A4)
        pointer(0x28,jump)
        phase = 1
    end)
    hook(0xC0C22B,function()
        entry("jump",string.format("%02X%04X %04X",read(0x2D),word(0x2B),word(0xD0A7)))
    end)
    hook(0xC01BC6,function()
        local pc = read(0x7A)*65536+word(0x78)
        -- 722 normally starts inside the house. Run its own 10 00
        -- once with the town entrance record, then restart the event.
        if dest==0x722 and not original then
            original = pc
            assert(emu.read(pc+5,emu.memType.snesMemory,false)==0x10)
            assert(emu.read(pc+6,emu.memType.snesMemory,false)==0x00)
            pointer(0x78,pc+5)
        end
        if phase==1 then
            if original then
                assert(pc==original+7)
                pointer(0x78,original)
            end
            phase = 2
            entry("arrival",string.format("%04X %04X %04X %02X%04X",word(0xD0A7),word(0xD9AA),word(0xD9AC),read(0x7A),word(0x78)))
        end
        if emu.read(pc,emu.memType.snesMemory,false)==0x2C then
            entry("map",string.format("%04X %04X %04X %06X",word(0xD0A7),word(0xD9AA),word(0xD9AC),pc))
        end
    end)
end
