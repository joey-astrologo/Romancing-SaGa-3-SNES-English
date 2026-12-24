-- Leave branch selection and grant commands to the original 852/853 room fixture.
return function(root,dest,variant,hook,read,word,frame,entry)
    dofile(assert(os.getenv("RS_SHARED_GUARD")))(root,dest,variant,hook,read,word,frame,entry)
    local starts = {}
    for pc in assert(os.getenv("RS_HAZEL_CALLS")):gmatch("%x+") do starts[tonumber(pc,16)] = true end
    local name = assert(os.getenv("RS_HAZEL_NAME"))
    local saved,start = {},nil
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
    local function set(addr,x)
        saved[addr] = read(addr)
        emu.write(addr,x,emu.memType.snesWorkRam)
    end
    hook(0xC01BC6,function()
        local pc = read(0x7A)*65536+word(0x78)
        if starts[pc] then
            assert(not start and word(0xD51B)==0x853)
            start = pc
            if pc~=tonumber(os.getenv("RS_HAZEL_PLACE"),16) and name~="" then
                assert(#name==16)
                set(0xF000,3)
                for i=0,7 do set(0xF300+i,tonumber(name:sub(2*i+1,2*i+2),16)) end
            end
            entry("thomas",string.format("%02X %s",read(0xF000),bytes(0xF300)))
        elseif start and pc==0x7ED56D then
            log("live")
        elseif start and pc==start+2 then
            log("returned")
            for addr,x in pairs(saved) do emu.write(addr,x,emu.memType.snesWorkRam) end
            entry("revert",string.format("%02X %s",read(0xF000),bytes(0xF300)))
            start,saved = nil,{}
        end
    end)
    hook(0xFA5CAC,function() if start then log("bold853") end end)
    hook(0xFF2006,function() if start then log("kana853") end end)
    hook(0xC6A200,function() if start then log("keyboard853") end end)
end
