-- Observe the normal Japanese renderer. Only the separately labelled font
-- sessions substitute finished tiles, after the original choices are ready.
return function(root, hook, read, word, preview, snapshot)
    local ram, vram = emu.memType.snesWorkRam, emu.memType.snesVideoRam
    local log = assert(io.open(root.."font.tsv","w"))
    local glyph
    hook(0xFF1F7C, function()
        if word(0xD51B) ~= 0x401 then return end
        local window = word(0xD5A5)
        glyph = {}
        for _,a in ipairs({0x78,0x8D,0xD5C0+window,0xD5C2+window,0xD5BA+window}) do
            glyph[#glyph+1] = string.format("%04X",word(a))
        end
        glyph[#glyph+1] = string.format("%02X",read(0xD5B1+window))
    end)
    emu.addMemoryCallback(function(addr)
        if glyph then glyph[#glyph+1] = string.format("%06X",addr) end
    end, emu.callbackType.read, 0xEC0000, 0xEC7FFF, emu.cpuType.snes, emu.memType.snesMemory)
    hook(0xFF1FD6, function()
        if not glyph then return end
        log:write(table.concat(glyph,"\t"),"\n")
        glyph = nil
    end)

    local function draw()
        local file = assert(io.open(root.."latin.bin","rb"))
        local data = file:read("*all")
        file:close()
        assert(#data == 1536 and read(0xD3BF)==0 and read(0xD3C1)==2)
        local function pair(addr,value,mem)
            emu.write(addr,value%256,mem)
            emu.write(addr+1,math.floor(value/256),mem)
        end
        -- Reuse the 24 allocated blocks, including the three that scrolled off.
        for line=0,2 do
            local base=0x80+line*32
            local attr=line==1 and 0x2C00 or 0x2400
            local map=0x2942+line*64
            for i=0,511 do emu.write(0x6000+base*16+i,data:byte(line*512+i+1),vram) end
            for i=0,31 do pair(2*(map+i%16+math.floor(i/16)*32),attr+base+i,vram) end
            if line>0 then
                local list=0xD3C2+(line-1)*32
                pair(list,8,ram)
                for i=0,7 do pair(list+2+i*2,attr+base+2*i,ram) end
            end
        end
    end
    return function(frame)
        if frame==9170 then snapshot("prompt") end
        if frame==9210 then
            snapshot("original")
            if preview then draw() end
        end
        if frame==9260 then
            snapshot("options")
            log:close()
        end
    end
end
