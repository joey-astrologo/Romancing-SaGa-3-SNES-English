-- Select the same 853 -> 854 jump observed on Julian's controller route.
-- Restore the comparison input before the new event issues its first command.
return function(root,dest,variant,hook,read,word,frame,entry)
    local early = tonumber(os.getenv("RS_SPRUCE_PRESS") or "")
    if early then
        emu.addEventCallback(function()
            if frame()==early then
                emu.setInput({a=true},0)
                entry("early","A")
            end
        end,emu.eventType.inputPolled)
    end
    local jump = tonumber(os.getenv("RS_SPRUCE_JUMP") or "EF7571",16)
    local saved
    hook(0xC01BC6,function()
        local pc = read(0x7A)*65536+word(0x78)
        if pc==jump then
            assert(word(0xD51B)==0x853 and not saved)
            saved = read(0xF482)
            emu.write(0xF482,saved%16+0xC0,emu.memType.snesWorkRam)
            entry("jump",string.format("%02X %02X",saved,read(0xF482)))
        end
    end)
    hook(0xC01B4C,function()
        if saved then
            assert(word(0x8D)==0x854 and saved==0)
            entry("selected",string.format("%03X",word(0x8D)))
            emu.write(0xF482,saved,emu.memType.snesWorkRam)
            saved = nil
        end
    end)
    assert(dest==0x852)
    local start = tonumber(os.getenv("RS_GUARD_PC"),16)
    local resume = start+2
    local custom = os.getenv("RS_GUARD_NAME")
    local savedName,active = {},false
    local function bytes(at)
        local text = ""
        for i=0,7 do text = text..string.format("%02X",read(at+i)) end
        return text
    end
    local function set(p,x)
        if not savedName[p] then savedName[p] = read(p) end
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
            assert(not active and word(0xD51B)==0x854)
            active = true
            if custom and custom~="" then
                assert(#custom==16)
                set(0xF000,6)
                for i=0,7 do set(0xF300+i,tonumber(custom:sub(2*i+1,2*i+2),16)) end
            end
            entry("lookup",string.format("%02X %s",read(0xF000),bytes(0xF300)))
        elseif active and pc==0x7ED56D then
            log("buffer")
            for addr,v in pairs(savedName) do emu.write(addr,v,emu.memType.snesWorkRam) end
            entry("restored",string.format("%02X %s",read(0xF000),bytes(0xF300)))
        elseif active and pc==resume then
            log("resumed")
            active = false
        end
    end)
    hook(0xFA5CAC,function() if active then log("bold") end end)
    hook(0xFF2006,function() if active then log("native") end end)
end
