-- Collect the walking poses on the return to the roster without changing
-- the controller script, profile sampling or boot fixture.
return function(root,hook,entry,read,word,fail,tick)
    local function sample()
        local frame=tick()
        if frame>=812 and frame<=848 and frame%4==0 then
            local file=assert(io.open(root.."walk"..frame..".png","wb"))
            file:write(emu.takeScreenshot())
            file:close()
        end
        return frame
    end
    dofile(assert(os.getenv("RS_CONFIRM")))(root,hook,entry,read,word,fail,sample)
end
