-- Only the three stress cases change the bag, immediately before the last grant.
return function(variant,hook,read,word,entry,record)
    local function bag(tag)
        local data = {}
        for i=0,63 do data[i+1]=string.format("%02X",read(0xF32A+i)) end
        entry(tag,table.concat(data))
    end
    local function write(pos,value)
        emu.write(pos,value,emu.memType.snesWorkRam)
    end
    if variant=="alternate" then
        -- Flag 35 selects the transfer to 858 instead of the call to 853.
        local pos = 0xF46A+0x35//2
        write(pos,read(pos)-read(pos)%16+12)
    end
    local function cap(item)
        for i=0,31 do
            local slot = 0xF32A+2*i
            if read(slot)==item and read(slot+1)>0 then
                write(slot+1,99)
                return
            end
        end
        error("Missing stack")
    end
    -- In 859 a failed fifth or sixth grant can select the same 85A
    -- destination as a jump. The normal route calls it and returns.
    if variant=="fifth" or variant=="sixth" then
        local grants = 0
        hook(0xC02E1F,function()
            grants = grants+1
            if grants==5 and variant=="fifth" then
                write(0xF32A,1)
                write(0xF32B,99)
                bag("capped")
            elseif grants==6 and variant=="sixth" then
                for i=0,31 do
                    write(0xF32A+2*i,0x40+i)
                    write(0xF32B+2*i,1)
                end
                bag("full")
            end
        end)
    end
    local count = 0
    local pending = false
    hook(0xC02E1F,function()
        if read(0x7A)==0xFC and word(0x78)==0x2E06 and variant=="newline" then
            cap(1)
            bag("before")
            pending = true
            return
        end
        if word(0xD51B)~=0x853 then return end
        count = count+1
        if count==1 then bag("initial") end
        if count==16 then
            bag("earned")
            if variant=="packed" then
                for i=0,31 do
                    write(0xF32A+2*i,0x40+i)
                    write(0xF32B+2*i,1)
                end
            elseif variant=="capped" then
                cap(6)
            end
            bag("before")
            pending = true
        end
    end)
    hook(0xC01BC6,function()
        if pending then
            bag("after")
            pending = false
        end
    end)
    hook(0xC01EF5,function() record("observe") end)
end
