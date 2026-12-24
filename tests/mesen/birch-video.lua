-- Full uploads during the five changed rooftop turns, including both Wave draws.
return function(root,hook,read,word,frame,entry)
    local original=dofile(assert(os.getenv("RS_TEST")).."/willow-boss.lua")(root,hook,read,word,frame,entry)
    return function(now)
        original(now)
        for _,start in ipairs({9805,10177,10631,11501,12025}) do
            if now>=start-1 and now<=start+10 then
                local f=assert(io.open(root..now..".bin","wb"))
                local block={}
                for i=0,65535 do block[i+1]=string.char(emu.read(i,emu.memType.snesVideoRam)) end
                f:write(table.concat(block))
                f:close()
            end
        end
    end
end
