-- Read-only observation of the opening cartridge. No tile or script injection.
return function(root, hook, read, word, frame, storm, named, upper)
    local finale = os.getenv("RS_FINALE") == "1"
    local log = assert(io.open(root.."blocks.tsv","w"))
    local block
    local targets = {[0xE12A]={"page",0x2A2C,3}}
    if storm then
        targets[0xE198] = {"storm",0x2A22,7}
        targets[0xE1FA] = {"ellen",0x2A22,7}
        targets[upper and 0xE25B or 0xE21E] = {"together",0x2A22,7}
        if upper then targets[0xE2D6] = {"thomas",0x288C,7} end
    end
    if finale then
        assert(upper and named and storm)
        targets[0xE392] = {"laughter",0x2A28,4}
        targets[0xE3EA] = {"rain",0x2A28,4}
    end
    if named then
        targets[upper and 0xE32C or 0xE2AD] = {"lead",0x2A22,5}
        targets[upper and 0xE354 or 0xE2D5] = {"name",0x2A22,7}
        local names = assert(io.open(root.."name.tsv","w"))
        local function source(kind)
            if word(0xD51B) ~= 0x846 then return end
            names:write(string.format("%d %s %02X\n",frame(),kind,read(0xF000)))
            names:flush()
        end
        hook(0xC03196, function() source("table") end)
        hook(0xC031CB, function() source("player") end)
        hook(0xC0327E, function()
            if word(0xD51B) ~= 0x846 then return end
            names:write(string.format("%d %02X %02X%04X %04X %02X%04X %04X ",frame(),
                read(0x77),read(0xD524),word(0xD522),word(0xD525),read(0x7A),word(0x78),word(0x7B)))
            for i=0xD56D,math.min(0xD574,word(0x7B)-1) do names:write(string.format("%02X",read(i))) end
            names:write("\n")
            names:flush()
        end)
        emu.addMemoryCallback(function(addr)
            if word(0xD51B) == 0x84A and os.getenv("RS_KITCHEN") then return end
            names:write(string.format("%d %04X %06X\n",frame(),word(0x78),addr))
            names:flush()
        end, emu.callbackType.read,0xFA5A00,0xFA5A7F,emu.cpuType.snes,emu.memType.snesMemory)
    end
    local pending, seen, at = nil, {}, nil
    hook(0xFF1F7C, function()
        if word(0xD51B) ~= 0x846 or read(0x7A) ~= 0xFC then return end
        local pc = word(0x78)
        if not ((pc > 0xE0F7 and pc <= 0xE12A)
            or (storm and pc > 0xE16E and pc <= 0xE1FA)
            or (finale and ((pc > 0xE36F and pc <= 0xE392) or (pc > 0xE3A5 and pc <= 0xE3EA)))
            or (named and not upper and pc > 0xE268 and pc <= 0xE2D5)
            or (upper and ((pc > 0xE206 and pc <= 0xE25B) or
                          (pc > 0xE276 and pc <= 0xE2D6) or (pc > 0xE2E7 and pc <= 0xE354)))) then return end
        assert(not block)
        local w = word(0xD5A5)
        block = {string.format("%04X %02X %04X %04X %04X %04X",pc,word(0x8D),
                 w,word(0xD5C0+w),word(0xD5C2+w),word(0xD5BA+w))}
    end)
    emu.addMemoryCallback(function(addr)
        if os.getenv("RS_ARRIVAL") and word(0xD51B) == 0x84A then return end
        if os.getenv("RS_RIDE") and word(0xD51B) == 0x849 then return end
        assert(block, "Opening widths read outside a Latin block")
        block[#block+1] = string.format("%06X",addr)
    end, emu.callbackType.read,finale and 0xFA5A80 or 0xFA59E0,
       os.getenv("RS_STORAGE") == "slots" and 0xFA5B00 or
       os.getenv("RS_COMBINED") == "1" and 0xFA5AA4 or finale and 0xFA5AA1 or 0xFA59FF,
       emu.cpuType.snes,emu.memType.snesMemory)
    hook(0xFF1FD6, function()
        if not block then return end
        log:write(table.concat(block," "),"\n")
        log:flush()
        block = nil
    end)
    hook(0xC01BC6, function()
        if word(0xD51B) ~= 0x846 or read(0x7A) ~= 0xFC then return end
        local pc = word(0x78)
        if targets[pc] then
            assert(not seen[pc] and not pending, "Repeated or overlapping page capture")
            seen[pc], pending, at = true, targets[pc], frame()+targets[pc][3]
        end
    end)
    local function snapshot(now, name, origin)
        local vram = emu.memType.snesVideoRam
        local file = assert(io.open(root.."first/"..(name=="page" and "tiles" or name)..".bin","wb"))
        file:write(string.pack("<I2",now))
        for y=0,5 do
            for x=0,17 do
                local pos = 2*(origin + y*32 + x)
                local tile = emu.read(pos,vram) + emu.read(pos+1,vram)*256
                file:write(string.pack("<I2",tile))
                for i=0,15 do file:write(string.char(emu.read(0x6000+(tile%1024)*16+i,vram))) end
            end
        end
        file:close()
    end
    return function(now)
        if not pending then return end
        local png = emu.takeScreenshot()
        if now ~= at then return end
        local name, origin = pending[1], pending[2]
        pending = nil
        local file = assert(io.open(root.."first/"..name..".png","wb"))
        file:write(png)
        file:close()
        snapshot(now,name,origin)
        if upper and name == "together" then snapshot(now,"sarah",0x2884) end
        if upper and (name == "lead" or name == "name") then
            snapshot(now,name.."-upper",0x288C)
        end
    end
end
