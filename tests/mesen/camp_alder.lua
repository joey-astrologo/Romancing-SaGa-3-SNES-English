-- Reuse Spruce's 852 -> 853 -> 854 selection and observe the second name.
return function(root,dest,variant,hook,read,word,frame,entry)
    dofile(assert(os.getenv("RS_SHARED_SPRUCE")))(root,dest,variant,hook,read,word,frame,entry)
    local start = tonumber(os.getenv("RS_JULIAN_PC"),16)
    local source = os.getenv("RS_JULIAN_NAME")
    local active,old,prior = false,nil,{}
    local function bytes(at)
        local text = ""
        for i=0,7 do text = text..string.format("%02X",read(at+i)) end
        return text
    end
    local function log(tag)
        entry(tag,string.format("%06X %04X %02X %06X %04X %s",
              read(0x7A)*65536+word(0x78),word(0x7B),read(0x77),
              read(0xD524)*65536+word(0xD522),word(0xD525),bytes(0xD56D)))
    end
    local function write(p,x) emu.write(p,x,emu.memType.snesWorkRam) end
    hook(0xC01BC6,function()
        local pc = read(0x7A)*65536+word(0x78)
        if pc==start then
            assert(not active and word(0xD51B)==0x854 and #source==16)
            old = read(0xF000)
            active = true
            write(0xF000,0)
            for i=0,7 do
                prior[i] = read(0xF300+i)
                write(0xF300+i,tonumber(source:sub(2*i+1,2*i+2),16))
            end
            entry("player",string.format("%02X %s",read(0xF000),bytes(0xF300)))
        elseif active and pc==0x7ED56D then
            log("julianbuffer")
        elseif active and pc==start+2 then
            log("julianresume")
            write(0xF000,old)
            for i=0,7 do write(0xF300+i,prior[i]) end
            entry("restoreplayer",string.format("%02X %s",read(0xF000),bytes(0xF300)))
            active = false
        end
    end)
    hook(0xFA5CAC,function() if active then log("defaultname") end end)
    hook(0xFF2006,function() if active then log("kananame") end end)
    hook(0xC6A200,function() if active then log("keyboard") end end)
end
