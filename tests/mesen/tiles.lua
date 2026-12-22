-- Shared, read-only BG3 evidence for stock, preview and English sessions.
return function(root)
    local ram, vram = emu.memType.snesWorkRam, emu.memType.snesVideoRam
    local function snapshot(name)
        local file = assert(io.open(root..name..".bin","wb"))
        local function dump(mem, start, count)
            local bytes = {}
            for i=0,count-1 do bytes[i+1]=string.char(emu.read(start+i,mem)) end
            file:write(table.concat(bytes))
        end
        dump(vram,0x5280,384) -- six 32-tile rows of the BG3 map
        dump(vram,0x6800,2048) -- 128 pattern tiles
        dump(ram,0xD3C2,64) -- two option lists
        dump(ram,0xD502,4) -- option origins
        file:close()
    end

    return snapshot
end
