-- Observe the entire event 84A, including nested name and place reads.
return function(root, hook, read, word, frame, arrival, exchange, kitchen, ship, ending)
    local path = root.."sinon/"
    local log = assert(io.open(path.."steps.tsv","w"))
    local at, name
    local shipBase = ending and 0xEDC800 or 0xFCE8C0
    local namesBase = shipBase + 11*64
    if ending then
        local extra = assert(io.open(path.."ending.bin","wb"))
        emu.addMemoryCallback(function(addr)
            extra:write(string.pack("<I2",addr-0xEDCC80))
            extra:flush()
        end,emu.callbackType.read,0xEDCC80,0xEDCE7F,emu.cpuType.snes,emu.memType.snesMemory)
    end
    if exchange then
        local stack = assert(io.open(path.."stack.tsv","w"))
        hook(0xC0327E, function()
            if word(0xD51B)~=0x84A then return end
            local back = 0xD51D + 5*(read(0x77)-1)
            stack:write(string.format("%d %d %02X%04X %04X %04X %04X %04X %04X %04X %04X\n",
                frame(),read(0x77),read(back+2),word(back),word(back+3),word(0x7B),
                word(0xD56D),word(0xD56F),word(0xF300),word(0xF302),word(0xF304)))
            stack:flush()
        end)
        local masks = assert(io.open(path.."names.bin","wb"))
        emu.addMemoryCallback(function(addr)
            masks:write(string.pack("<I2",addr-namesBase))
            masks:flush()
        end,emu.callbackType.read,namesBase,namesBase+447,emu.cpuType.snes,emu.memType.snesMemory)
    end
    if ship then
        local shipMasks = assert(io.open(path.."ship.bin","wb"))
        emu.addMemoryCallback(function(addr)
            shipMasks:write(string.pack("<I2",addr-shipBase))
            shipMasks:flush()
        end,emu.callbackType.read,shipBase,shipBase+703,emu.cpuType.snes,emu.memType.snesMemory)
    end
    if kitchen then
        local masks = assert(io.open(path.."sarah.bin","wb"))
        emu.addMemoryCallback(function(addr)
            if word(0xD51B)==0x84A then
                masks:write(string.char(addr-0xFA5A00))
                masks:flush()
            end
        end,emu.callbackType.read,0xFA5A00,0xFA5A7F,emu.cpuType.snes,emu.memType.snesMemory)
    end
    if arrival then
        local widths = assert(io.open(path.."widths.bin","wb"))
        emu.addMemoryCallback(function(addr)
            if word(0xD51B) == 0x84A then
                widths:write(string.char(addr-0xFA5A80))
                widths:flush()
            end
        end,emu.callbackType.read,0xFA5A80,0xFA5B00,emu.cpuType.snes,emu.memType.snesMemory)
    end
    hook(0xC01BC6, function()
        if word(0xD51B) ~= 0x84A then return end
        local addr = read(0x7A)*65536 + word(0x78)
        local op = emu.read(addr, emu.memType.snesMemory, false)
        local w = word(0xD5A5)
        log:write(string.format("%d %06X %02X %04X %04X %04X %04X\n",
            frame(),addr,op,w,word(0xD5C0+w),word(0xD5C2+w),word(0xD5BA+w)))
        log:flush()
        -- The shortest pause lasts eight frames. The kitchen line moves
        -- with its speaker during a wait and has no input pause at all.
        local original = addr
        if arrival then
            original = addr == 0xFCE43E and 0xFC1950 or addr-arrival
        end
        if exchange then
            if addr == 0xFCE55E then original = 0xFC19CC
            elseif addr >= 0xFC19E2+exchange then original = addr-exchange end
        end
        if kitchen then
            if addr == 0xFCE5DF then original = 0xFC1A1E
            elseif addr == 0xFCE622 then original = 0xFC1A30
            elseif addr >= 0xFC1A53+kitchen then original = addr-kitchen
            elseif addr >= 0xFC19F9+exchange then original = 0 end
        end
        if ship then
            if addr == 0xFCE6E7 then original = 0xFC1AA2
            elseif addr == 0xFCE702 then original = 0xFC1AB4
            elseif addr >= 0xFC1ABA+ship then original = addr-ship end
        end
        if ending and addr>=0xFC1ABC+ship then
            original = ({[0xFCE768]=0xFC1AD3,[0xFCE7D5]=0xFC1AED,[0xFCE812]=0xFC1B03,
                         [0xFCE89F]=0xFC1B2F,[0xFCE937]=0xFC1B5D})[addr] or 0
        end
        if op == 0x2C or original == 0xFC1A63 then
            at, name = frame()+6, string.format("%04X",original%65536)
        end
    end)
    local function source(kind)
        return function()
            if word(0xD51B) == 0x84A then
                log:write(frame()," ",kind,"\n")
                log:flush()
            end
        end
    end
    hook(0xC031CB, source("player"))
    hook(0xC03196, source("table"))
    local walk
    return function(now)
        if now==walk then
            local png = assert(io.open(path.."motion/walk.png","wb"))
            png:write(emu.takeScreenshot())
            png:close()
        end
        if now ~= at then return end
        if exchange and name=="1A63" then walk=now+23 end
        local png = assert(io.open(path..name..".png","wb"))
        png:write(emu.takeScreenshot())
        png:close()
        local function snapshot(label,origin,cols,rows)
            local vram = emu.memType.snesVideoRam
            local file = assert(io.open(path..label..".bin","wb"))
            file:write(string.pack("<I2",now))
            for y=0,rows-1 do
                for x=0,cols-1 do
                    local pos = 2*(origin+y*32+x)
                    local tile = emu.read(pos,vram)+emu.read(pos+1,vram)*256
                    file:write(string.pack("<I2",tile))
                    for i=0,15 do file:write(string.char(emu.read(0x6000+(tile%1024)*16+i,vram))) end
                end
            end
            file:close()
        end
        if ending and name>="1AD3" then
            snapshot(name.."-lower",0x29E2,28,8)
            if name<"1B03" then snapshot(name,0x2887,18,6)
            else snapshot(name,0x2842,28,8) end
        end
        if ship and (name=="1AA2" or name=="1AB4" or name=="1ABA") then
            snapshot(name.."-lower",0x29E2,28,8)
            if name~="1AA2" then snapshot(name,0x2887,18,6) end
        end
        if arrival and name=="1950" then snapshot(name,0x29E2,18,6) end
        if arrival and name=="199B" then snapshot(name,0x2942,28,8) end
        if kitchen and (name=="1A1E" or name=="1A30" or name=="1A63") then
            snapshot(name,0x2A6C,18,6)
        end
        if exchange and name=="19CC" then snapshot(name,0x2A8C,18,6) end
        if exchange and name=="19E2" then
            snapshot("lower",0x2A8C,18,6)
            snapshot(name,0x2929,18,6)
        end
        log:write(now," capture ",name,"\n")
        log:flush()
    end
end
