-- Read only. Time the window against its own event entry on every route.
return function(root, hook, read, word, frame)
    local log = assert(io.open(root.."ride/steps.tsv","w"))
    local widths = assert(io.open(root.."ride/widths.bin","wb"))
    local at
    hook(0xC01BC6, function()
        if word(0xD51B) ~= 0x849 then return end
        local addr = read(0x7A)*65536 + word(0x78)
        local op = emu.read(addr,emu.memType.snesMemory,false)
        log:write(string.format("%d %06X %02X\n",frame(),addr,op))
        log:flush()
        if op == 0x2B and not at then at = frame()+10 end
    end)
    emu.addMemoryCallback(function(addr)
        if word(0xD51B) == 0x849 then
            widths:write(string.char(addr-0xFA5A80))
            widths:flush()
        end
    end,emu.callbackType.read,0xFA5A80,0xFA5B00,emu.cpuType.snes,emu.memType.snesMemory)
    return function(now)
        if now ~= at then return end
        local png = assert(io.open(root.."ride/window.png","wb"))
        png:write(emu.takeScreenshot())
        png:close()
        local vram = emu.memType.snesVideoRam
        local file = assert(io.open(root.."ride/window.bin","wb"))
        file:write(string.pack("<I2",now))
        for y=0,5 do
            for x=0,17 do
                local pos = 2*(0x296C+y*32+x)
                local tile = emu.read(pos,vram)+emu.read(pos+1,vram)*256
                file:write(string.pack("<I2",tile))
                for i=0,15 do file:write(string.char(emu.read(0x6000+(tile%1024)*16+i,vram))) end
            end
        end
        file:close()
    end
end
