-- Reuse the same input schedules. Observe graphics and pose frames without
-- changing the game clock, controller state or cartridge.
return function(root,hook,entry,read,word,fail,tick)
    local custom=os.getenv("RS_NAME_CASE")=="wide"
    local center=custom and 1370 or 745
    local function save(name,data)
        local file=assert(io.open(root..name,"wb"))
        file:write(data)
        file:close()
    end
    local function sample()
        local frame=tick()
        if frame>=center-8 and frame<=center+24 and (frame-center)%4==0 then
            save("pose"..frame..".png",emu.takeScreenshot())
        end
        if frame==center then
            local bytes={}
            for i=0x2000,0x3fff do
                bytes[#bytes+1]=string.char(emu.read(i,emu.memType.snesVideoRam))
            end
            save("graphics.bin",table.concat(bytes))
        end
        return frame
    end
    dofile(os.getenv("RS_SCRIPT"))(root,hook,entry,read,word,fail,sample)
end
