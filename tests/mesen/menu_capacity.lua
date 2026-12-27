-- Open Equipment with 31 or 32 occupied item slots. Keep the actor and
-- owned equipment unchanged and back out without moving a weapon.
return function(root,hook,entry,read,word,fail,tick)
    local t=0
    local count=root:find('/full/',1,true) and 32 or 31
    local keys={[330]='a',[780]='select',[930]='a',[1050]='a',[1170]='a',[1290]='right',[1380]='left',
                [1440]='b',[1560]='b',[1680]='b',[1800]='b'}
    local mode=tonumber(root:match('/list(%d)/'))
    if mode then
        count=32
        keys={[330]='a',[780]='select',[930]='down',[1050]='a',[1170]='r',
              [1290]='l',[1410]='b',[1530]='b'}
        if mode==0 then
            keys[840]='down' keys[990]='down'
        elseif mode==7 then
            keys[930]='a' keys[1050]=nil
        end
    end
    local function set(i,v) emu.write(i,v,emu.memType.snesWorkRam) end
    if mode and mode~=0 then
        hook(0xc53000,function()
            if t>=700 then set(0x600,mode) set(0x601,mode==8 and 2 or 0) end
        end)
    end
    for _,pc in ipairs({0xc56264,0xc56299,0xc562ba,0xc562d6}) do
        hook(pc,function()
            entry('draw',string.format('%06X %04X %04X %04X %04X',pc,word(0x61a),word(0x61c),
                                        word(0x68d),word(0x3d41)))
        end)
    end
    emu.addEventCallback(function()
        local key=keys[t-t%30]
        if t>=120 and t<300 then key='start' end
        if key and t%30<4 then emu.setInput({[key]=true},0) end
    end,emu.eventType.inputPolled)
    emu.addEventCallback(function()
        t=tick()
        if t==710 then
            for i=0,31 do
                set(0xf32a+2*i,i<count and i+8 or 255)
                set(0xf32b+2*i,i<count and 12 or 0)
            end
        end
        if t>=780 then
            entry('state',string.format('%04X %04X %04X %04X %04X',word(0x914),word(0xf30b),
                       word(0xf30d),word(0x3d41),word(0x3d83)))
            if t==1140 or t==1200 or t==1320 or t==1500 then
                local f=assert(io.open(root..t..'.vram','wb'))
                local data={}
                for i=0,65535 do data[i+1]=string.char(emu.read(i,emu.memType.snesVideoRam)) end
                f:write(table.concat(data)) f:close()
            end
            if t%60==0 then
                local f=assert(io.open(root..t..'.png','wb'))
                f:write(emu.takeScreenshot()) f:close()
                local data={}
                for i=0xf000,0xffff do data[#data+1]=string.char(read(i)) end
                f=assert(io.open(root..t..'.party','wb'))
                f:write(table.concat(data)) f:close()
            end
        end
        if t==1980 then entry('done',t) emu.stop(0) end
    end,emu.eventType.endFrame)
end
