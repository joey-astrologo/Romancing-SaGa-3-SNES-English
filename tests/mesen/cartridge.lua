-- Observe the cartridge only. Record the script cursor, window and ROM
-- width table reads on each draw. The game performs all graphics writes.
return function(root, hook, read, word, snapshot)
    local log = assert(io.open(root.."english.tsv","w"))
    local block
    local shared = os.getenv("RS_COMBINED") == "1"
    hook(0xFF1F7C, function()
        if word(0xD51B) ~= 0x401 then return end
        local w = word(0xD5A5)
        block = {string.format("%04X\t%02X\t%04X\t%04X",
                 word(0x78),read(0x8D),word(0xD5C2+w),word(0xD5BA+w))}
    end)
    emu.addMemoryCallback(function(addr)
        assert(block, "English widths read outside event 401")
        block[#block+1] = string.format("%06X",addr)
    end, emu.callbackType.read,shared and 0xFA5A80 or 0xFA59E0,
        shared and 0xFA5AA4 or 0xFA59FF,emu.cpuType.snes,emu.memType.snesMemory)
    hook(0xFF1FD6, function()
        if not block then return end
        log:write(table.concat(block,"\t"),"\n")
        log:flush()
        block = nil
    end)
    return function(frame)
        if frame==9170 then snapshot("prompt") end
        if frame==9210 then snapshot("original") end
        if frame==9260 then snapshot("options") end
    end
end
