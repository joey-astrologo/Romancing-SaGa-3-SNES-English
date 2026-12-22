-- Isolated layout replays only. Record the Japanese renderer, then borrow
-- the text map and patterns during pauses.
return function(root, hook, read, word)
    local log = assert(io.open(root.."windows.tsv","w"))
    hook(0xFF1F7C, function()
        if word(0xD51B) ~= 0x846 then return end
        local w = word(0xD5A5)
        log:write(string.format("%04X %04X %04X %04X %04X %04X %02X\n",
            word(0x78), word(0x8D), w, word(0xD5C0+w), word(0xD5C2+w),
            word(0xD5BA+w), read(0xD5B1+w)))
        log:flush()
    end)
    local file = assert(io.open(root.."layout.bin","rb"))
    local frames, starts = {}, {}
    while true do
        local header = file:read(5)
        if not header then break end
        local frame = header:byte(1)+256*header:byte(2)
        local shot = {name=file:read(header:byte(3)),panels={}}
        for i=1,header:byte(4) do
            local map = file:read(2)
            shot.panels[i] = {base=2*(map:byte(1)+256*map:byte(2)), data=file:read(1728)}
        end
        frames[frame] = shot
        starts[frame-header:byte(5)] = shot
    end
    file:close()
    local vram = emu.memType.snesVideoRam
    local saved = {}
    local function put(address, value)
        assert(saved[address] == nil)
        saved[address] = emu.read(address,vram)
        emu.write(address,value,vram)
    end
    local function display(shot)
        -- 18 by 6 BG3 tiles per panel, each with a unique 2bpp pattern.
        local tile = 0x80
        for _,panel in ipairs(shot.panels) do
            for i=0,107 do
                local pos = panel.base + math.floor(i/18)*64 + i%18*2
                put(pos, tile%256)
                put(pos+1, 0x24+math.floor(tile/256))
                for b=0,15 do put(0x6000+tile*16+b,panel.data:byte(i*16+b+1)) end
                tile = tile+1
            end
        end
    end
    return function(frame)
        -- Request the intervening video frames too. A fast headless replay
        -- can otherwise return the preceding Japanese frame on capture.
        if next(saved) and not frames[frame] then emu.takeScreenshot() end
        if frames[frame] then
            local out = assert(io.open(root.."preview/"..frames[frame].name..".png","wb"))
            out:write(emu.takeScreenshot())
            out:close()
            for address,value in pairs(saved) do emu.write(address,value,vram) end
            saved = {}
        end
        if starts[frame] then
            assert(not next(saved), "overlapping layout previews")
            emu.takeScreenshot()
            display(starts[frame])
        end
    end
end
