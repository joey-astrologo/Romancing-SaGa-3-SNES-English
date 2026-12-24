-- Exercise the wallet limit and the large timed window using original events.
return function(root,dest,variant,hook,read,word,frame,entry)
    local function write(pos,value,n)
        for i=0,n-1 do
            emu.write(pos+i,value%256,emu.memType.snesWorkRam)
            value = value//256
        end
    end
    if dest==0x8A7 then
        local values = {take0={1200,70000},stay1={1200,70000},all0={1200,3456},
                        edge0={9999,1},full0={10000,12345},zero0={0,0}}
        local amounts = assert(values[variant])
        write(0xF31A,amounts[1],2)
        write(0xF31C,amounts[2],4)
        local function money(tag)
            entry(tag,string.format("%d %d",word(0xF31A),word(0xF31C)+65536*word(0xF31E)))
        end
        hook(0xC02B4E,function()
            entry("limit",tostring(word(0xEF01)))
            money("wallet")
        end)
        hook(0xC02B27,function() money("combined") end)
        return function() money("balance") end
    end
    if variant=="long" then
        for i=0,7 do write(0xF300+i,0x87+i,1) end
    end
    local count,shot = 0,nil
    hook(0xC01BC6,function()
        local pc = read(0x7A)*65536+word(0x78)
        if emu.read(pc,emu.memType.snesMemory,false)==0x2B and read(0xD5A7)~=0 then
            count = count+1
            entry("verse",string.format("%04X %02X",word(0xD5C0),read(0xD5C3)))
            shot = frame()+20
        end
    end)
    emu.addEventCallback(function()
        if frame()~=shot then return end
        local png = assert(io.open(root.."verse"..count..".png","wb"))
        png:write(emu.takeScreenshot())
        png:close()
        local data = assert(io.open(root.."verse"..count..".bin","wb"))
        local top = word(0xD5BA)-64*read(0xD5C3)-2*read(0xD5C2)
        local vram = emu.memType.snesVideoRam
        data:write(string.pack("<I2I2",shot,top))
        for y=0,23 do
            for x=0,29 do
                local pos = 2*(top+32*y+x)
                local tile = emu.read(pos,vram)+256*emu.read(pos+1,vram)
                data:write(string.pack("<I2",tile))
                for i=0,15 do data:write(string.char(emu.read(0x6000+(tile%1024)*16+i,vram))) end
            end
        end
        data:close()
    end,emu.eventType.endFrame)
end
