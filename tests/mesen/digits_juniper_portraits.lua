-- Reuse Katarina's checkpoint with the title and sex fixture.
-- The first MP draw uses the last tile which previously padded Sex.
return function(root,hook,entry,read,word,fail,tick)
    local function nextFrame()
        local frame=tick()
        if frame==7970 then
            assert(read(0xF000)==7)
            for i,v in ipairs({0,0,255,255}) do
                emu.write(0xF019+i,v,emu.memType.snesWorkRam)
            end
            entry("stats","0/0 255/255")
        end
        return frame
    end
    dofile(assert(os.getenv("RS_DIRECT")))(root,hook,entry,read,word,fail,nextFrame)
end
