-- Redirect only the relevant flag comparison at the end of 853. The
-- original reader and selector take the jump into Ellen, Sarah or Monika.
return function(root,dest,variant,hook,read,word,frame,entry)
    assert(dest==0x852)
    local function arg(key) return assert(tonumber(os.getenv("RS_ROWAN_"..key),16)) end
    local gate,flag,target = arg("GATE"),arg("FLAG"),arg("EVENT")
    local lookup,short = arg("LOOKUP"),arg("SHORT")
    local name = assert(os.getenv("RS_ROWAN_NAME"))
    local address = 0xF46A+flag//2
    local saved,start,prior,shot,top = nil,false,{},nil,nil
    local function bytes(addr)
        local text = ""
        for i=0,7 do text = text..string.format("%02X",read(addr+i)) end
        return text
    end
    local function log(tag)
        entry(tag,string.format("%06X %04X %02X %06X %04X %s",
              read(0x7A)*65536+word(0x78),word(0x7B),read(0x77),
              read(0xD524)*65536+word(0xD522),word(0xD525),bytes(0xD56D)))
    end
    local function write(addr,x) emu.write(addr,x,emu.memType.snesWorkRam) end
    local function set(addr,x) prior[addr]=read(addr) write(addr,x) end
    hook(0xC01B4C,function()
        if saved then
            assert(word(0x8D)==target)
            write(address,saved)
            entry("selected",string.format("%03X %02X",target,read(address)))
            saved=nil
        end
    end)
    hook(0xC01BC6,function()
        local pc = read(0x7A)*65536+word(0x78)
        if pc==gate then
            assert(not saved and word(0xD51B)==0x853)
            saved=read(address)
            write(address,flag%2==0 and saved%16+0xC0 or saved-saved%16+12)
            entry("gate",string.format("%06X %02X %02X %02X",pc,flag,saved,read(address)))
        elseif pc==lookup then
            assert(not start and word(0xD51B)==target)
            start=true
            if name~="" then
                assert(target==0x856 and #name==16)
                set(0xF000,2)
                for i=0,7 do set(0xF300+i,tonumber(name:sub(2*i+1,2*i+2),16)) end
            end
            entry("rowan",string.format("%02X %s",read(0xF000),bytes(0xF300)))
        elseif start and pc==0x7ED56D then
            log("live")
        elseif start and (pc==lookup+2 or pc==lookup+4) then
            log("returned")
            for addr,x in pairs(prior) do write(addr,x) end
            entry("revert",string.format("%02X %s",read(0xF000),bytes(0xF300)))
            start=false
        elseif target==0x856 and pc==short then
            local w=word(0xD5A5)
            assert(word(0xD5C0+w)==0x0107)
            top=word(0xD5BA+w)-64*read(0xD5C3+w)-2*read(0xD5C2+w)
            shot=frame()+2
            entry("short",string.format("%06X %04X",pc,top))
        end
    end)
    hook(0xFA5CAC,function() if start then log("bold") end end)
    hook(0xFF2006,function() if start then log("kana") end end)
    hook(0xC6A200,function() if start then log("keyboard") end end)
    emu.addEventCallback(function()
        if not shot then return end
        if frame()==shot+10 then
            -- The displayed video buffer can trail VRAM during a fast replay.
            -- Give it the same twelve-frame settling time as a full window.
            local png=assert(io.open(root.."short.png","wb"))
            png:write(emu.takeScreenshot())
            png:close()
            shot=nil
        end
        if frame()~=shot then return end
        local data=assert(io.open(root.."short.bin","wb"))
        data:write(string.pack("<I2",frame()))
        local vram=emu.memType.snesVideoRam
        for y=0,1 do
            for x=0,13 do
                local pos=2*(top+32*y+x)
                local tile=emu.read(pos,vram)+256*emu.read(pos+1,vram)
                data:write(string.pack("<I2",tile))
                for i=0,15 do data:write(string.char(emu.read(0x6000+(tile%1024)*16+i,vram))) end
            end
        end
        data:close()
    end,emu.eventType.endFrame)
end
