-- Observe consecutive name calls in both orders, including double-byte glyphs.
return function(root,dest,variant,hook,read,word,frame,entry)
    dofile(assert(os.getenv("RS_SHARED_GUARD")))(root,dest,variant,hook,read,word,frame,entry)
    local fixed = {}
    local i = 0
    for addr in string.gmatch(assert(os.getenv("RS_BROOK")),"%x+") do
        i = i+1
        fixed[tonumber(addr,16)] = ({"brother","plot","baron"})[i]
    end
    assert(i==3)
    i = 0
    for addr in string.gmatch(assert(os.getenv("RS_WILLOW")),"%x+") do
        i = i+1
        fixed[tonumber(addr,16)] = ({"count","leonid","willow"})[i]
    end
    assert(i==3)
    fixed[tonumber(os.getenv("RS_BIRCH"),16)] = "birch"
    fixed[tonumber(os.getenv("RS_ESCORT"),16)] = "escort"
    fixed[tonumber(os.getenv("RS_REQUEST"),16)] = "request"
    local sinon = tonumber(os.getenv("RS_CAMP_SINON"),16)
    local place = tonumber(os.getenv("RS_PLACE"),16)
    local godwin = tonumber(os.getenv("RS_GODWIN"),16)
    local north = tonumber(os.getenv("RS_NORTH"),16)
    local maple = tonumber(os.getenv("RS_MAPLE"),16)
    local cedar = tonumber(os.getenv("RS_CEDAR"),16)
    local grove = tonumber(os.getenv("RS_GROVE"),16)
    local actor = tonumber(os.getenv("RS_ACTOR"),16)
    local custom = os.getenv("RS_GUARD_NAME")
    local saved,active = {},nil
    local function write(p,x)
        saved[p] = read(p)
        emu.write(p,x,emu.memType.snesWorkRam)
    end
    local function record(kind)
        local text = ""
        for i=0,7 do text = text..string.format("%02X",read(0xD56D+i)) end
        entry(kind,string.format("%s %06X %04X %02X %06X %04X %s",active,
              read(0x7A)*65536+word(0x78),word(0x7B),read(0x77),
              read(0xD51F)*65536+word(0xD51D),word(0xD520),text))
    end
    hook(0xC01BC6,function()
        local pc = read(0x7A)*65536+word(0x78)
        -- Godwin and his title are adjacent. The next instruction is both a
        -- return from the previous call and the start of another lookup.
        if active and fixed[pc] then
            assert((active=="plot" and fixed[pc]=="baron")
                or (active=="count" and fixed[pc]=="leonid")
                or (active=="leonid" and fixed[pc]=="count"))
            record("request-return")
            active = nil
        end
        if pc==maple or pc==cedar or pc==grove or fixed[pc] or pc==sinon or pc==place or pc==actor or pc==godwin or pc==north then
            assert(not active and word(0xD51B)==0x852)
            active = pc==maple and "maple" or pc==cedar and "cedar" or pc==grove and "grove" or fixed[pc] or pc==sinon and "sinon" or pc==place and "place" or pc==godwin and "godwin" or pc==north and "north" or "actor"
            saved = {}
            if (pc==actor or pc==north or pc==grove or fixed[pc]=="willow" or fixed[pc]=="birch" or fixed[pc]=="escort" or fixed[pc]=="request") and custom~="" then
                assert(#custom==16)
                write(0xF000,6)
                for i=0,7 do write(0xF300+i,tonumber(custom:sub(2*i+1,2*i+2),16)) end
            end
        elseif active and pc==0x7ED56D then
            record("request-buffer")
            for p,v in pairs(saved) do emu.write(p,v,emu.memType.snesWorkRam) end
        elseif active and read(0x7A)~=0x7e then
            record("request-return")
            active = nil
        end
    end)
    hook(0xFA5CAC,function() if active then record("request-bold") end end)
    hook(0xFF2006,function() if active then record("request-native") end end)
end
