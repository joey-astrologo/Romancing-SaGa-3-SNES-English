-- Like the NPC fixture, reuse interaction 406 from Katarina's room.
-- The original interpreter handles every subsequent selection and return.
return function(root,hook,read,word,frame,entry)
    local variant = assert(os.getenv("RS_LINKED_CASE"))
    local branch = os.getenv("RS_BRANCH")
    local afterReturn = os.getenv("RS_RETURN")
    local dest = variant=="crew" and 0x4B3 or 0x4E3
    if variant=="masquerade" then dest = 0xAF3 end
    if branch then
        dest = tonumber(branch) and 0x01E or 0x045
    end
    if afterReturn then dest = tonumber(afterReturn,16) end
    local active,at,top = false,nil,nil
    local party = os.getenv("RS_PARTY")
    local finishParty,finishBank
    local count = 0
    local wide = variant=="masquerade"
    local longer = variant=="longer"
    local follow = variant=="follow"
    -- The castle closes too quickly for the normal 12-frame prompt capture.
    -- The other three scenes wait on a timer instead of controller input.
    local timedCapture = variant=="passages" and (dest==0x840 or dest==0x49F or dest==0x847 or dest==0xAF5)
    local cue,castle
    local rescue = variant=="rescue" or variant=="trio"
    local narrow = false
    local file = assert(io.open(root.."calls.tsv","w"))
    local slots = assert(io.open(root.."slots.tsv","w"))
    local function record(kind)
        local w = word(0xD5A5)
        file:write(string.format("%d %s %03X %02X%04X %04X %02X %02X%04X %04X %02X %02X %02X %04X %04X %02X\n",
            frame(),kind,word(0xD51B),read(0x7A),word(0x78),word(0x7B),read(0x77),
            read(0xD51F),word(0xD51D),word(0xD520),read(0xD599),w,read(0xD5A7+w),
            word(0xD5C0+w),word(0xD5C2+w),read(0xD5B1+w)))
        file:flush()
    end
    hook(0xC01B4C,function()
        -- Robin's second event starts after control returns to the game.
        if follow and dest==0x636 and word(0x8D)==0x637 then
            assert(not active)
            active = true
        end
        if word(0x8D)~=0x406 then return end
        assert(not active)
        local before = read(0xF4BE)
        if not branch and tonumber(variant) then
            emu.write(0xF4BE,before-before%16+tonumber(variant),emu.memType.snesWorkRam)
        end
        emu.write(0x8D,dest%256,emu.memType.snesWorkRam)
        emu.write(0x8E,dest//256,emu.memType.snesWorkRam)
        entry("fixture",string.format("406 %03X %02X %02X",word(0x8D),before,read(0xF4BE)))
        active = true
        if variant=="passages" or follow or variant=="later" then
            -- Reach the dialogue with normal flag comparisons in the room fixture.
            local function setFlag(index,value)
                local pos = 0xF46A+index//2
                local x = read(pos)
                local y = index%2==0 and value*16+x%16 or x-x%16+value
                emu.write(pos,y,emu.memType.snesWorkRam)
                entry("flag",string.format("%02X %02X %02X",index,x,y))
            end
            if dest==0x6E6 or dest==0xA16 then
                -- Model the continuation branch after battle. The default
                -- room state would instead end this script at command 4F0B.
                hook(0xC01BC6,function()
                    if active and read(0x7A)==0xFC and word(0x78)==0xC807 then setFlag(0x72,0) end
                end)
            end
            if variant=="later" and dest==0x4B5 then setFlag(0xBE,8) end
            if variant=="later" and dest==0x531 then setFlag(0xB7,3) end
            if dest==0x057 then setFlag(0xCE,0) end
            if dest==0x510 then setFlag(0xCE,1) end
            if dest==0x5F4 then setFlag(0x9A,0) setFlag(0x97,8) setFlag(0x9D,0) end
            if dest==0x54E then setFlag(0x33,12) end
            if dest==0x636 then setFlag(0xCF,6) end
            if dest==0x722 then setFlag(0x36,12) setFlag(0x80,10) end
            if dest==0x5B8 then setFlag(0xA9,0) setFlag(0xBA,0) end
        end
        local bank = os.getenv("RS_BANK")
        if bank then finishBank = dofile(bank)(root,dest,variant,hook,read,word,frame,entry) end
        local extended = os.getenv("RS_EXTENDED")
        if extended then dofile(extended)(dest,variant,hook,read,word,entry,record) end
        local grants = os.getenv("RS_GRANTS")
        if grants then dofile(grants)(variant,hook,read,word,entry,record) end
        local menus = os.getenv("RS_MENUS")
        if menus then dofile(menus)(root,dest,variant,hook,read,word,frame,entry) end
        if party then finishParty = dofile(party)(dest,variant,hook,read,word,entry,record) end
    end)
    if rescue or dest==0x48F then
        -- Exercise both empty values and a two-byte glyph before the indirect read.
        if dest==0x48F then
            local sample = ({double=0x20,zero=0,blank=0x50})[variant]
            if sample then
                hook(0xC0327F,function()
                    if active then
                        emu.write(0xF300,sample,emu.memType.snesWorkRam)
                        if variant=="double" then emu.write(0xF301,0xDD,emu.memType.snesWorkRam) end
                    end
                end)
            end
        end
        -- Change one comparison input, restoring it when the selected event starts.
        local address,original
        local function choose(pos,value)
            address,original = pos,read(pos)
            emu.write(pos,value,emu.memType.snesWorkRam)
            entry("input",string.format("%04X %02X %02X",pos,original,value))
        end
        hook(0xC02F22,function()
            if active and variant=="trio" and word(0xD51B)==0x4AB then
                assert(word(0xEF00)==0xF319)
                choose(0xF319,3)
            end
        end)
        hook(0xC02F5F,function()
            if active and variant=="rescue" and word(0xD51B)==0x4B0 then
                choose(0xF485,0xC0+read(0xF485)%16)
            end
        end)
        hook(0xC01B4C,function()
            if address then
                emu.write(address,original,emu.memType.snesWorkRam)
                address = nil
            end
        end)
        for _,pc in ipairs({0xC024D6,0xC024DC,0xC024DF,0xC024E2,0xC0327F}) do
            hook(pc,function()
                if active then
                    record("observe")
                    entry("handler",string.format("%06X %02X %02X %02X %02X %02X %02X",pc,
                        read(0xD6B8),read(0xD006),read(0x82),read(0x84),read(0xF300),read(0xF301)))
                end
            end)
        end
    end
    if branch then
        hook(0xC02E73,function()
            if active then entry("choice",string.format("%02X %02X %04X",read(0xD3BF),read(0xD3C1),word(0xEF01))) end
        end)
    end
    -- The Japanese path resumes at FF:1FFC after the font hook. Log the
    -- post-fetch cursor so a misplaced English range is independently visible.
    if afterReturn or variant=="masquerade" then
        local file = assert(io.open(root.."stock.tsv","w"))
        hook(0xFF1FFC,function()
            if active then
                file:write(string.format("%d %02X%04X\n",frame(),read(0x7A),word(0x78)))
                file:flush()
            end
        end)
    end
    hook(0xC03756,function() if active then record("pop") end end)
    hook(0xC01BC6,function()
        local e = word(0xD51B)
        if e==0x842 or e==0xB48 or e==0xB3A then
            slots:write(string.format("%d %03X %02X%04X %02X %02X",frame(),e,
                read(0x7A),word(0x78),read(0xD599),word(0xD5A5)))
            for w=0,64,64 do
                slots:write(string.format(" %02X %04X %04X %02X",read(0xD5A7+w),
                    word(0xD5C0+w),word(0xD5C2+w),read(0xD5B1+w)))
            end
            slots:write("\n")
            slots:flush()
        end
        if timedCapture and e==dest and (active or dest==0x840) then
            if dest==0x840 and frame()==1744 then castle=word(0xD5BA+word(0xD5A5)) end
            local address = read(0x7A)*65536+word(0x78)
            local code = emu.read(address,emu.memType.snesMemory,false)
            if code==(dest==0x840 and 0x2C or 0x2B) and read(0xD5A7+word(0xD5A5))~=0 then
                cue = frame()+(dest==0x840 and 5 or 12)
            end
        end
        if not active then return end
        if branch and tonumber(branch) and word(0x78)==0x0E9D and read(0x7A)==0xFA then
            local before = read(0xF4BE)
            emu.write(0xF4BE,before-before%16+tonumber(branch),emu.memType.snesWorkRam)
            entry("flag",string.format("A9 %02X %02X",before,read(0xF4BE)))
        end
        record("step")
        local pc = read(0x7A)*65536+word(0x78)
        local code = emu.read(pc,emu.memType.snesMemory,false)
        if follow and dest==0xA16 and code==0x2B and read(0xD5A7+word(0xD5A5))~=0
            and emu.read(pc+1,emu.memType.snesMemory,false)==0x18
            or longer and code==0x2B or variant=="masquerade" and code==0x2B and emu.read(pc+1,emu.memType.snesMemory,false)==0x60
            or variant~="masquerade" and code==0x2C and (not rescue or read(0xD5A7+word(0xD5A5))~=0)
            or rescue and code==0x2B and word(0xD5C0+word(0xD5A5))==0x107 and read(0xD5A7+word(0xD5A5))~=0 then
            local w = word(0xD5A5)
            if afterReturn then wide = read(0xD5C0+w)==14 end
            narrow = (rescue or longer) and word(0xD5C0+w)==0x107
            top = word(0xD5BA+w)-64*read(0xD5C3+w)-2*read(0xD5C2+w)
            count = count+1
            at = frame()+12
        end
    end)
    return function(now)
        if branch and dest==0x045 and (now==8240 or now==8560) and active then
            local png = assert(io.open(root.."menu"..now..".png","wb"))
            png:write(emu.takeScreenshot())
            png:close()
        end
        -- The host video thread can skip frames in fast-forward. Pace only
        -- the short castle capture, without advancing the emulated clock.
        if timedCapture and dest==0x840 and now>=1768 and now<=1773 then
            local untilTime = os.clock()+0.025
            while os.clock()<untilTime do end
        end
        -- A screenshot can trail the PPU by a frame. Capture the actual
        -- tile map and patterns independently on each short-pause frame.
        local short = castle and now>=1770 and now<=1773
        if now==at or short then
            local origin = short and castle or top
            local path = root..(short and "cue"..now or "page"..count)
            if not short then
                local png = assert(io.open(path..".png","wb"))
                png:write(emu.takeScreenshot())
                png:close()
            end
            local data = assert(io.open(path..".bin","wb"))
            data:write(string.pack("<I2",now))
            local vram = emu.memType.snesVideoRam
            local height,width = wide and 8 or 6,wide and 28 or 18
            if narrow then height,width = 2,14 end
            for y=0,height-1 do
                for x=0,width-1 do
                    local pos = 2*(origin+32*y+x)
                    local tile = emu.read(pos,vram)+256*emu.read(pos+1,vram)
                    data:write(string.pack("<I2",tile))
                    for i=0,15 do data:write(string.char(emu.read(0x6000+(tile%1024)*16+i,vram))) end
                end
            end
            data:close()
        end
        -- Track the last tile transfer through the dismissal of line 58455.
        if now==cue or timedCapture and dest==0x840 and now>=1770 and now<=1776 then
            local file = assert(io.open(root.."cue"..now..".png","wb"))
            file:write(emu.takeScreenshot())
            file:close()
        end
        if active and read(0x76)==0 then
            if finishBank then finishBank() end
            if finishParty then finishParty() end
            record("done")
            active = false
        end
    end
end
