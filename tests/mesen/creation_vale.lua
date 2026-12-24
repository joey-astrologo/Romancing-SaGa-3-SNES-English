-- Observe the two roster pages on the unchanged controller schedules.
return function(root,hook,entry,read,word,fail,tick)
    local route=tonumber(os.getenv("RS_CREATION"))
    local function save(name,data)
        local file=assert(io.open(root..name,"wb"))
        file:write(data)
        file:close()
    end
    local count=0
    hook(0xC59CD9,function()
        local row={}
        for i=0,1023 do row[#row+1]=string.char(read(0x2B28+i)) end
        count=count+1
        save(string.format("row%02d.bin",count),table.concat(row))
    end)
    local function sample()
        local frame=tick()
        if frame==296 then save("opening.png",emu.takeScreenshot()) end
        if frame==(route<4 and 488 or 490) then save("selection.png",emu.takeScreenshot()) end
        if route==8 and frame>=740 and frame<=776 and frame%4==0 then
            save("pose"..frame..".png",emu.takeScreenshot())
        end
        if route==8 and frame>=812 and frame<=848 and frame%4==0 then
            save("walk"..frame..".png",emu.takeScreenshot())
        end
        return frame
    end
    dofile(os.getenv("RS_DRIVER"))(root,hook,entry,read,word,fail,sample)
end
