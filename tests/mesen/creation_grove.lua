-- Reuse the tested controller routes and read the selected defaults on both pages.
return function(root,hook,entry,read,word,fail,tick)
    local wide=os.getenv("RS_CREATION")=="9"
    local poses=os.getenv("RS_SETUP_POSES")=="1"
    local function sample()
        local frame=tick()
        local function capture(name)
            local file=assert(io.open(root..name..".png","wb"))
            file:write(emu.takeScreenshot())
            file:close()
            file=assert(io.open(root..name..".bin","wb"))
            file:write(string.char(read(0xF000),read(0x3D85),read(0x3D86)))
            file:close()
        end
        if poses and frame>=645 and frame<=690 and frame%3==0 then capture("step"..frame) end
        if frame==(wide and 1280 or 680) then capture("stars") end
        if frame==(wide and 1340 or 716) then capture("weapons") end
        return frame
    end
    dofile(os.getenv("RS_ROSTER"))(root,hook,entry,read,word,fail,sample)
end
