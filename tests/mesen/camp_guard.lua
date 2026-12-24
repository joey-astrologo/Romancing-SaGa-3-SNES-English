-- Reuse the original 852 -> 853 nested call in the room fixture. The optional
-- player input exists only for the instruction that reads Monika's name.
return function(root,dest,variant,hook,read,word,frame,entry)
    assert(dest==0x852)
    local start = tonumber(os.getenv("RS_GUARD_PC"),16)
    local resume = start+2
    local custom = os.getenv("RS_GUARD_NAME")
    local saved,active,shot = {},false,nil
    local function bytes(at)
        local text = ""
        for i=0,7 do text = text..string.format("%02X",read(at+i)) end
        return text
    end
    local function set(p,x)
        if not saved[p] then saved[p] = read(p) end
        emu.write(p,x,emu.memType.snesWorkRam)
    end
    local function log(tag)
        entry(tag,string.format("%06X %04X %02X %06X %04X %s",
              read(0x7A)*65536+word(0x78),word(0x7B),read(0x77),
              read(0xD524)*65536+word(0xD522),word(0xD525),bytes(0xD56D)))
    end
    hook(0xC01BC6,function()
        local pc = read(0x7A)*65536+word(0x78)
        if pc==start then
            assert(not active and word(0xD51B)==0x853)
            active = true
            if custom and custom~="" then
                assert(#custom==16)
                set(0xF000,6)
                for i=0,7 do set(0xF300+i,tonumber(custom:sub(2*i+1,2*i+2),16)) end
            end
            entry("lookup",string.format("%02X %s",read(0xF000),bytes(0xF300)))
        elseif active and pc==0x7ED56D then
            log("buffer")
            for addr,v in pairs(saved) do emu.write(addr,v,emu.memType.snesWorkRam) end
            entry("restored",string.format("%02X %s",read(0xF000),bytes(0xF300)))
        elseif active and pc==resume then
            log("resumed")
            active = false
        elseif pc==tonumber(os.getenv("RS_GUARD_WAIT"),16) then
            shot = frame()+12
        end
    end)
    hook(0xFA5CAC,function() if active then log("bold") end end)
    hook(0xFF2006,function() if active then log("native") end end)
    emu.addEventCallback(function()
        if not shot or frame()~=shot then return end
        local w = 0
        local top = word(0xD5BA+w)-64*read(0xD5C3+w)-2*read(0xD5C2+w)
        local data = assert(io.open(root.."guard.bin","wb"))
        data:write(string.pack("<I2",frame()))
        local vram = emu.memType.snesVideoRam
        for y=0,5 do
            for x=0,17 do
                local pos = 2*(top+32*y+x)
                local tile = emu.read(pos,vram)+256*emu.read(pos+1,vram)
                data:write(string.pack("<I2",tile))
                for i=0,15 do data:write(string.char(emu.read(0x6000+(tile%1024)*16+i,vram))) end
            end
        end
        data:close()
        shot = nil
    end,emu.eventType.endFrame)
end
