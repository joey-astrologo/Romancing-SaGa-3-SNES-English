-- Set one test condition in the temporary room session. The original
-- interpreter chooses the branch, checks the party and transfers the items.
return function(dest,variant,hook,read,word,entry,record)
    local function write(pos,x) emu.write(pos,x,emu.memType.snesWorkRam) end
    local function flag(index,x)
        local pos = 0xF46A+index//2
        local old = read(pos)
        write(pos,index%2==0 and x*16+old%16 or old-old%16+x)
    end
    if dest==0x5C5 then flag(0x84,1) flag(0x86,5) end
    if dest==0x0A4 then flag(0x4F,10) flag(0xFD,0) end
    -- The temporary room re-enters 401. Flag 37 lets it return to A20.
    if dest==0xA20 then flag(0x8C,0) flag(0x32,0) flag(0x37,0) end

    local function dump(pos,n)
        local s = {}
        for i=0,n-1 do s[i+1]=string.format("%02X",read(pos+i)) end
        return table.concat(s)
    end
    local function snapshot(kind)
        -- Party count, first member, equipment, inventory and storage.
        entry(kind,table.concat({dump(0xF319,1),dump(0xF000,1),dump(0xF047,8),
              dump(0xF32A,64),dump(0xF36A,256)}," "))
    end
    local pending = false
    hook((dest==0x756 or dest==0xA20) and 0xC02C9F or 0xC02B89,function()
        if variant=="bag" then
            write(0xF32E,0xF0) write(0xF32F,1)
        elseif variant=="equipped" then
            write(0xF04E,7)
        elseif variant=="stow" or variant=="full" then
            -- Two copies of 07 stack, and 14 takes the empty slot.
            write(0xF000,9)
            for i=0,7 do write(0xF047+i,0xFF) end
            write(0xF047,7) write(0xF048,0x14) write(0xF04E,7)
            write(0xF32A,7) write(0xF32B,2)
            write(0xF32E,0xFF) write(0xF32F,0)
            if variant=="full" then
                -- Two Greatswords with room for only one more in storage.
                write(0xF049,0x14)
                write(0xF36A+0x14,98)
                for i=1,31 do
                    write(0xF32A+2*i,0x40+i)
                    write(0xF32B+2*i,1)
                end
            end
        end
        record("observe")
        snapshot("before")
        pending = true
    end)
    hook(0xC01BC6,function()
        if pending then
            snapshot("after")
            pending = false
        end
    end)
    return function() snapshot("final") end
end
