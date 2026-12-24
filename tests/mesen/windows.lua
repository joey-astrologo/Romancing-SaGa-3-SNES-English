-- Observe the stock script reader and both sides of the Japanese glyph draw.
return function(root, hook, read, word, frame)
    local out = assert(io.open(root.."windows.tsv","w"))
    local top,at
    local function record(kind)
        local event = word(0xD51B)
        local w = word(0xD5A5)
        local addr = read(0x7A)*65536 + word(0x78)
        if event==0x840 and kind=="step" then
            -- Read the origin before the first glyph, then capture during the wait.
            if addr==0xFC0D24 or addr==0xFCE0A3 then top = word(0xD5BA+w) end
            if top and not at and emu.read(addr,emu.memType.snesMemory,false)==0x2B then
                at = frame()+12
            end
        end
        out:write(string.format("%d %03X %s %06X %02X %02X %02X %02X %04X %04X %02X\n",
            frame(),event,kind,addr,emu.read(addr,emu.memType.snesMemory,false),
            read(0xD599),w,read(0xD5A7+w),word(0xD5C0+w),word(0xD5C2+w),read(0xD5B1+w)))
        out:flush()
    end
    emu.addEventCallback(function()
        if frame()~=at then return end
        local png = assert(io.open(root.."window/castle.png","wb"))
        png:write(emu.takeScreenshot())
        png:close()
        local file = assert(io.open(root.."window/castle.bin","wb"))
        local vram = emu.memType.snesVideoRam
        file:write(string.pack("<I2",frame()))
        for y=0,5 do
            for x=0,17 do
                local pos = 2*(top+y*32+x)
                local tile = emu.read(pos,vram)+emu.read(pos+1,vram)*256
                file:write(string.pack("<I2",tile))
                for i=0,15 do file:write(string.char(emu.read(0x6000+(tile%1024)*16+i,vram))) end
            end
        end
        file:close()
    end,emu.eventType.endFrame)
    hook(0xC01BC6,function() record("step") end)
    hook(0xFF1F7C,function() record("glyph") end)
    hook(0xFF1F7F,function() record("return") end)
end
