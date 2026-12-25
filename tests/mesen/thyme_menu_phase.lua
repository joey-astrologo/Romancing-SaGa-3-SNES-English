-- Independent repeats after Equipment exit. Keep all visible and hidden PPU data.
return function(root,hook,entry,read,word,fail,tick)
    local getenv=os.getenv
    local extra=root:find('/last/',1,true) or root:find('/shoulder/',1,true)
    local file=extra and 'thyme_menu_extra.lua' or 'thyme_menu.lua'
    local path=getenv('RS_BUSINESS'):gsub('thyme_menu_phase.lua$',file)
    os.getenv=function(k)
        if k=='RS_BUSINESS' then return path end
        return getenv(k)
    end
    local function observe()
        local frame=tick()
        if frame>=8800 and math.abs((frame+15)%30-15)<=6 or
           math.abs(frame-8550)<=6 or math.abs(frame-8640)<=6 then
            local f=assert(io.open(root..frame..'.ppu','wb'))
            for _,region in ipairs({{emu.memType.snesVideoRam,65536},
                                     {emu.memType.snesSpriteRam,544},{emu.memType.snesCgRam,512}})do
                local data={}
                for j=1,region[2]do data[j]=string.char(emu.read(j-1,region[1]))end
                f:write(table.concat(data))
            end
            f:close()
            f=assert(io.open(root..frame..'.png','wb'))
            f:write(emu.takeScreenshot())
            f:close()
        end
        return frame
    end
    dofile(path)(root,hook,entry,read,word,fail,observe)
    os.getenv=getenv
end
